from rt import *
import sys
x,y,secs=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3])
with sync_playwright() as p:
    b,pg,L=start(p);pg.evaluate(f"()=>{{OSLO.begin();OSLO_RACE.S.mode='free';const O=OSLO;O.st.hold=false;O.pl.car=null;O.pl.busy=1e9;O.pl.x={x};O.pl.y={y};O.st.free={{x:{x},y:{y}}};O.st.zoom=2.4;O.city.clear()}}");
    for i in range(6):load(pg)
    r=pg.evaluate("""secs=>{const O=OSLO,c=O.city,hits=[];const nm=o=>o.l?o.l.m+o.l.r:o.ty+'#'+o.id;const col=c.contacts;const orig=self.collide;
    window.svl={};const T0=c.touch;c.touch=function(q){if(!(q.dyn>0)&&hits.length<14)hits.push([c.t.toFixed(1),nm(q),'v'+(q.v||0).toFixed(1),q.x|0,q.y|0,'turn '+q.turn,'gap '+(+q.gap).toFixed(1),'stop '+(+q.stop).toFixed(1),'last '+!!q.last,'e '+(q.e&&q.e.k+'/'+q.e.w),'by '+(q.by?nm(q.by):''),'n:'+[...c.traffic,...c.svc].filter(o=>o!==q&&Math.hypot(o.x-q.x,o.y-q.y)<9).map(o=>nm(o)+' v'+o.v.toFixed(1)+' da'+(wrap(o.a-q.a)*57|0)+(o.l?' GAP'+o.gap+' late'+O.bus.late(o.l,o.k)+' stop'+o.stop+' n'+o.n:'')+' e'+(o.e?o.e.k+'/'+o.e.w:'')).join(';')]);return T0.call(this,q)};
    for(let i=0;i<secs*20;i++)O.tick(.05);
    const why=c.traffic.filter(t=>t.wait>12).map(t=>nm(t)+' w'+(t.wait|0)+' at '+(t.x|0)+','+(t.y|0)+' lead '+(t.lead?(t.lead===O.pl?'PLAYER':t.lead.st!==undefined&&t.lead.nerve?'ped st'+t.lead.st+' on'+t.lead.on+' v'+Math.hypot(t.lead.vx,t.lead.vy).toFixed(1):nm(t.lead)+' w'+((t.lead.wait||0)|0)+' v'+(t.lead.v||0).toFixed(1)):'-')+' gap '+(t.gap>1e8?'-':t.gap.toFixed(1))+' stop '+(t.stop>1e8?'-':t.stop.toFixed(1))+' a'+(t.a*57|0)+' off '+c.off(t.e,t.d,t.ln).toFixed(2)+' f'+t.e.f+' w'+t.e.w+' l'+t.e.l+' ps'+parkSides(t.e)+' leadA '+((t.lead&&t.lead.a||0)*57|0)+' why '+t.why+' box'+t.box+' hold '+t.hold+' k'+t.e.k+' '+(t.last?'LAST':'')+' by '+(t.by?nm(t.by)+(t.by.wait|0):''));
    return[hits,why,c.svc.filter(o=>o.wait>8).map(o=>nm(o)+' id'+o.id+' w'+(o.wait|0)+' '+(o.x|0)+','+(o.y|0)+' lead '+(o.lead?nm(o.lead)+' v'+(o.lead.v||0).toFixed(1):'')+' gap '+o.gap+' stop '+o.stop+' by '+(o.by?nm(o.by):''))]}""",secs)
    for q in r:
        print('---');[print(z) for z in q]
    print(L[:3]);b.close()
