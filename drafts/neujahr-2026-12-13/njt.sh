J=$(mktemp); A="Mozilla/5.0 (iPhone)"; X="-x $https_proxy"
C(){ curl -s $X -A "$A" -b $J -c $J "$@"; }
C -o /dev/null "https://peptrium.com/?sp_nj=vorschau&k=J1IinVWJBW9p$1"
N=$(C -D - -o /dev/null "https://peptrium.com/wp-json/wc/store/v1/cart" | grep -i '^nonce:' | tr -d '\r' | cut -d' ' -f2)
add(){ C -o /dev/null -H "Nonce: $N" -H 'Content-Type: application/json' -d "{\"id\":$1,\"quantity\":$2}" https://peptrium.com/wp-json/wc/store/v1/cart/add-item; }
show(){ C https://peptrium.com/wp-json/wc/store/v1/cart | python3 -c "import sys,json;d=json.load(sys.stdin);t=d['totals'];print('$3 items',t['total_items'],'fees',[(f['name'],f['totals']['total']) for f in d['fees']],'total',t['total_price'],'gifts',[i['name'] for i in d['items'] if any(x.get('name')=='Geschenk' for x in i['item_data'])])"; }
for step in $2; do id=${step%x*}; q=${step#*x}; add $id $q; show x x "+$id×$q"; done
rm -f $J
