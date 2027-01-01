<?php
define('ABSPATH',1);define('SP_TG_SUPPORT','peptrium');define('DAY_IN_SECONDS',86400);define('HOUR_IN_SECONDS',3600);define('MINUTE_IN_SECONDS',60);
$O=[];function get_option($k,$d=false){global $O;return $O[$k]??$d;} function update_option($k,$v){global $O;$O[$k]=$v;} function add_action(){} 
$CALLS=[];function sp_tg_api($m,$p=[]){global $CALLS;$CALLS[]=$m.' '.json_encode(array_intersect_key($p,array_flip(['chat_id','text','ephemeral_message_parameters','until_date'])),JSON_UNESCAPED_UNICODE);return ['ok'=>true,'result'=>['message_id'=>5]];}
function sp_tg_modlog($a,$n,$w,$t=''){global $CALLS;$CALLS[]="MODLOG $a $w";} function wp_schedule_single_event(){} function esc_html($s){return htmlspecialchars($s);} 
function get_transient($k){global $O;return $O['t_'.$k]??false;} function set_transient($k,$v){global $O;$O['t_'.$k]=$v;} function delete_transient($k){global $O;unset($O['t_'.$k]);}
require 'sp-tg-schutz.php';
$m=['chat'=>['id'=>-100],'from'=>['id'=>42,'first_name'=>'A'],'message_id'=>1];
foreach([1,2,3] as $i){$CALLS=[];sp_tgs_enforce($m,'warn','Fremder Link','A','x',0);echo "== Verstoß $i\n",implode("\n",$CALLS),"\n";}
