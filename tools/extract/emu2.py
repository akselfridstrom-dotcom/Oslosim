import json,os,subprocess,time,sys
from playwright.sync_api import sync_playwright
os.environ['NO_PROXY']='127.0.0.1,localhost'
d='/opt/frame-emulator/sets/6252f142c2cdcf16ac40ba271860b3d2b6915a690f399a8907fd96e5af5c7892'
RULES={"db":{"rules":[{"path":"times","read":"view","write":"owner"},{"path":"times/{self}","read":"view","write":"interact"},{"path":"ghosts","read":"view","write":"owner"},{"path":"ghosts/{self}","read":"view","write":"interact"}]},"user":{"scopes":["profile"]},"room":{}}
args=['/usr/local/bin/frame-emulator','serve','/home/claude/sitetest','--shell-dir',d+'/shell','--runtime-dir',d+'/runtime','--contract','0.2.111','--caps','db,user,room',*[x for k,v in RULES.items() if v for x in('--cap-config',k+'='+json.dumps(v))]]
s=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=open('emu.err','w'),text=True)
try:
    l=s.stdout.readline()
    if not l:time.sleep(1);print(open('emu.err').read()[-1500:]);sys.exit()
    r=json.loads(l);print({k:v for k,v in r.items() if k not in('cdp',)} if len(l)<2500 else list(r))
    with sync_playwright() as p:
        b=p.chromium.connect_over_cdp(r['cdp']);P=[]
        for n in range(2):
            pg=b.contexts[0].new_page();L=[];pg.on('console',lambda m,L=L:L.append(m.type+' '+m.text[:300]) if m.type=='error' or 'shared' in m.text else 0);pg.on('pageerror',lambda e,L=L:L.append('ERR '+str(e)[:500]))
            pg.goto(r['shellUrl']);f=None
            for _ in range(90):
                f=next((f for f in pg.frames if f.url.startswith(r['contentOrigin']+'/_f/')),None)
                try:
                    if f and f.evaluate("!!window.OSLO_RACE"):break
                except Exception:pass
                time.sleep(1)
            f.evaluate("OSLO.st.q=.35");P.append((pg,f,L))
        A,B=P;time.sleep(4)
        st="()=>{const N=OSLO_RACE.Net;return {db:!!N.db,ok:N.ok,user:!!N.user,id:N.id,write:N.write,room:!!N.room,peers:N.peers.length,online:document.getElementById('online').textContent,share:document.getElementById('share').textContent,times:[...N.times].length,names:N.names}}"
        print('A',A[1].evaluate(st));print('B',B[1].evaluate(st))
        A[1].evaluate("()=>{const R=OSLO_RACE,S=R.S;S.full=false;R.brief(6);R.count();S.mode='run';S.clock=133.4;S.trace=[];const q=R.LEG[6].riv[0][1];for(let i=0;i<268;i++)S.trace.push(q[i]);R.finish()}")
        time.sleep(5);print('B sees',B[1].evaluate("()=>{const R=OSLO_RACE;return [R.Net.record(6),R.Net.name(R.Net.record(6)?.id),document.querySelectorAll('#legs .row')[6].textContent]}"))
        g=B[1].evaluate("()=>{const N=OSLO_RACE.Net;const id=N.id;N.id='other';return N.ghost(6).then(g=>{N.id=id;return g&&[g.n,g.t,g.p.length]})}");print('ghost',g)
        A[1].evaluate("()=>{OSLO_RACE.toMenu();document.getElementById('bLive').click()}");time.sleep(3)
        print('invite in B',B[1].evaluate("[document.getElementById('invite').style.display,document.getElementById('invite').textContent]"));B[1].evaluate("document.getElementById('bJoin').click()");time.sleep(75)
        q="()=>{const S=OSLO_RACE.S;return [S.mode,S.live,+S.clock.toFixed(1),OSLO_RACE.Net.peers.map(p=>p.presence.l+' '+p.presence.r+' '+p.presence.x),[...document.querySelectorAll('#rank .who')].map(e=>e.textContent)]}"
        print('A',A[1].evaluate(q));print('B',B[1].evaluate(q));B[0].bring_to_front();time.sleep(2);B[0].screenshot(path='live.png',timeout=120000)
        for n,x in(('A',A),('B',B)):print(n,[t for t in x[2] if 'font' not in t and 'Policy' not in t and 'TUNNEL' not in t][:8])
finally:s.terminate()
