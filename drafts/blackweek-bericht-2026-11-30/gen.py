import json,collections,datetime as dt
d=json.load(open('data.json'));tz=dt.timezone(dt.timedelta(hours=1))
def e(x,dec=2): return (f"{x:,.{dec}f} €").replace(',','X').replace('.',',').replace('X','.')
def n(x,dec=0): return (f"{x:,.{dec}f}").replace(',','X').replace('.',',').replace('X','.')
def stats(L):
    paid=[o for o in L if o['st'] in('processing','completed','refunded')]
    hold=[o for o in L if o['st'] in('on-hold','pending')]
    s=lambda xs,k:sum(o['f'][k] for o in xs)
    return dict(paid=paid,hold=hold,ok=paid+hold,canc=[o for o in L if o['st'] in('cancelled','failed')],
        rev=s(paid,'rev'),cogs=s(paid,'cogs'),comm=s(paid,'comm'),own=s(paid,'own'),res=s(paid,'res'),hrev=s(hold,'rev'),hres=s(hold,'res'),hcomm=s(hold,'comm'))
B=stats(d['o']['bw']);V=stats(d['o']['vor']);H=stats(d['o']['hw']);O=stats(d['o']['okt'])
days_bw=(d['E']-d['S'])/86400
okrev=B['rev']+B['hrev']
# daily
start=dt.date(2026,11,17);day={}
for i in range(14): day[start+dt.timedelta(i)]=[0,0.0]
for o in B['ok']:
    k=dt.datetime.fromtimestamp(o['t'],tz).date();day[k][0]+=1;day[k][1]+=o['f']['rev']
