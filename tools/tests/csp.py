import http.server,threading,sys,os,time
sys.path.insert(0,'/home/claude/city')
from playwright.sync_api import sync_playwright
C="default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; font-src 'self' data:; connect-src 'self' blob: data:; worker-src 'self' blob:; object-src 'none'"
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory='/home/claude/site3',**k)
    def end_headers(s):s.send_header('Content-Security-Policy',C);super().end_headers()
    def log_message(s,*a):pass
S=http.server.ThreadingHTTPServer(('127.0.0.1',8199),H);threading.Thread(target=S.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':1000,'height':640});E=[];pg.on('console',lambda m:m.type in('error','warning') and E.append(m.text[:200]));pg.on('pageerror',lambda e:E.append('! '+str(e)))
    t=time.time();n=[0];pg.on('response',lambda r:n.__setitem__(0,n[0]+int(r.headers.get('content-length','0'))))
    pg.goto('http://127.0.0.1:8199/index.html');pg.wait_for_function('window.OSLO&&OSLO.st.ready',timeout=120000,polling=500);print('ready after',round(time.time()-t,1),'s;',round(n[0]/1e6,1),'MB fetched');time.sleep(5);print([e for e in E if 'GL Driver' not in e][:6],round(n[0]/1e6,1),'MB');b.close()
