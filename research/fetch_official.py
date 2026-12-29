from pathlib import Path
from html.parser import HTMLParser
import urllib.parse,subprocess,concurrent.futures,json
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.text=[];self.links=[];self.a=None
 def handle_starttag(self,t,a):
  if t in ['style','script']:self.skip+=1
  d=dict(a)
  if t=='a':self.a=[d.get('href',''),'']
 def handle_endtag(self,t):
  if t in ['style','script']:self.skip=max(0,self.skip-1)
  if t=='a' and self.a:self.links.append(self.a);self.a=None
 def handle_data(self,d):
  if d.strip() and not self.skip:
   self.text.append(d.strip())
   if self.a:self.a[1]+=d.strip()+' '
names=['آیین-نامه-ارزیابی','فهرست-کالا-و-خدمات-دانش-بنیان','معیارهای-تفصیلی-ارزیابی','ثبت-نام-و-ارزیابی','معافیت-مالیاتی','راهنمای-تکمیل-پرسشنامه‌های-ارزیابی']
def fetch(name):
 url='https://daneshbonyan.isti.ir/'+urllib.parse.quote(name)
 r=subprocess.run(['curl','-Ls','--max-time','25',url],capture_output=True,text=True)
 p=Parser();p.feed(r.stdout)
 Path('research/web').mkdir(exist_ok=True);Path('research/web/'+name+'.html').write_text(r.stdout);Path('research/web/'+name+'.txt').write_text('\n'.join(p.text));Path('research/web/'+name+'-links.json').write_text(json.dumps(p.links,ensure_ascii=False,indent=2))
 # Drop repeated navigation by finding last occurrence of title
 t='\n'.join(p.text)
 print('\nPAGE',name,'URL',url,'chars',len(t));print(t[-17000:] if name=='آیین-نامه-ارزیابی' else t[-11500:])
 print('RELEVANT LINKS',json.dumps([l for l in p.links if any(k in l[0].lower() for k in ['.pdf','.zip','.xlsx','uploads','my.danesh','reg.danesh','mojavez'])],ensure_ascii=False))
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:list(ex.map(fetch,names))
