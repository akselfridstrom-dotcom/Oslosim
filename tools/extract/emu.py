import json,os,subprocess,time
from playwright.sync_api import sync_playwright
os.environ['NO_PROXY']='127.0.0.1,localhost'
d='/opt/frame-emulator/sets/6252f142c2cdcf16ac40ba271860b3d2b6915a690f399a8907fd96e5af5c7892'
s=subprocess.Popen(['/usr/local/bin/frame-emulator','serve','/home/claude/site','--shell-dir',d+'/shell','--runtime-dir',d+'/runtime'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
try:
    r=json.loads(s.stdout.readline())
    with sync_playwright() as p:
        b=p.chromium.connect_over_cdp(r['cdp']);pg=b.contexts[0].new_page();L=[];pg.on('console',lambda m:L.append(m.type+' '+m.text[:300]) if m.type in('error','warning') else 0);pg.on('pageerror',lambda e:L.append('ERR '+str(e)[:500]))
        pg.goto(r['shellUrl']);f=None
        for _ in range(60):
            f=next((f for f in pg.frames if f.url.startswith(r['contentOrigin']+'/_f/')),None)
            if f and f.evaluate("!!window.GTO"):break
            time.sleep(1)
        pg.screenshot(path='e0.png',timeout=120000)
        f.evaluate("GTO.st.q=.6")
        for i in range(60):
            q=f.evaluate("[GTO.tiles.size,document.getElementById('go').disabled]")
            if not q[1]:break
            time.sleep(1)
        print('after',i,'s',q);f.evaluate("document.getElementById('go').click()");time.sleep(8);pg.screenshot(path='e1.png',timeout=120000);print([x for x in L if 'font' not in x][:8])
finally:s.terminate()
