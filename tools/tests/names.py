from real import *
import json
DB="""(()=>{const M=JSON.parse(sessionStorage.getItem('fk')||'null')||__SEED__;const subs=[];const snap=()=>({docs:Object.entries(M).filter(([k])=>k.startsWith('times/')).map(([k,v])=>({id:k.slice(6),data:()=>JSON.parse(JSON.stringify(v))})),metadata:{fromCache:false}});window.FK={M,sets:0};
window.claude={use:async n=>n==='user'?{id:async()=>'u1',can:async()=>true,profiles:async a=>Object.fromEntries(a.map(i=>[i,{name:i==='u1'?'Aksel F':'Old Friend'}]))}:n==='db'?{collection:p=>({onSnapshot(f){subs.push(f);setTimeout(()=>f(snap()),200)}}),doc:p=>({set:async v=>{FK.sets++;M[p]=JSON.parse(JSON.stringify(v));sessionStorage.setItem('fk',JSON.stringify(M));if(p.startsWith('times/'))setTimeout(()=>subs.forEach(f=>f(snap())),20)},get:async()=>({exists:p in M,data:()=>M[p]})})}:null}})();"""
SEED={'times/u1':{'v3':{'l':[320.7]+[0]*9,'m':['Bike + E-scooter']+['']*9,'tot':0}},'times/u2':{'v3':{'l':[0,400]+[0]*8,'m':['']*10,'tot':0}},
 'times/u3':{'p':[{'n':'Kari','l':[290]+[0]*9,'m':['Bike']+['']*9,'tot':4000,'kr':900},{'n':'<img src=x onerror=alert(1)>','l':[0,0,500]+[0]*7,'m':[],'tot':0,'kr':20},{'n':'‮\u200b','l':[16]*10,'m':[],'tot':20,'kr':19999}]}}
def op(p,w,h,ph,init,local=None):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':w,'height':h},has_touch=ph,is_mobile=ph);pg=c.new_page();L=[];pg.on('pageerror',lambda e:L.append(str(e.stack)[:600]));pg.on('dialog',lambda d:(L.append('DIALOG'),d.dismiss()))
    pg.add_init_script("window.requestAnimationFrame=f=>0;"+init+(("if(!localStorage['oslo-race-3'])localStorage['oslo-race-3']="+json.dumps(json.dumps(local))+";") if local else ''));pg.goto('http://localhost:8126/index.html');ready(pg);pg.wait_for_timeout(500);return b,pg,L
FIN="([i,t])=>{const R=OSLO_RACE,S=R.S;S.full=false;S.live=null;R.brief(i);S.mode='run';S.clock=t;S.pen=0;R.finish()}"
BO="()=>({legs:[...document.querySelectorAll('.row')].slice(0,3).map(r=>[...r.querySelectorAll('em')].map(e=>e.innerText.replace(/\\n/,' ')).join(' | ')),tot:totRec.innerText,board:[...document.querySelectorAll('#board>*')].map(e=>e.innerText.replace(/\\n/g,' ')+(e.classList.contains('me')?' *':'')),share:share.textContent})"
with sync_playwright() as p:
    print('--- website, no Claude'); b,pg,L=op(p,1280,800,False,'');snap(pg,'/tmp/s_n0.png')
    M="()=>[OSLO_RACE.S.mode,OSLO.st.playing,nameMsg.textContent]"
    for k in('#go','#bRace','#bCour','.row'):pg.click(k);print(k,pg.evaluate(M))
    pg.fill('#who','  !!! ');pg.click('#go');print('symbols',pg.evaluate(M));snap(pg,'/tmp/s_n1.png')
    pg.fill('#who','');pg.type('#who','Mette Drømme W');pg.click('#go');print('typed then Explore',pg.evaluate("()=>[OSLO_RACE.S.mode,OSLO_RACE.mem.me]"));pg.evaluate("()=>OSLO_RACE.toMenu()")
    pg.evaluate(FIN,[0,310]);pg.wait_for_timeout(100);print(pg.evaluate("()=>card.innerText.slice(0,170)"));pg.evaluate("()=>OSLO_RACE.toMenu()")
    pg.click('#nameEdit');pg.fill('#who','Ola');pg.keyboard.press('Enter');pg.evaluate(FIN,[0,300]);print(pg.evaluate("()=>card.innerText.slice(0,200)"));snap(pg,'/tmp/s_n2.png');pg.evaluate("()=>OSLO_RACE.toMenu()")
    pg.evaluate("()=>{const C=OSLO_RACE.Co;C.brief()}");pg.wait_for_function("()=>OSLO_RACE.Co.P",polling=100);pg.evaluate("()=>{const C=OSLO_RACE.Co;C.start();C.G.pay=415;C.end();OSLO_RACE.toMenu()}")
    print(pg.evaluate(BO));pg.reload();ready(pg);print('reload',pg.evaluate("()=>[OSLO_RACE.mem.me,nameIs.style.display]"),pg.evaluate(BO)['legs'][0]);pg.click('#nameEdit');pg.fill('#who','mette drømme w');pg.click('#nameForm button[type=submit]');print('back to Mette',pg.evaluate(BO)['legs'][0],pg.evaluate("()=>Object.keys(OSLO_RACE.mem.P)"));snap(pg,'/tmp/s_n3.png')
    pg.evaluate("()=>{OSLO_RACE.S.full=false;OSLO_RACE.brief(0)}");pg.wait_for_timeout(200);print('rivals',pg.evaluate("()=>[card.innerText.split('\\n')[2],OSLO_RACE.S.riv.map(r=>r.n)]"),L);b.close()
    print('--- in Claude, old times without a name');b,pg,L=op(p,390,844,True,DB.replace('__SEED__',json.dumps(SEED)),{'best':[{'t':320.7,'m':'Bike + E-scooter'}],'tot':0,'run':None,'wp':{}})
    print('before a name',pg.evaluate(BO),pg.evaluate("()=>FK.sets"));snap(pg,'/tmp/s_n4.png');pg.tap('#go');print(pg.evaluate(M));pg.tap('#who');pg.fill('#who','Aksel');pg.tap('#nameForm button[type=submit]');pg.wait_for_timeout(500);print('named',pg.evaluate(BO),pg.evaluate("()=>[FK.sets,JSON.stringify(FK.M['times/u1'])]"));snap(pg,'/tmp/s_n5.png')
    pg.evaluate("()=>document.getElementById('panel').scrollIntoView()");pg.wait_for_timeout(200);pg.screenshot(path='/tmp/s_n6.png')
    pg.evaluate(FIN,[0,280]);pg.wait_for_timeout(300);print(pg.evaluate("()=>card.innerText.slice(0,160)"));pg.evaluate("()=>OSLO_RACE.toMenu()");print('sets',pg.evaluate("()=>[FK.sets,FK.M['times/u1'].p,Object.keys(FK.M)]"),pg.evaluate(BO)['legs'][0])
    pg.evaluate("()=>{localStorage.clear()}");pg.reload();ready(pg);pg.wait_for_timeout(500);pg.tap('#who');pg.fill('#who','Aksel');pg.tap('#go');pg.wait_for_timeout(300);print('new device, same account',pg.evaluate("()=>[OSLO_RACE.S.mode,OSLO_RACE.mem.best[0],FK.sets]"),L);b.close()
