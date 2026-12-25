from rt import *
STUB="""(()=>{const M=JSON.parse(sessionStorage.getItem('fake')||'{}');const subs=[];const snap=()=>({docs:Object.entries(M).map(([k,v])=>({id:k.split('/').pop(),data:()=>v})),metadata:{fromCache:false}});
window.FAKE={M,put(k,v){M[k]=v;subs.forEach(f=>f(snap()))},ans:null,asked:[]};
const s=()=>0;const sample=Object.assign(s,{limits:async()=>({images:{maxCount:4}}),json:async(t,o)=>{FAKE.asked.push([t[0].content,o.images[0].size,o.images[0].type]);await new Promise(r=>setTimeout(r,300));if(FAKE.ans==='err')throw Object.assign(new Error('x'),{code:'not_granted'});return FAKE.ans}});
window.claude={use:async n=>n==='user'?{id:async()=>'u1',can:async()=>true,profiles:async()=>({})}:n==='sample'?sample:n==='db'?{collection:p=>({onSnapshot(f){if(p.startsWith('data/')){subs.push(f);setTimeout(()=>f(snap()),50)}else setTimeout(()=>f({docs:[],metadata:{fromCache:false}}),50)}}),doc:p=>({set:async v=>{if(JSON.stringify(v).length>262144)throw Object.assign(new Error,{code:'too_large'});M[p]=v;sessionStorage.setItem('fake',JSON.stringify(M));subs.forEach(f=>f(snap()))},get:async()=>({exists:false})})}:null}})();"""
def go(p,w=1280,h=800,phone=False):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--use-gl=angle','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    c=b.new_context(viewport={'width':w,'height':h},has_touch=phone,is_mobile=phone,device_scale_factor=1);pg=c.new_page();L=[]
    pg.on('console',lambda m:L.append(m.text[:300]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'ERR_' not in m.text and '404' not in m.text else 0);pg.on('pageerror',lambda e:L.append('ERR '+str(e.stack)[:900]))
    pg.add_init_script("window.requestAnimationFrame=f=>0;"+STUB);pg.goto('http://localhost:8126/index.html');return b,pg,L
def ready(pg):
    pg.wait_for_function('window.OSLO_RACE',timeout=90000,polling=200)
    for _ in range(300):
        if pg.evaluate("()=>{OSLO.tick(.016);return !!OSLO.st.ready}"):break
        time.sleep(.1)
