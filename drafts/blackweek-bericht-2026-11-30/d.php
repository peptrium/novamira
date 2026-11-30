function os($m,$p,$b=null){$a=['method'=>$m,'timeout'=>30,'headers'=>['Authorization'=>'Omnisend-API-Key '.sp_os_key(),'Omnisend-Version'=>'2026-03-15','Content-Type'=>'application/json']];if($b!==null)$a['body']=json_encode($b);$r=wp_remote_request('https://api.omnisend.com/api/'.$p,$a);return [wp_remote_retrieve_response_code($r),wp_remote_retrieve_body($r)];}
global $wpdb;$tz=new DateTimeZone('Europe/Berlin');
$T=fn($s)=>(new DateTime($s,$tz))->getTimestamp();
$now=time();$S=$T('2026-11-17 20:00:00');$E=min($now,$T('2026-11-30 23:59:59'));$len=$E-$S;
$P=[['bw',$S,$E],['vor',$S-$len,$S],['hw',$T('2026-10-29 18:00'),$T('2026-11-01 23:59:59')],['okt',$T('2026-10-01'),$T('2026-11-01')]];
$ret=['now'=>wp_date('d.m.Y H:i',$now),'S'=>$S,'E'=>$E];
// Bestandskunden: E-Mails mit bezahlter Bestellung vor S
$prev=[];foreach(wc_get_orders(['limit'=>-1,'status'=>['processing','completed','refunded'],'date_created'=>'<'.$S,'return'=>'objects']) as $o){if($o->get_meta('_sp_is_test'))continue;$prev[strtolower($o->get_billing_email())]=1;}
foreach($P as [$k,$a,$b]){
 $L=[];
 foreach(wc_get_orders(['limit'=>-1,'status'=>['processing','completed','on-hold','pending','cancelled','refunded','failed'],'date_created'=>$a.'...'.$b]) as $o){
  if($o->get_meta('_sp_is_test'))continue;
  $f=sp_ek_order_figures($o);if(!$f['goods']&&!$f['topup'])continue;
  $aff=$wpdb->get_row($wpdb->prepare("SELECT affiliate_id,SUM(amount) a FROM {$wpdb->prefix}slicewp_commissions WHERE reference=%s AND status<>'rejected' GROUP BY affiliate_id",(string)$o->get_id()),ARRAY_A);
  $reg=0;$gift=[];foreach($o->get_items() as $it){$r=(float)$it->get_meta('_sp_bw_reg');$reg+=$r>0?$r:(float)$it->get_subtotal();if((float)$it->get_total()==0)$gift[]=$it->get_name();}
  $em=strtolower($o->get_billing_email());
  $L[]=['nr'=>$o->get_meta('_sp_order_number'),'st'=>$o->get_status(),'paid'=>(bool)$o->get_date_paid(),'t'=>$o->get_date_created()->getTimestamp(),
   'tot'=>(float)$o->get_total(),'ship'=>(float)$o->get_shipping_total(),'disc'=>(float)$o->get_discount_total(),'fees'=>array_sum(array_map(fn($x)=>(float)$x->get_total(),$o->get_fees())),
   'reg'=>$reg,'cp'=>array_map('strtoupper',$o->get_coupon_codes()),'bw'=>(int)$o->get_meta('_sp_bw'),'src'=>$o->get_meta('_sp_an_src')?:$o->get_meta('_wc_order_attribution_utm_source')?:$o->get_meta('_wc_order_attribution_source_type'),
   'aff'=>$aff?(int)$aff['affiliate_id']:0,'comm'=>$aff?(float)$aff['a']:0,'new'=>empty($prev[$em]),'em'=>md5($em),'cc'=>$o->get_shipping_country()?:$o->get_billing_country(),'pm'=>$o->get_payment_method(),
   'f'=>['rev'=>$f['revenue'],'cogs'=>$f['cogs'],'comm'=>$f['comm'],'own'=>$f['own'],'res'=>$f['result'],'miss'=>$f['missing'],'topup'=>$f['topup']],
   'lines'=>array_map(fn($l)=>[$l['pid'],$l['vid'],$l['name'],$l['qty'],round($l['rev'],2),$l['cogs']===null?null:round($l['cogs'],2),$l['gift']],$f['lines']),'dupe'=>(bool)$o->get_meta('_sp_dupe_suspect')];
 }
 $ret['o'][$k]=$L;
 $v=sp_an_get_visits(wp_date('Y-m-d',$a),wp_date('Y-m-d',$b));$src=[];$fun=['v'=>0,'product'=>0,'cart'=>0,'checkout'=>0,'order'=>0];$dev=[];
 foreach($v as $x){$src[$x['src']]=($src[$x['src']]??0)+1;$fun['v']++;foreach(['product','cart','checkout','order'] as $q)if($x[$q])$fun[$q]++;$dev[$x['device']]=($dev[$x['device']]??0)+1;}
 arsort($src);$ret['v'][$k]=['src'=>$src,'fun'=>$fun,'dev'=>$dev,'days'=>[wp_date('Y-m-d',$a),wp_date('Y-m-d',$b)]];
}
$ret['affn']=[];foreach($wpdb->get_results("SELECT a.id,u.display_name n FROM {$wpdb->prefix}slicewp_affiliates a JOIN {$wpdb->users} u ON u.ID=a.user_id",ARRAY_A) as $r)$ret['affn'][$r['id']]=$r['n'];
$ret['err']=$wpdb->get_results($wpdb->prepare("SELECT area,msg,COUNT(DISTINCT vh) v FROM {$wpdb->prefix}sp_errors WHERE ts>=%s GROUP BY area,msg ORDER BY v DESC LIMIT 12",wp_date('Y-m-d H:i:s',$S)),ARRAY_A);
$ret['nl']=$wpdb->get_results($wpdb->prepare("SELECT status,COUNT(*) n FROM {$wpdb->prefix}fc_subscribers WHERE created_at>=%s GROUP BY status",wp_date('Y-m-d H:i:s',$S)),ARRAY_A);
$ret['cr']=$wpdb->get_results($wpdb->prepare("SELECT status,COUNT(*) n FROM {$wpdb->prefix}sp_cart_reminders WHERE updated_at>=%s GROUP BY status",wp_date('Y-m-d H:i:s',$S)),ARRAY_A);
$ids=(array)get_option('sp_bw_mails');$ret['mails']=$ids;
[$c,$b]=os('POST','analytics/reports',['queries'=>[['alias'=>'act','metrics'=>[['name'=>'sent'],['name'=>'openedUnique'],['name'=>'openRate'],['name'=>'clickedUnique'],['name'=>'clickRate'],['name'=>'attributedOrders'],['name'=>'attributedRevenue'],['name'=>'unsubscribedUnique']],'dimensions'=>[['name'=>'marketingActivityID'],['name'=>'marketingActivityType']],'dateRange'=>['interval'=>'last30Days']]]]);
$ret['os']=[$c,json_decode($b,true)];
$cn=[];foreach($ids as $k=>$id){if(!is_string($id)||strlen($id)!=24)continue;[$cc,$bb]=os('GET','campaigns/'.$id);$j=json_decode($bb,true);$cn[$id]=['k'=>$k,'name'=>$j['name']??'','st'=>$j['status']??'','at'=>$j['sendingSettings']['scheduledAt']??($j['sentAt']??''),'subj'=>$j['content']['email']['subject']??''];}
$ret['camp']=$cn;
$ret['subs']=$wpdb->get_var("SELECT COUNT(*) FROM {$wpdb->prefix}fc_subscribers WHERE status='subscribed'");
return $ret;