WD=['Mo','Di','Mi','Do','Fr','Sa','So']
mails={dt.date(2026,11,17):'Start-Mail',dt.date(2026,11,18):'Cagrilintid wieder da',dt.date(2026,11,19):'Pen-Mail',dt.date(2026,11,21):'Favoriten-Mail',dt.date(2026,11,27):'Black-Friday-Mail',dt.date(2026,11,29):'Sonntag-Mail',dt.date(2026,11,30):'Letzte Chance'}
mx=max(v[1] for v in day.values())
W,Hh,pl,pb,pt=720,260,46,46,18;bw=(W-pl-10)/14
bars='';ticks=''
for gv in range(0,int(mx//500+2)*500,500):
    y=pt+(Hh-pt-pb)*(1-gv/((mx//500+1)*500))
    ticks+=f'<line x1="{pl}" x2="{W-6}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/><text x="{pl-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{n(gv)} €</text>'
top=(mx//500+1)*500
for i,(k,(c,r)) in enumerate(day.items()):
    x=pl+i*bw+4;h=(Hh-pt-pb)*(r/top);y=Hh-pb-h;w=bw-8
    tip=f"{WD[k.weekday()]} {k.day}.{k.month}.: {c} Bestellung{'en' if c!=1 else ''}, {e(r)}"+(f" · {mails[k]}" if k in mails else '')
    bars+=f'<g class="bar" tabindex="0"><title>{tip}</title><rect x="{x:.1f}" y="{pt}" width="{w:.1f}" height="{Hh-pt-pb}" class="hit"/>'
    if r>0: bars+=f'<path d="M{x:.1f},{Hh-pb} V{y+4:.1f} q0,-4 4,-4 H{x+w-4:.1f} q4,0 4,4 V{Hh-pb} Z" class="mk{" pk" if r==mx else ""}"/>'
    bars+=f'<text x="{x+w/2:.1f}" y="{Hh-pb+16}" class="ax" text-anchor="middle">{WD[k.weekday()]}</text><text x="{x+w/2:.1f}" y="{Hh-pb+30}" class="ax" text-anchor="middle">{k.day}.</text>'
    if k in mails: bars+=f'<circle cx="{x+w/2:.1f}" cy="{Hh-pb+40}" r="3.5" class="ml"/>'
    if r==mx: bars+=f'<text x="{x+w/2:.1f}" y="{y-6:.1f}" class="vl" text-anchor="middle">{e(r,0)}</text>'
    bars+='</g>'
chart=f'<svg viewBox="0 0 {W} {Hh+8}" role="img" aria-label="Bestellwert pro Tag">{ticks}<line x1="{pl}" x2="{W-6}" y1="{Hh-pb}" y2="{Hh-pb}" class="base"/>{bars}</svg>'
daytable=''.join(f"<tr><td>{WD[k.weekday()]} {k.day}.{k.month}.</td><td class=n>{c}</td><td class=n>{e(r)}</td><td>{mails.get(k,'')}</td></tr>" for k,(c,r) in day.items())
# products
P=collections.defaultdict(lambda:[0,0.0,0.0]);G=collections.Counter();C=collections.defaultdict(lambda:[0,0.0])
def cat(nm):
    l=nm.lower()
    if 'pen nadeln' in l or any(x in l for x in['bac water','spritze','injektionskit']):return 'Zubehör'
    if 'pen' in l:return 'Pens'
    return 'Peptide (Flaschen)'
nice=lambda s:s.replace('Peptrium-Pen (','Pen ').replace(') - ',' ').replace(' - ',' ').replace('mg',' mg').replace('  ',' ').replace('Pen Nadeln 32G x 4 mm (15er Pack)','Pen-Nadeln')
for o in B['ok']:
    for pid,vid,name,q,rev,cogs,gift in o['lines']:
        if gift: G[nice(name)]+=q;continue
        P[nice(name)][0]+=q;P[nice(name)][1]+=rev;P[nice(name)][2]+=(cogs or 0);C[cat(name)][0]+=q;C[cat(name)][1]+=rev
goods=sum(v[1] for v in C.values())
prows=''.join(f"<tr><td>{k}</td><td class=n>{v[0]}</td><td class=n>{e(v[1])}</td><td class=n>{e(v[2])}</td><td class=n>{e(v[1]-v[2])}</td></tr>" for k,v in sorted(P.items(),key=lambda x:-x[1][1]))
cmax=max(v[1] for v in C.values())
crows=''.join(f'<div class="hb"><span class="hl">{k}</span><span class="ht"><i style="width:{v[1]/cmax*100:.1f}%"></i></span><span class="hv">{e(v[1],0)} · {v[0]} Stk · {v[1]/goods*100:.0f} %</span></div>' for k,v in sorted(C.items(),key=lambda x:-x[1][1]))
# sources orders
src=collections.Counter();srcr=collections.Counter()
lab={'direkt':'Direkt (Adresse getippt / Lesezeichen)','web:omnisend':'Newsletter-Mails','google':'Google','unbekannt':'Unbekannt','':'Unbekannt','partner':'Partner'}
for o in B['ok']:
    s='Partner-Link/-Code' if o['aff'] else lab.get(o['src'],o['src'])
    src[s]+=1;srcr[s]+=o['f']['rev']
smax=max(srcr.values())
srows=''.join(f'<div class="hb"><span class="hl">{k}</span><span class="ht"><i style="width:{srcr[k]/smax*100:.1f}%"></i></span><span class="hv">{e(srcr[k],0)} · {v} Best.</span></div>' for k,v in sorted(src.items(),key=lambda x:-srcr[x[0]]))
vlab={'direkt':'Direkt','web:omnisend':'Newsletter-Mails','partner':'Partner','google':'Google','tiktok':'TikTok (ohne Link)','eigen-tiktok':'Eigener TikTok-Link','ki':'KI-Suche (ChatGPT u. a.)'}
vs=d['v']['bw']['src'];vtot=sum(vs.values())
vrows=''.join(f"<tr><td>{vlab.get(k,k)}</td><td class=n>{v}</td><td class=n>{v/vtot*100:.0f} %</td><td class=n>{d['v']['vor']['src'].get(k,0)}</td></tr>" for k,v in list(vs.items())[:7])
f=d['v']['bw']['fun'];fv=d['v']['vor']['fun'];fh=d['v']['hw']['fun']
funrows=''.join(f"<tr><td>{a}</td><td class=n>{f[k]}</td><td class=n>{f[k]/f['v']*100:.0f} %</td><td class=n>{fv[k]}</td><td class=n>{fv[k]/fv['v']*100:.0f} %</td></tr>" for a,k in [('Besucher','v'),('Produkt angesehen','product'),('In den Warenkorb','cart'),('Kasse geöffnet','checkout'),('Bestellt','order')])
# codes
cc=collections.Counter();cv=collections.Counter()
for o in B['ok']:
    k=('−30 % automatisch (17.–18.11., vor der Code-Pflicht)' if o['bw'] else 'Ohne Code, ohne Aktionsrabatt') if not o['cp'] else ('HALLO-Code' if o['cp'][0].startswith('HALLO') else o['cp'][0])
    cc[k]+=1;cv[k]+=o['f']['rev']
crow2=''.join(f"<tr><td>{k}</td><td class=n>{v}</td><td class=n>{e(cv[k])}</td></tr>" for k,v in cc.most_common())
nocode=[o for o in B['ok'] if not o['cp'] and not o['bw']]
reg=sum(o['reg'] for o in B['ok']);itemrev=okrev-sum(o['ship'] for o in B['ok'])
# new/returning
nw=[o for o in B['ok'] if o['new']];rt=[o for o in B['ok'] if not o['new']]
# partner
aff=collections.defaultdict(lambda:[0,0.0,0.0])
for o in B['ok']:
    if o['aff']:a=d['affn'].get(str(o['aff']),str(o['aff']));aff[a][0]+=1;aff[a][1]+=o['f']['rev'];aff[a][2]+=o['comm']
arows=''.join(f"<tr><td>{k}</td><td class=n>{v[0]}</td><td class=n>{e(v[1])}</td><td class=n>{e(v[2])}</td></tr>" for k,v in aff.items())
# hours
hrs=collections.Counter(dt.datetime.fromtimestamp(o['t'],tz).hour for o in B['ok'])
eve=sum(v for h,v in hrs.items() if h>=20);
# mails
rows=d['os'][1]['reports'][0]['rows'];cm=d['camp'];mr=[]
for r in rows:
    if r['marketingActivityID'] in cm:
        c=cm[r['marketingActivityID']];t=dt.datetime.fromisoformat(c['at'].replace('Z','+00:00')).astimezone(tz)
        mr.append((t,c['subj'],r))
mr.sort(key=lambda x:x[0])
mrows=''.join(f"<tr><td>{WD[t.weekday()]} {t.day}.{t.month}. {t:%H:%M}</td><td>{s}</td><td class=n>{r['sent']}</td><td class=n>{r['openRate']*100:.0f} %</td><td class=n>{r['clickRate']*100:.0f} %</td><td class=n>{r['attributedOrders']}</td><td class=n>{e(r['attributedRevenue'],0)}</td></tr>" for t,s,r in mr)
mtot=sum(r['attributedRevenue'] for _,_,r in mr)
# open vorkasse
hrows=''.join(f"<tr><td>#{o['nr']}</td><td>{dt.datetime.fromtimestamp(o['t'],tz):%d.%m.}</td><td class=n>{(d['E']-o['t'])//86400:.0f}</td><td class=n>{e(o['tot'])}</td><td>{'Michaela' if o['aff'] else '–'}</td></tr>" for o in sorted(B['hold'],key=lambda o:o['t']))
# errors
emap={'kasse':'Kasse','warenkorb':'Warenkorb','gutschein':'Gutschein'}
erows=''.join(f"<tr><td>{emap.get(x['area'],x['area'])}</td><td>{x['msg']}</td><td class=n>{x['v']}</td></tr>" for x in d['err'][:8] if 'gibtsnicht' not in x['msg'])
ctx=dict(**{k:v for k,v in locals().items() if isinstance(v,(str,int,float))})
html=open('tpl.html').read()
R={'NOW':d['now'],'OKREV':e(okrev,0),'OKN':str(len(B['ok'])),'PAIDREV':e(B['rev'],0),'PAIDN':str(len(B['paid'])),'RES':e(B['res'],0),'MARGIN':f"{B['res']/B['rev']*100:.0f} %",
 'HREV':e(B['hrev'],0),'HN':str(len(B['hold'])),'HRES':e(B['hres'],0),'TOTRES':e(B['res']+B['hres'],0),
 'REV':e(B['rev']),'COGS':e(B['cogs']),'COMM':e(B['comm']),'OWN':e(B['own']),'RESX':e(B['res']),
 'CANC':str(len(B['canc'])),'AOV':e(okrev/len(B['ok'])),'CHART':chart,'DAYTABLE':daytable,'PROWS':prows,'CROWS':crows,'SROWS':srows,'VROWS':vrows,'FUNROWS':funrows,'CROW2':crow2,
 'REG':e(reg,0),'ITEMREV':e(itemrev,0),'DISCPCT':f"{(1-itemrev/reg)*100:.0f} %",'NOCODEN':str(len(nocode)),'NOCODEV':e(sum(o['f']['rev'] for o in nocode),0),
 'NWN':str(len(nw)),'NWV':e(sum(o['f']['rev'] for o in nw),0),'RTN':str(len(rt)),'RTV':e(sum(o['f']['rev'] for o in rt),0),'AROWS':arows,
 'EVE':str(eve),'MROWS':mrows,'MTOT':e(mtot,0),'HROWS':hrows,'EROWS':erows,'GIFTS':', '.join(f"{v}× {k}" for k,v in G.most_common()),
 'V_N':str(len(V['ok'])),'V_REV':e(V['rev'],0),'V_RES':e(V['res'],0),'V_PD':e(V['rev']/days_bw,0),
 'H_N':str(len(H['ok'])),'H_REV':e(H['rev'],0),'H_RES':e(H['res'],0),'H_PD':e(H['rev']/3.25,0),'H_AOV':e(H['rev']/len(H['ok']),0),'H_CONV':f"{fh['order']/fh['v']*100:.1f} %".replace('.',','),
 'B_PD':e(okrev/days_bw,0),'B_AOV':e(okrev/len(B['ok']),0),'V_AOV':e(V['rev']/len(V['ok']),0),'B_CONV':f"{f['order']/f['v']*100:.1f} %".replace('.',','),'V_CONV':f"{fv['order']/fv['v']*100:.1f} %".replace('.',','),
 'B_RESPD':e((B['res']+B['hres'])/days_bw,0),'V_RESPD':e(V['res']/days_bw,0),'H_RESPD':e(H['res']/3.25,0),'B_VIS':str(f['v']),'V_VIS':str(fv['v']),'H_VIS':str(fh['v']),
 'SUBS':str(d['subs']),'NLNEW':str(sum(int(x['n']) for x in d['nl'] if x['status']=='subscribed')),'AFFCOMM':e(sum(v[2] for v in aff.values()),0),'AFFSHARE':f"{sum(v[1] for v in aff.values())/okrev*100:.0f} %",
 'PENSHARE':f"{C['Pens'][1]/goods*100:.0f} %",'MULT':f"{len(B['ok'])/len(V['ok']):.0f}"}
for k,v in R.items(): html=html.replace('{{'+k+'}}',v)
assert '{{' not in html, [x for x in R if '{{'+x+'}}' in html]
open('/home/user/novamira/drafts/blackweek-bericht-2026-11-30/bericht.html','w').write(html)
print({k:R[k] for k in ['OKREV','PAIDREV','RES','HREV','TOTRES','AOV','B_PD','V_PD','H_PD','B_CONV','V_CONV','H_CONV','REG','ITEMREV','DISCPCT','NOCODEN','NOCODEV','AFFSHARE','PENSHARE','MULT','EVE','MTOT','B_RESPD','V_RESPD','H_RESPD','NLNEW','SUBS','GIFTS']})
