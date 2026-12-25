import sys;sys.path.insert(0,'/home/claude/city')
from rt2 import *
i,m=int(sys.argv[2]),sys.argv[1]
with sync_playwright() as p:
    b,pg,L=start(p)
    pg.evaluate(f"()=>{{OSLO_RACE.S.full=false;OSLO_RACE.brief({i})}}");load(pg);pg.evaluate("()=>OSLO_RACE.count()");pg.evaluate("([m,f])=>{for(let i=0;i<110;i++)OSLO.tick(.033);arm(m,f)}",[m,False]);last=None;n=0
    for k in range(170):
        load(pg);r=pg.evaluate("()=>go2(150)")
        if r['mode']!='run':break
        q=(r['x'],r['y'])
        n=n+1 if last and abs(q[0]-last[0])+abs(q[1]-last[1])<9 else 0
        if n>=8:
            print(r);print(pg.evaluate("""()=>{const O=OSLO,p=O.pl,C=O.city,o=[];const nm=o=>!o?'-':o.me?'ME':o.l?o.l.M.n+o.l.r:o.st!==undefined?'ped':(CAR[o.ty]||{}).n+(o.id||'');const ca=Math.cos(p.a),sa=Math.sin(p.a),rel=c=>'fwd '+((c.x-p.x)*ca+(c.y-p.y)*sa).toFixed(1)+' left '+(-(c.x-p.x)*sa+(c.y-p.y)*ca).toFixed(1)+' turn '+(Math.atan2(Math.sin((c.a||0)-p.a),Math.cos((c.a||0)-p.a))*57.3).toFixed(0);
              for(const c of C.traffic)if(Math.hypot(c.x-p.x,c.y-p.y)<28)o.push('T '+nm(c)+' '+rel(c)+' v'+c.v.toFixed(1)+' w'+c.wait.toFixed(0)+' lead '+nm(c.lead)+' gap'+c.gap.toFixed(1).slice(0,5)+' stop'+c.stop.toFixed(1).slice(0,5)+' '+c.why+(c.hold?' by '+nm(c.by):'')+' dyn'+c.dyn+' rev'+(c.rev||0));
              for(const c of C.idle)if(Math.hypot(c.x-p.x,c.y-p.y)<20)o.push('I '+nm(c)+' '+rel(c)+' dyn'+c.dyn);
              for(const c of C.svc)if(Math.hypot(c.x-p.x,c.y-p.y)<34)o.push('S '+nm(c)+' '+rel(c)+' v'+c.v.toFixed(1)+' w'+c.wait.toFixed(0)+' lead '+nm(c.lead)+' gap'+c.gap.toFixed(1).slice(0,5)+' stop'+c.stop.toFixed(1).slice(0,5));
              O.world.parked(p.x,p.y,16,(t,i,c)=>o.push('P '+nm(c)+' '+rel(c)));for(const c of C.peds)if(Math.hypot(c.x-p.x,c.y-p.y)<9)o.push('ped '+rel(c)+' st'+c.st);return o.join('\\n')}"""))
            pg.evaluate("()=>rel()");pg.screenshot(path='/home/claude/city/stk.png');break
        last=q
    print(r['clock']);b.close()
