import base64,io,json,os,shutil,zipfile
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=open(R+'/build/data.json').read()
def icon(n):
    s=n*4;im=Image.new('RGB',(s,s),'#22272b');d=ImageDraw.Draw(im)
    # runway with centreline, orange ground roll, blue landing
    d.polygon([(s*.36,s*.96),(s*.64,s*.96),(s*.56,s*.18),(s*.44,s*.18)],fill='#3a4249')
    for k in range(6):
        y0=s*(.88-k*.12);d.rectangle([s*.49,y0-s*.05,s*.51,y0],fill='#ffffff')
    d.rectangle([s*.08,s*.08,s*.92,s*.14],fill='#ff4a1c')
    try:f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(s*.17))
    except Exception:f=ImageFont.load_default()
    t='P2002';w=d.textlength(t,font=f);d.text(((s-w)/2,s*.2),t,font=f,fill='#ffffff',stroke_width=int(s*.012),stroke_fill='#22272b')
    return im.resize((n,n),Image.LANCZOS)
os.makedirs(R+'/dist/pwa',exist_ok=True)
for n in (180,192,512):icon(n).save(f'{R}/dist/pwa/icon-{n}.png')
b=io.BytesIO();icon(180).save(b,'PNG');uri='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
import subprocess
AIPD=json.load(open(R+'/aip.json'))
# AIP AD 2 PDFs: aip_pdf/<ICAO>_AD_2.pdf
os.makedirs(R+'/dist/pwa/aip',exist_ok=True)
IMGS={}
for a in AIPD:
    src_pdf=R+'/aip_pdf/'+a['icao']+'_AD_2.pdf'
    n=int([l for l in subprocess.run(['pdfinfo',src_pdf],capture_output=True,text=True).stdout.splitlines() if l.startswith('Pages:')][0].split()[1])
    a['pages']=n
    tmp=R+'/.tmp/aipimg/'+a['icao'];os.makedirs(os.path.dirname(tmp),exist_ok=True)
    pages=[]
    for k in range(1,n+1):
        info=subprocess.run(['pdfimages','-f',str(k),'-l',str(k),'-list',src_pdf],capture_output=True,text=True).stdout
        chart=len(info.splitlines())>2 or k>=5
        args=['pdftoppm','-f',str(k),'-l',str(k),'-singlefile','-r','170' if chart else '130','-jpeg','-jpegopt','quality='+('72' if chart else '68')]
        if not chart: args.append('-gray')
        subprocess.run(args+[src_pdf,f'{tmp}-{k}'],check=True)
        pages.append('data:image/jpeg;base64,'+base64.b64encode(open(f'{tmp}-{k}.jpg','rb').read()).decode())
    IMGS[a['icao']]=pages
src=open(R+'/src.html').read().replace('__AIPIMG__',json.dumps(IMGS)).replace('__DATA__',D).replace('__AIP__',json.dumps(AIPD,ensure_ascii=False).replace('</','<\\/')).replace('__QRH__',json.dumps({'en':open(R+'/qrh.txt').read(),'ru':open(R+'/qrh_ru.txt').read()},ensure_ascii=False).replace('</','<\\/'))
single=src.replace('__PDF__','"https://denneon19.github.io/p2002-perf/aip/"').replace('__ICON__',uri).replace('__MANIFEST__\n','').replace('__SW__','false')
open(R+'/dist/P2002JF_Perf.html','w').write(single)
pwa=src.replace('__PDF__','"aip/"').replace('__ICON__','icon-180.png').replace('__MANIFEST__','<link rel="manifest" href="manifest.webmanifest">').replace('__SW__','true')
open(R+'/dist/pwa/index.html','w').write(pwa)
json.dump({"name":"Tecnam P2002JF Performance","short_name":"P2002 Perf","start_url":"./","scope":"./","display":"standalone","background_color":"#ffffff","theme_color":"#22272b","lang":"ru",
 "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"}]},open(R+'/dist/pwa/manifest.webmanifest','w'),ensure_ascii=False,indent=1)
open(R+'/dist/pwa/sw.js','w').write("""const C='p2002-perf-v10';
const F=['./','index.html','manifest.webmanifest','icon-180.png','icon-192.png','icon-512.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(F.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
// network first (3 s), cache fallback: updates arrive when online, works offline
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;
  e.respondWith(new Promise(res=>{let done=false;
    const fb=()=>caches.match(e.request,{ignoreSearch:true}).then(r=>r||caches.match('index.html')).then(r=>{if(!done&&r){done=true;res(r)}});
    const t=setTimeout(fb,3000);
    fetch(e.request).then(r=>{clearTimeout(t);if(r.ok){const c=r.clone();caches.open(C).then(x=>x.put(e.request,c))}if(!done){done=true;res(r)}}).catch(()=>{clearTimeout(t);fb()});
  }))});
""")
z=zipfile.ZipFile(R+'/dist/P2002JF_Perf_PWA.zip','w',zipfile.ZIP_DEFLATED)
for root,_,fs in os.walk(R+'/dist/pwa'):
  for f in fs:
    full=os.path.join(root,f);z.write(full,'p2002-perf/'+os.path.relpath(full,R+'/dist/pwa'))
z.close()
print(os.listdir(R+'/dist'),len(single))
