# Baut index.html; hängt ?v=<VER> an alle Bildpfade (Cloudflare cacht Bilder 10 Jahre)
import re
VER='110'
s=open('src.html').read().replace('/*DATA*/',open('data.json').read()).replace('/*EXTRA*/',open('extra.json').read())
s=re.sub(r'(video/[\w\-]+\.(?:mp4|webm|jpg|mp3))(?![?\w])',r'\1?v='+VER,s)
s=re.sub(r'(img/[\w\-]+\.(?:webp|jpg|png))(?![?\w])',r'\1?v='+VER,s)
s=re.sub(r"(['\"])\.(webp|jpg|png)\1",lambda m:m.group(1)+'.'+m.group(2)+'?v='+VER+m.group(1),s)
s=re.sub(r"\+'\.(webp|jpg|png)\"",lambda m:"+'."+m.group(1)+'?v='+VER+'"',s)
open('index.html','w').write(s)
print(len(re.findall(r'\?v='+VER,s)))
