// WebGL2 renderer. All positions sent to the GPU are relative to the camera target, so precision holds across the city.
const Gfx=(()=>{
const cv=document.getElementById('view'),gl=cv.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance'});
if(!gl)return null;
const HDR=!!gl.getExtension('EXT_color_buffer_float')||!!gl.getExtension('EXT_color_buffer_half_float');gl.getExtension('OES_texture_float_linear');
const maxAn=gl.getExtension('EXT_texture_filter_anisotropic');
const F=HDR?gl.RGBA16F:gl.RGBA8,FT=HDR?gl.HALF_FLOAT:gl.UNSIGNED_BYTE;
const HEAD=`#version 300 es
precision highp float;precision highp sampler2DShadow;precision highp sampler2DArray;
`;
const LIGHT=`
uniform sampler2DShadow uSh;uniform mat4 uShM;uniform vec3 uSun,uSunC,uSky,uGnd,uEye;uniform sampler2D uAO,uLM;uniform sampler2DArray uT;
uniform vec4 uArea;uniform float uNight,uSnow,uTime,uCut;uniform vec2 uCm;
uniform sampler2D uSv;uniform highp sampler2D uHt;uniform vec4 uHo;float hq(ivec2 i){return texelFetch(uHt,i&2047,0).r;}float hz(vec2 p){p=p*uHo.z+uHo.xy;vec2 f=floor(p);ivec2 i=ivec2(f);f=p-f;return mix(mix(hq(i),hq(i+ivec2(1,0)),f.x),mix(hq(i+ivec2(0,1)),hq(i+ivec2(1,1)),f.x),f.y);}
float sky(vec2 p){return texture(uSv,(p*uHo.z+uHo.xy+.5)/2048.).r;}
float shadow(vec3 p,vec3 n){
  vec3 c=(uShM*vec4(p+n*.16+uSun*.05,1.)).xyz*.5+.5;if(any(greaterThan(abs(c-.5),vec3(.499))))return 1.;
  float s=0.,t=1./float(textureSize(uSh,0).x);
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)s+=texture(uSh,vec3(c.xy+vec2(x,y)*t*1.25,c.z));return s/9.;}
vec2 auv(vec2 p){return (p-uArea.xy)*uArea.z*.5+.5;}
vec3 lamps(vec3 p,vec3 n){vec3 l=texture(uLM,auv(p.xy)).rgb;if(l.r+l.g+l.b<.001)return l;p.z-=hz(p.xy);float up=max(n.z,0.);return l*mix(smoothstep(13.,1.5,p.z)*.8,smoothstep(7.5,3.,p.z),up);}
vec3 lit(vec3 a,vec3 n,vec3 p,float ao){
  float d=max(dot(n,uSun),0.);if(d>0.)d*=shadow(p,n);
  return a*(mix(uGnd,uSky,n.z*.5+.5)*ao+uSunC*d+lamps(p,n));}
// open a soft hole where something stands between the camera and the player
uniform vec4 uMe;
void peek(vec3 p,float r){vec3 d=normalize(uEye-uMe.xyz),q=p-uMe.xyz;float t=dot(q,d);if(t<2.2||uMe.w<.5)return;float k=length(q-d*t)/r;if(k<1.&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>smoothstep(.45,1.,k)*.9+.06)discard;}
vec3 lin(vec3 c){return c*c*(c*.305+.695);}
vec4 tx(vec2 w,int l){return texture(uT,vec3(w,float(l)));}
`;
const FOG=``;
const prog=(vs,fs,name)=>{
  const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){const o=gl.createShader(t);gl.shaderSource(o,HEAD+s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(name+': '+gl.getShaderInfoLog(o));gl.attachShader(p,o)}
  ['aP','aU','aN','aC','iA','iB','iC','iD'].forEach((n,i)=>gl.bindAttribLocation(p,i,n));
  gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(name+': '+gl.getProgramInfoLog(p));
  const u={};for(let i=0,n=gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i<n;i++){const a=gl.getActiveUniform(p,i);u[a.name]=gl.getUniformLocation(p,a.name)}
  return{p,u};
};
const VS=`layout(location=0)in vec3 aP;layout(location=1)in vec4 aU;layout(location=2)in vec4 aN;layout(location=3)in vec4 aC;
uniform mat4 uVP;uniform vec2 uOff;out vec3 vP,vN;out vec4 vU;flat out vec4 vC;
void main(){vP=vec3(aP.xy+uOff,aP.z);vN=aN.xyz;vU=aU;vC=aC;gl_Position=uVP*vec4(vP,1.);}`;
const ground=prog(VS,LIGHT+`
in vec3 vP,vN;in vec4 vU;flat in vec4 vC;out vec4 o;uniform float uElev;
// colour, texture layer | texture size in metres
const vec4 MT[35]=vec4[35](vec4(.36,.44,.22,0),vec4(.39,.44,.26,0),vec4(.25,.29,.17,1),vec4(.59,.57,.535,3),vec4(.315,.31,.315,2),vec4(.50,.48,.46,4),vec4(.60,.54,.45,5),vec4(.78,.70,.53,6),vec4(.56,.54,.51,7),vec4(0),
vec4(.29,.47,.24,0),vec4(.62,.27,.20,2),vec4(.44,.40,.37,13),vec4(.66,.61,.33,14),vec4(.31,.38,.20,1),vec4(.25,.66,.74,2),vec4(.33,.33,.35,2),vec4(.38,.44,.24,1),vec4(.56,.47,.36,5),vec4(.52,.42,.38,1),
vec4(.55,.44,.33,8),vec4(.62,.32,.22,2),vec4(.555,.545,.525,2),vec4(.45,.45,.46,2),vec4(.47,.39,.29,5),vec4(.44,.40,.40,2),vec4(.58,.56,.53,2),vec4(1),vec4(1),vec4(1),vec4(.86,.86,.84,2),vec4(.62,.64,.68,2),vec4(.55,.52,.50,2),vec4(.8,.9,.9,2),vec4(.85,.85,.83,2));
const float MS[35]=float[35](8.,8.,16.,8.,8.,4.,4.,16.,16.,8.,8.,8.,8.,32.,16.,8.,8.,16.,8.,4.,4.,8.,8.,8.,8.,8.,8.,8.,8.,8.,4.,4.,4.,8.,4.);
float ln(float v,float c,float h){float f=fwidth(v)+.001;return clamp((h+f*.5-abs(v-c))/f,0.,1.);}
const float CYW[8]=float[8](0.,1.2,1.5,1.8,2.,2.2,2.5,3.);
float sg2(vec2 p,vec2 a,vec2 b){vec2 u=p-a,v=b-a;return length(u-v*clamp(dot(u,v)/dot(v,v),0.,1.));}
void main(){
  if(uElev>.5)peek(vP,6.);int m=int(vC.a*255.+.5);vec2 w=vP.xy+uCm;vec3 n=normalize(vN);float al=1.;
  vec3 z=tx(w/64.,15).rgb;float big=tx(w/512.,15).b,mid=tx(w/128.+.37,15).b;
  float ao=mix(1.,.62,smoothstep(.12,.95,texture(uAO,auv(vP.xy)).r)*(1.-uElev))*mix(mix(.34,1.04,sky(vP.xy)),1.,uElev*.6);
  if(m==9){ // sea, lakes, river
    vec2 a=tx(w/32.+uTime*vec2(.006,.009),15).rg+tx(w/16.-uTime*vec2(.013,.005),15).rg*.7+tx(w/128.+uTime*.003,15).rg*.8-1.25;
    vec3 N=normalize(vec3(a*.62,1.)),V=normalize(uEye-vP),H=normalize(V+uSun);
    vec3 b=mix(vec3(.010,.045,.062),vec3(.020,.078,.090),smoothstep(.3,.7,big*.6+mid*.4));
    float fr=.03+.6*pow(1.-max(dot(N,V),0.),4.),sh=shadow(vP,vec3(0,0,1));
    vec3 c=b*(uSky*1.3+uSunC*max(uSun.z,.1)*.75*(sh*.6+.4))+uSky*fr*1.4+uSunC*sh*(pow(max(dot(N,H),0.),420.)*mix(5.,2.2,uNight)+pow(max(dot(N,H),0.),60.)*.05);
    c+=texture(uLM,auv(vP.xy+a*7.)).rgb*.16*(.5+a.x+a.y);
    o=vec4(max(c,0.),1.);return;
  }
  if(m==31||m==32){ // rails
    float v=abs(vU.x),r=ln(v,.7175,m==31?.055:.06),g=ln(v,m==31?.63:.7175,m==31?.05:.0);vec3 c=lin(vec3(.62,.63,.66));al=r;
    if(m==32){float sl=step(abs(fract(vU.y/.65)-.5),.2)*step(v,1.25);c=mix(lin(vec3(.42,.38,.34))*(.7+.6*z.b),c,r);al=max(r,sl);c=mix(c,vec3(.8),uSnow*(1.-r)*.6);}
    else{al=max(r,g*.75);c=mix(vec3(.02),c,r);}
    if(al<.02)discard;o=vec4(lit(c,vec3(0,0,1),vP,ao)*(1.),al);return;
  }
  if(m==33){float f=tx(w/8.+uTime*.01,15).b;al=(1.-vU.x)*(.04+.22*smoothstep(.45,.75,f+.25*sin(uTime*.7+vU.y*.12+vU.x*3.)))*(1.-vU.x);o=vec4(vec3(.75,.85,.86)*(uSky*1.4+uSunC*.7),al*.8);return;}
  if(m==35){ // bicycle and arrow painted in a bike lane, seen by the one who rides there
    vec2 p=vU.xy;float d=9.;
    if(p.y<1.){vec2 q=vec2(p.x,p.y/1.25+.02);vec2 a=vec2(-.36,-.24),b=vec2(.36,-.24),k=vec2(.02,-.24),h=vec2(-.22,.26),s=vec2(.17,.26);
      d=min(abs(length(q-a)-.27),abs(length(q-b)-.27))-.035;
      d=min(d,min(min(sg2(q,b,k),sg2(q,k,h)),min(sg2(q,h,s),min(sg2(q,k,s+vec2(.03,.13)),min(sg2(q,b,s),sg2(q,a,h+vec2(.03,.15))))))-.034);
      d=min(d,min(sg2(q,vec2(.12,.40),vec2(.30,.40)),sg2(q,vec2(-.32,.42),vec2(-.13,.42)))-.04);}
    else{d=max(abs(p.x)-.075,abs(p.y-1.95)-.55);d=min(d,max(abs(p.x)*.86+(p.y-3.)*.5,2.4-p.y));}
    float f=fwidth(p.x)+fwidth(p.y)*.5+.001;al=clamp(.5-d/f,0.,1.)*(.72+.28*smoothstep(.3,.6,z.b));if(al<.02)discard;
    al*=1.-.6*uSnow;o=vec4(lit(lin(vec3(.82)),n,vP,ao),al);return;}
  int mt=m==38?5:m==39?3:m>35?4:m;vec4 T=MT[mt];vec3 t=tx(w/MS[mt],int(T.a)).rgb;vec3 c=lin(T.rgb)*pow(t*2.,vec3(1.5));
  float sn=uSnow;
  if(m<3||m==10||m==14||m==17||m==13){float q=smoothstep(.25,.75,big*.5+mid*.5);c*=mix(vec3(.80,.86,.78),vec3(1.22,1.13,1.05),q);
    if(m==10){c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,.62)*vec3(.98,.86,.90);c*=.93+.14*step(.5,fract((w.x+w.y*.35)/11.));}
    if(m==1)c=mix(c,lin(vec3(.50,.47,.32))*t.g*2.,.30*smoothstep(.55,.7,z.b));}
  else c*=.88+.24*mix(big,mid,.5);
  if(m>=3&&m<=6&&vU.w>0.){ // carriageway
    float v=vU.x,hw=vU.w,jd=min(vU.y,vU.z);int cr=int(vC.r*255.+.5),g=int(vC.g*255.+.5),cb=int(vC.b*255.+.5),nl=g&15;float k=float(cr&15);bool ow=(g&16)!=0;
    if(m==4){
      float bl=CYW[(cr>>4)&7],br=CYW[(g>>5)&7],V=v-(br-bl)*.5,H=hw-(bl+br)*.5; // V and H: the part for cars
      float lw=2.*H/float(max(nl,1)),wt=abs(abs(fract((V+H)/lw)-.5)-.26);c*=1.-.13*smoothstep(.12,.0,wt)*step(k,5.5)*step(abs(V),H);
      c*=1.-.18*smoothstep(.5,.75,tx(w/32.,15).b)*step(k,5.5);
      float mk=0.;vec3 mc=vec3(.80);
      if(jd>0.&&k<4.5){
        float wear=.55+.45*smoothstep(.35,.6,t.r+z.b*.3);
        if(!ow){float d=k<1.5||nl>=4?1.:step(fract(vU.y/8.),.5);float a=nl>=4?max(ln(V,.14,.06),ln(V,-.14,.06)):ln(V,0.,.065);a*=d*wear;if(a>mk){mk=a;mc=vec3(.85,.56,.07);}
          if(nl>=4)for(int i=1;i<nl;i++){if(i*2==nl)continue;float q=ln(V,-H+float(i)*lw,.06)*step(fract(vU.y/12.),.33)*wear;if(q>mk){mk=q;mc=vec3(.8);}}}
        else for(int i=1;i<nl;i++)mk=max(mk,ln(V,-H+float(i)*lw,.07)*step(fract(vU.y/12.),.33)*wear);
        if(k<2.5&&bl+br==0.){float e=ln(abs(v),hw-.32,.06)*wear;if(e>mk){mk=e;mc=k<1.5&&ow&&v>0.?vec3(.85,.56,.07):vec3(.8);}}
      }
      c=mix(c,lin(mc)*1.05,mk*.9);sn*=mix(.32,1.,smoothstep(hw*.55,hw,abs(v)));sn*=k>6.5?1.:.8;
    }
    if((cb&1)!=0&&m!=6){float q=smoothstep(hw-.17,hw-.14,abs(v));if(vU.y>-90.)c=mix(c,lin(vec3(.70,.68,.65))*(.8+.4*t.r),q);}
    if(m==6||m==5)sn*=.75;
  }
  if(m==37){ // bike lane: red, with a dashed white line towards the cars, or a solid one where it is raised
    int f=int(vC.r*255.+.5);float v=(f&1)!=0?vU.x+vU.w:vU.w-vU.x;if((f&4)!=0)c=lin(vec3(.455,.262,.228))*pow(t*2.,vec3(1.1))*(.86+.22*mix(z.b,big,.4));
    float e=ln(v,.1,.09)*((f&2)!=0?1.:step(fract(vU.y/2.),.5))*(.62+.38*smoothstep(.3,.6,t.r+z.b*.3));c=mix(c,lin(vec3(.8))*1.05,e*.9);al=(f&4)!=0?max(e,step(.1,v)):e;if(al<.02)discard;sn*=.75;}
  if(m==39)c=lin(vC.rgb)*pow(t*2.,vec3(1.3))*(.82+.3*z.b);
  if(m==38){ // the square in front of the university: circles of red and grey setts, joined by waves of dark ones
    vec2 q=vec2((vU.x-33.75)/5.25,(vU.y+13.4)/4.7),k=vec2(5.25,4.7),p=(q-floor(q+.5))*k;float r=length(p),f=fwidth(vU.x)*.5+fwidth(vU.y)*.5+.004;
    #define RG(a) clamp((a-r)/f+.5,0.,1.)
    vec3 G=vec3(.50,.49,.45),D=vec3(.20,.205,.215),E=vec3(.50,.325,.285),C=G;vec2 e=(fract(q)-.5)*k;
    for(int i=0;i<2;i++){float s=i==0?1.:-1.;vec2 d=normalize(vec2(k.x*s,k.y));float a=dot(e,d),b=e.x*d.y-e.y*d.x;C=mix(C,D,clamp((.085-abs(b-.46*sin(a*2.)))/f+.5,0.,1.)*step(abs(a),1.6));}
    C=mix(C,D,RG(2.06));C=mix(C,E,RG(1.93));C=mix(C,G,RG(1.56));C=mix(C,D,RG(1.22));C=mix(C,E,RG(1.10));C=mix(C,G,RG(.76));C=mix(C,D,RG(.46));C=mix(C,E,RG(.34));
    c=lin(C)*pow(t*2.,vec3(1.25))*(.85+.25*z.b);sn*=.8;}
  if(m==36){int f=int(vC.r*255.+.5);if((f&1)!=0)c=lin(vec3(.455,.262,.228))*pow(t*2.,vec3(1.1))*(.86+.22*z.b);if((f&2)==0)c=mix(c,lin(vec3(.85,.56,.07)),ln(vU.x,0.,.05)*step(fract(vU.y/4.),.25)*.85);sn*=.7;}
  if(m==30){float s=step(fract(vU.x/1.0),.5);if(s<.5)discard;c*=.75+.3*z.b;al=.92;sn*=.35;}
  if(m==26)c*=.72+.45*step(.5,fract(vU.y/.7));
  if(m==34)sn*=.6;
  if(m==11&&vU.w==0.)c*=1.;
  if(sn>0.){float q=clamp(sn*1.75-.62*(1.-z.b)-.35*(1.-t.g),0.,1.);c=mix(c,vec3(.56,.60,.66)*(.80+.30*z.b+.12*t.g)*(m==3||m==23||m==22||m==5?.80:1.),smoothstep(.2,.8,q)*max(n.z,0.)*(m==3||m==23||m==5?.55+.35*smoothstep(.4,.62,z.b):.97));}
  o=vec4(lit(c,n,vP,ao),al);
}`,'ground');
const bld=prog(VS,LIGHT+`
in vec3 vP,vN;in vec4 vU;flat in vec4 vC;out vec4 o;
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*97.);}
void main(){
  peek(vP,6.);int m=int(vC.a*255.+.5);vec3 n=normalize(vN),c=lin(vC.rgb),em=vec3(0);vec2 w=vP.xy+uCm;float ao=1.,sp=0.;
  float u=vU.x,v=vU.y,sd=vU.z;float sn=uSnow*smoothstep(.35,.7,n.z);
  if(m<9){ // facades: openings with real depth, seen from the eye and from the sun
    float H=vU.w,seed=sd<0.?-sd-1.:fract(sd),nb=sd<0.?-1.:floor(sd);vec2 px=max(fwidth(vec2(u,v)),vec2(.002));vec3 V=normalize(uEye-vP),T=vec3(-n.y,n.x,0.);
    vec3 Vw=vec3(dot(V,T),V.z,max(dot(V,n),.12)),Sw=vec3(dot(uSun,T),uSun.z,dot(uSun,n));float sun=Sw.z>.0?Sw.z*shadow(vP,n):0.,lt=1.;
    ao=mix(clamp(sky(vP.xy+n.xy*2.4)*1.05,.22,1.),1.,smoothstep(.1,1.,v/max(H,4.)))*mix(.72,1.,smoothstep(-.3,2.5,v));
    c=mix(vec3(dot(c,vec3(.3,.6,.1))),c,.80);
    vec3 t=tx(vec2(u,v)/8.,12).rgb,nn=n;float st=tx(vec2(u/30.+seed*3.,v/14.),15).b;vec3 body=c*mix(vec3(1),t*2.,.45)*(.90+.2*st);
    float hv=smoothstep(.05,.02,px.y);if(m==1)body*=.90+.14*mix(.7,step(.2,fract(v/.2)),hv);
    c=body;float gls=0.;vec3 gn=n;vec3 wc=vec3(0);
    if(m==3||(m==4&&seed<.5)){ // office fronts: curtain wall, ribbon windows or deep grid
      float fl=m==4?5.2:3.7,mw=seed<.45?1.5:seed<.75?1.8:2.7;vec2 g=vec2(u/mw,(v-.2)/fl),id=floor(g),q=(g-id)*vec2(mw,fl);float D=seed<.45?.05:seed<.75?.14:.34;
      vec2 hf=seed<.45?vec2(mw*.5-.035,fl*.5-.06):seed<.75?vec2(mw*.5-.03,1.02):vec2(mw*.5-.30,fl*.5-.42),ct=vec2(mw*.5,seed<.45?fl*.5:seed<.75?fl*.5+.15:fl*.5+.1);
      vec2 p=q-ct,e=p-Vw.xy/Vw.z*D,z2=e+Sw.xy/max(Sw.z,.05)*D;float ok=step(v,H-.35)*step(.25,v);
      vec2 bp=clamp((hf-abs(p))/px+.5,0.,1.),be=clamp((hf-abs(e))/px+.5,0.,1.),bs=clamp((hf-abs(z2))/(px+.03)+.5,0.,1.);
      float fz=smoothstep(.35,1.1,max(px.x,px.y*.6)),o_=mix(bp.x*bp.y,4.*hf.x*hf.y/(mw*fl),fz)*ok,gi=mix(be.x*be.y,1.,fz);
      if(seed<.45){float sp_=1.-smoothstep(-px.y,px.y,e.y+hf.y-.95);c=mix(vec3(.30,.32,.34)*(.55+.5*body),c,.35);wc=mix(body*.14+vec3(.010,.014,.017),body*.32+.012,sp_*(1.-fz*.5));gls=o_*(1.-.55*sp_);}
      else{wc=body*.05+vec3(.012,.017,.021);gls=o_*gi;}
      float k=h1(id+floor(seed*977.));gn=normalize(n+(vec3(k,fract(k*17.),fract(k*31.))-.5)*.035);wc*=.75+.5*k;
      float cur=step(.72,fract(k*7.3))*step(seed,.75)*.0+step(.8,fract(k*7.3));wc=mix(wc,vec3(.30,.30,.28),cur*.35*(1.-fz));
      lt=mix(1.,mix(bs.x*bs.y,.8,fz),o_);vec3 rv=body*.8;c=mix(c,mix(rv,wc,gi),o_);
      if(o_>.0&&gi<.5&&e.y<-hf.y)nn=normalize(mix(n,vec3(0,0,1),.8));
      float on=step(k,.20+.22*seed)*uNight;em=gls*on*mix(vec3(1.,.66,.30),vec3(1.,.86,.64),fract(k*37.))*.55*(.3+.7*fract(k*91.));
      c*=mix(1.,.8,step(H-.45,v)*step(v,H-.38));
    }else if(m!=8&&m!=7&&m!=0){
      float bw=m==1?2.4:m==4?4.2:m==5?4.6:2.05+.75*fract(seed*13.),g0=m==6?4.3:m==5?0.:m==4?5.:m==1?2.9:mix(3.3,4.1,step(.45,fract(seed*5.))),fh=m==4?5.:m==1?2.8:m==5?H:mix(3.15,3.7,fract(seed*7.));
      bool gf=v<g0,shop=gf&&m==6;float k=gf?-1.:floor((v-g0)/fh),id=floor(u/bw),x=u-(id+.5)*bw,y=gf?v-g0*.5:v-g0-(k+.5)*fh,D=shop?.35:m==1?.08:.20;
      vec2 hf=m==5?vec2(.75,H*.24):m==4?vec2(1.15,1.7):m==1?vec2(.52,.68):vec2(.50+.12*fract(seed*3.),.86+.12*fract(seed*11.));float cy=m==5?.02*H:.06;
      if(shop){hf=vec2(bw*.5-.20,1.42);cy=-.28;}else if(gf&&m!=1){hf.y=min(hf.y,g0*.5-.62);cy=.18;}else if(k<.5&&m==2)hf.y+=.10;
      float top=gf?g0:g0+(k+1.)*fh,ok=(nb<0.||(id>=0.&&id<nb)?1.:0.)*step(top,H-(m==1?-.3:.25))*step(m==5?7.:0.,H);
      vec2 p=vec2(x,y-cy),e=p-Vw.xy/Vw.z*D,z2=e+Sw.xy/max(Sw.z,.05)*D;
      if(m==5){float a_=max(0.,p.y-hf.y+.75);hf.x=sqrt(max(.01,.5625-a_*a_));}
      vec2 bp=clamp((hf-abs(p))/px+.5,0.,1.),be=clamp((hf-abs(e))/px+.5,0.,1.),bs=clamp((hf-abs(z2))/(px+.03)+.5,0.,1.);
      float fz=smoothstep(.22,.75,max(px.x,px.y*.6)),in_=mix(bp.x*bp.y,4.*hf.x*hf.y/(bw*fh),fz)*ok,gi=mix(be.x*be.y,1.,fz),h_=h1(vec2(id,k)+floor(seed*977.));
      float nr=1.-fz;bool cl=m==2||m==6||m==4;vec3 tr=mix(body,vec3(dot(body,vec3(.34)))*1.1+.10,.45); // dressed stone round openings and bands
      if(cl){
        float sur=clamp((hf.x+.16-abs(p.x))/px.x+.5,0.,1.)*clamp((hf.y+.18-abs(p.y))/px.y+.5,0.,1.)*ok*nr*(shop?0.:1.);c=mix(c,tr,sur*.75);
        float sl=clamp((hf.x+.24-abs(p.x))/px.x+.5,0.,1.)*clamp((.07-abs(p.y+hf.y+.10))/px.y+.5,0.,1.)*ok*nr*(shop?0.:1.);c=mix(c,tr*1.15,sl);
        float su=clamp((hf.x+.22-abs(p.x))/px.x+.5,0.,1.)*smoothstep(.42,.10,-(p.y+hf.y+.10))*step(p.y+hf.y+.17,0.)*ok*nr*(shop?0.:1.);lt*=1.-.55*su*step(.02,Sw.z);
        if(gf&&!shop&&fract(seed*5.)>.45)c*=1.-.20*clamp((.03-abs(fract(v/.48)-.5)*.48)/px.y+.5,0.,1.)*nr;
        float bd=clamp((.15-abs(v-g0-.02))/px.y+.5,0.,1.)*step(g0+1.,H);c=mix(c,tr*1.08,bd*.8*nr);lt*=1.-.5*smoothstep(.34,0.,g0-.17-v)*step(v,g0-.17)*step(g0+1.,H)*step(.02,Sw.z)*nr;
        if(v<.65)c=mix(c,vec3(.17,.165,.155)*(t.g*2.),.75);
        if(H>7.){float cr=H-v;c=mix(c,tr*1.05,smoothstep(.62+px.y,.62,cr)*.8);float dn=.38*Sw.y/max(Sw.z,.12);lt*=1.-.75*step(.0,cr)*smoothstep(.12+min(dn,2.2),min(dn,2.2)*.8,cr)*step(.5,cr)*step(.02,Sw.z);}
      }
      float fr=0.;vec3 fc=m==1?vec3(.75):fract(seed*23.)<.7?vec3(.62,.61,.58):vec3(.05,.055,.055);
      if(shop){fr=max(clamp((.05-abs(abs(e.x)-hf.x+.05))/px.x+.5,0.,1.),clamp((.05-abs(e.y-hf.y+.55))/px.y+.5,0.,1.));fc=vec3(.045);}
      else{vec2 ed=hf-abs(e);fr=max(max(clamp((.075-ed.x)/px.x+.5,0.,1.),clamp((.075-ed.y)/px.y+.5,0.,1.)),max(clamp((.038-abs(e.x))/px.x+.5,0.,1.),clamp((.035-abs(e.y-hf.y*.38))/px.y+.5,0.,1.)));}
      fr*=nr;wc=mix(vec3(.016,.020,.024),vec3(.05,.048,.043),h_*h_);if(!shop)wc=mix(wc,vec3(.36,.34,.30),step(.74,fract(h_*13.))*.42*step(fract(h_*29.)*1.2-.7,e.y));
      if(shop)wc=mix(vec3(.05,.045,.04),vec3(.16,.13,.10)*(.4+h_)+vec3(h_,fract(h_*7.),fract(h_*19.))*.05,.6*step(e.y,.2)*(.4+.6*fract(h_*3.)));
      vec3 rv=tr*.9;c=mix(c,mix(rv,mix(wc,fc,fr),gi),in_);gls=in_*gi*(1.-fr);gn=normalize(n+(vec3(h_,fract(h_*17.),fract(h_*31.))-.5)*.05);
      if(in_>.5&&gi<.5&&e.y<-hf.y){nn=normalize(vec3(n.xy*.35,1.));if(uSnow>.5)c=mix(c,vec3(.7),.7);}
      lt*=mix(1.,mix(bs.x*bs.y,.75,fz),in_);
      if(shop){float fa=clamp((.27-abs(y-1.62))/px.y+.5,0.,1.)*step(g0+.6,H)*ok*step(.3,fract(h_*5.));vec3 sc=.04+.30*pow(vec3(fract(floor(id/3.)*.37+seed*9.),fract(floor(id/3.)*.73+seed*5.),fract(floor(id/3.)*.19+seed*3.)),vec3(2.));sc=mix(vec3(dot(sc,vec3(.33))),sc,.6);c=mix(c,sc,fa*nr*.85);em+=sc*fa*nr*uNight*.9;}
      float on=(shop?step(.12,h_):step(h_,.30))*uNight;em+=gls*on*mix(vec3(1.,.60,.24),vec3(1.,.82,.58),fract(h_*37.))*(shop?1.2:.85)*(.3+.7*fract(h_*91.));
    }
    if(m==8){c=mix(c,vec3(.5,.62,.62),.6)*(.8+.4*step(.06,fract(u/1.2)));em=vec3(.9,.65,.4)*uNight*.4;}
    if(nn!=n&&Sw.z>0.)sun=max(dot(nn,uSun),0.)*shadow(vP,n);
    vec3 r=c*(mix(uGnd*1.15,uSky,nn.z*.5+.5)*ao+uSunC*sun*lt+lamps(vP,n))+em;
    if(gls>.01){vec3 R=reflect(-V,gn);float f=(m==3||m==4?.16:.07)+.8*pow(1.-max(dot(gn,V),0.),4.);vec3 ev=mix(uGnd*.55+uSunC*.035,uSky*1.25,smoothstep(-.55,.35,R.z));r+=gls*f*(ev+uSunC*pow(max(dot(R,uSun),0.),220.)*6.*step(.02,sun));}
    o=vec4(r,1.);return;
  }else if(m>=40&&m<44){ // neon, gold, lit pools and dance floors, for the buildings in data/extra.json
    vec3 V=normalize(uEye-vP);
    if(m==40){o=vec4(c*(.75+.25*uSky+2.6*uNight)*(.93+.07*sin(uTime*2.+w.x*.3)),1.);return;}
    if(m==41){vec3 R=reflect(-V,n);float s=max(dot(R,uSun),0.);vec3 e=mix(uGnd*.7,uSky*1.5,smoothstep(-.4,.6,R.z));o=vec4(lit(c*.45,n,vP,1.)+c*(e+lamps(vP,n)*.6+uSunC*(pow(s,40.)*2.5+pow(s,6.)*.5)),1.);return;}
    if(m==42){float a=sin(w.x*2.1+uTime*1.1+sin(w.y*1.7+uTime*.8)*1.3),b=sin(w.y*2.3-uTime*.9+sin(w.x*1.9-uTime*.7)*1.3),k=pow(1.-abs(a+b)*.5,4.);c*=.8+.7*k;vec3 R=reflect(-V,normalize(n+vec3(a,b,0.)*.03));o=vec4(lit(c,n,vP,1.)+c*uNight*(1.3+.8*k)+uSunC*pow(max(dot(R,uSun),0.),120.)*2.,1.);return;}
    vec2 g=vec2(u,v)/1.1,f=fract(g);float q=h1(floor(g)+floor(uTime*1.6)*7.);vec3 d=.5+.5*cos(6.283*(q+vec3(0.,.33,.67)));d*=d*step(.05,f.x)*step(.05,f.y);o=vec4(lit(d*.5+.02,n,vP,1.)+d*(.35+1.5*uNight),1.);return;
  }else{
    vec3 z=tx(w/64.,15).rgb;
    if(m==20){vec3 t=tx(vec2(u,v)/4.8,9).rgb;c*=pow(t*2.,vec3(1.3))*(.80+.26*z.b);c=mix(c,c*vec3(.72,.78,.70),smoothstep(.52,.72,tx(vec2(u,v)/26.+vU.z,15).r)*.6);if(vU.w>0.)c*=mix(.7,1.,smoothstep(0.,.35,v));}
    else if(m==21){vec3 t=tx(vec2(u,v)/4.6,10).rgb;c*=pow(t*2.,vec3(1.5))*(.80+.4*z.b);if(vU.w>0.)c*=mix(.7,1.,smoothstep(0.,.35,v));sp=.3;}
    else if(m==22){vec3 t=tx(vec2(u,v)/16.,11).rgb;c*=pow(t*2.,vec3(1.2))*(.90+.20*z.b);vec2 pf=fwidth(vec2(u,v));float se=clamp((.03-abs(fract(v/1.05)-.5)*1.05)/pf.y+.5,0.,1.)*smoothstep(.16,.05,pf.y);c*=1.-.16*se;c*=1.-.14*smoothstep(.55,.75,tx(vec2(u,v)/40.+vU.z,15).r);}
    else if(m==44){ // brick, laid in courses
      vec2 b=vec2(u/.25,v/.077),pf=fwidth(b);b.x+=.5*mod(floor(b.y),2.);vec2 e=abs(fract(b)-.5),id=floor(b);float jo=max(smoothstep(.42,.48,e.y),smoothstep(.455,.485,e.x)),fd=smoothstep(.75,.25,max(pf.x,pf.y));
      c*=(.90+.20*z.b)*mix(1.,.84+.30*h1(id),fd);c=mix(c,c*.72+.03,jo*.75*fd+.13*(1.-fd));}
    else if(m==45){c*=.72+.42*tx(vec2(u,v)/3.,11).r*2.*.5+.18*z.b;c*=.86+.28*tx(vec2(u,v)/.9,15).g;} // rough granite
    else if(m==31){c*=.92+.12*z.b;sp=.35;}
    else if(m==32){vec2 pf=fwidth(w);c*=.78+.30*mix(step(.4,fract((w.x+w.y)*1.7)),.6,smoothstep(.1,.3,pf.x));sp=.25;}
    else if(m==30){vec3 t=tx(vec2(u,v)/8.,3).rgb;c=mix(c,c*t*2.,.35)*(.86+.12*z.b);vec2 pf=fwidth(vec2(u,v)),jo=clamp((.025-abs(fract(vec2(u/3.2,v/1.6))-.5)*vec2(3.2,1.6))/pf+.5,0.,1.);c*=1.-.22*max(jo.x,jo.y)*smoothstep(.2,.05,pf.x);}
    else if(m==24){vec2 f=fract(vec2(u,v)/1.6);c*=.75+.35*step(.05,f.x)*step(.05,f.y);sp=1.;em=vec3(1.,.8,.5)*uNight*.5;}
    else if(m==25){c*=.8+.3*step(.3,fract((u+v)*3.));}
    else if(m==29||m==27){vec3 t=tx(w/4.,1).rgb;c*=t*2.;}
    else{vec3 t=tx(vec2(u,v)/8.,2).rgb;c*=t*2.;}
    if(n.z<.3)ao=mix(.55,1.,smoothstep(0.,3.,v));
    float q=clamp(sn*1.9-.7*(1.-z.b)-.15,0.,1.);float pt=m==20||m==21?tx(vec2(u,v)/4.7,m==20?9:10).g:tx(vec2(u,v)/16.,11).g;c=mix(c,vec3(.58,.62,.68)*(.72+.34*z.b+.22*pt),smoothstep(.15,.7,q)*.93);sp*=1.-q;
  }
  vec3 r=lit(c,n,vP,ao)+em;
  if(sp>0.){vec3 V=normalize(uEye-vP),R=reflect(-V,n);float f=.06+.5*pow(1.-max(dot(n,V),0.),3.);r+=sp*f*(uSky*(.6+.6*max(R.z,0.))*.7+uSunC*pow(max(dot(R,uSun),0.),60.)*1.6);}
  o=vec4(r,1.);
}`,'building');
const TREEV=`layout(location=0)in vec3 aP;layout(location=1)in vec3 aU;layout(location=2)in vec3 aN;layout(location=4)in vec4 iA;uniform highp sampler2D uHt;uniform vec4 uHo;float hq(ivec2 i){return texelFetch(uHt,i&2047,0).r;}float hgt(vec2 p){p=p*uHo.z+uHo.xy;vec2 f=floor(p);ivec2 i=ivec2(f);f=p-f;return mix(mix(hq(i),hq(i+ivec2(1,0)),f.x),mix(hq(i+ivec2(0,1)),hq(i+ivec2(1,1)),f.x),f.y);}uniform mat4 uVP;uniform vec2 uOff;uniform float uTime,uKind,uSnowT,uFar;uniform vec4 uMe;uniform vec3 uEye;flat out float vF;out vec3 vP,vN,vU;flat out vec2 vS;
void main(){vec2 rd=(uEye.xy-uMe.xy)/max(uEye.z-uMe.z,1.);vF=uMe.w<.5?1.:smoothstep(.0,2.5,length(iA.xy+uOff-uMe.xy-rd*1.4*iA.z)-iA.z*1.02-1.2);float k=floor(iA.w),s=fract(iA.w),fat=1.;if(k>3.){k-=4.;fat+=.42*uFar;}if((uKind==1.)!=(k==1.)||(uSnowT>.5&&k!=1.&&aU.x<-.5&&aU.x>-1.5)){gl_Position=vec4(2,2,2,1);return;}
  float a=s*6.283*7.,c=cos(a),d=sin(a);mat2 R=mat2(c,d,-d,c);vec3 p=aP*iA.z*vec3(fat,fat,k==2.?.8:.92+.2*fract(s*29.));p.xy=R*p.xy*(.9+.2*fract(s*13.))*(k==1.?.68:1.);
  p.xy+=vec2(sin(uTime*1.1+s*40.+aP.z*2.),cos(uTime*.9+s*31.+aP.x*2.))*.016*p.z;
  vP=vec3(iA.xy+uOff+p.xy,p.z+hgt(iA.xy+uOff));vN=vec3(R*aN.xy,aN.z);vU=aU;vS=vec2(k,s);gl_Position=uVP*vec4(vP,1.);}`;
const tree=prog(TREEV,LIGHT+`
in vec3 vP,vN,vU;flat in vec2 vS;flat in float vF;out vec4 o;uniform sampler2D uLf;
void main(){peek(vP,8.5);if(vF<1.&&vU.x>-1.5){vec2 g=mod(floor(gl_FragCoord.xy),4.);if(fract(dot(g,vec2(.0625*5.,.0625*7.))+.03)>vF)discard;}vec3 n=normalize(vN);float s=vS.y,al=1.,lu=.62;bool con=vS.x==1.;vec3 c;
  if(vU.x<-1.5){c=mix(vec3(.085,.068,.05),vec3(.16,.14,.12),fract(s*5.))*vU.z;}
  else{vec4 q=vec4(0.,0.,0.,1.);if(vU.x>-.5){q=texture(uLf,vU.xy);float a=con?q.a:mix(q.a,min(1.,q.g*2.4),step(.5,uSnow));al=clamp((a-.42)/max(fwidth(a),.004)+.5,0.,1.);if(al<.06)discard;lu=con?q.r:mix(q.r,.5,step(.5,uSnow));}
    float h=fract(s*17.);c=con?mix(vec3(.020,.045,.020),vec3(.040,.070,.028),s):mix(vec3(.036,.070,.018),vec3(.078,.104,.026),h);
    if(!con){if(fract(s*53.)<.005&&vS.x==0.)c=vec3(.062,.026,.024);if(vS.x==2.)c*=.85;if(uSnow>.5)c=vec3(.075,.062,.052);}
    c*=(.42+1.10*lu)*vU.z;}
  float sh=max(dot(n,uSun),0.);float vis=shadow(vP,n);vec3 V=normalize(uEye-vP);
  c=mix(c,vec3(.58,.62,.68),uSnow*smoothstep(.35,.8,n.z+lu*.35-.2)*(con?.75:.45)*step(-1.,vU.x));
  vec3 r=c*(mix(uGnd,uSky,n.z*.5+.5)*mix(.45,1.05,vU.z)+uSunC*vis*(sh*.92+.10)+lamps(vP,n));
  if(vU.x>-.5&&uSnow<.5)r+=c*vec3(1.05,1.15,.5)*uSunC*vis*.15*(1.-sh);
  o=vec4(r,al);}`,'tree');
const obj=prog(`layout(location=0)in vec3 aP;layout(location=2)in vec3 aN;layout(location=3)in float aC;layout(location=4)in vec4 iA;layout(location=5)in vec4 iB;layout(location=6)in vec4 iC;uniform mat4 uVP;uniform vec2 uOff;uniform float uLift;uniform highp sampler2D uHt;uniform vec4 uHo;float hq(ivec2 i){return texelFetch(uHt,i&2047,0).r;}float hgt(vec2 p){p=p*uHo.z+uHo.xy;vec2 f=floor(p);ivec2 i=ivec2(f);f=p-f;return mix(mix(hq(i),hq(i+ivec2(1,0)),f.x),mix(hq(i+ivec2(0,1)),hq(i+ivec2(1,1)),f.x),f.y);}out vec3 vP,vN,vL;flat out vec4 vB;flat out float vM,vG,vW;
vec3 tilt(vec3 p){float c=cos(iC.x),s=sin(iC.x);p=vec3(p.x,p.y*c-p.z*s,p.y*s+p.z*c);c=cos(iC.y);s=sin(iC.y);return vec3(p.x*c-p.z*s,p.y,p.x*s+p.z*c);}
void main(){vG=iC.z;float c=cos(iA.w),d=sin(iA.w);mat2 R=mat2(c,d,-d,c);vec3 p=aP;float m=floor(aC+.5);
  if(m>=20.){float s=sin(iB.w)*(m==20.||m==23.?1.:-1.);if(m<22.)p.x+=s*.30*(1.-p.z/.9);else if(m<24.)p.x+=s*.24*(1.35-p.z);}
  vL=p;p=tilt(p-vec3(0,0,iC.w))+vec3(0,0,iC.w);vec3 nn=tilt(aN);vP=vec3(iA.xy+uOff+R*p.xy,iA.z+p.z+(uLift>.5?hgt(iA.xy+uOff):0.));vN=vec3(R*nn.xy,nn.z);vB=iB;vM=m;gl_Position=uVP*vec4(vP,1.);
  // under water: still drawn, in front of the surface, and the pixel below fades it by depth
  vW=0.;if(vG>=4.){float s=vG-4.;vW=vP.z-p.z+s;vec4 q=uVP*vec4(vP.xy,vP.z+s+.6,1.);gl_Position.z=q.z/q.w*gl_Position.w;}}`,LIGHT+`
in vec3 vP,vN,vL;flat in vec4 vB;flat in float vM,vG,vW;out vec4 o;
void main(){if(vG>.5&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>(vG>1.5?vG-2.:.46))discard;vec3 n=normalize(vN),c=vB.rgb,em=vec3(0);float sp=.35;int m=int(vM+.5);
  if(m==0){if(uSnow>0.&&vB.w<0.)c=mix(c,vec3(.58,.62,.68),smoothstep(.75,.95,n.z)*uSnow*.85);}
  else if(m==1){c=vec3(.012,.016,.020);sp=1.3;}
  else if(m==2){c=vec3(.018);sp=0.;}
  else if(m==3){c=vec3(.8);em=vec3(1.,.93,.78)*uNight*5.*step(0.,vB.w);}
  else if(m==4){c=vec3(.35,.01,.01);em=vec3(1.,.03,.02)*(uNight*1.3+(vB.w>.5&&vB.w<1.5?3.:0.))*step(0.,vB.w);}
  else if(m==5){c=vec3(.75);sp=.2;}
  else if(m==6){c=vec3(.09,.095,.10);}
  else if(m==7){c=vec3(.9,.75,.2);em=vec3(1.,.8,.3)*uNight*1.6;}
  else if(m==8){c=vec3(.16,.17,.18);sp=0.;}
  else if(m==20||m==21){c=vec3(.03,.035,.06);sp=0.;}
  else if(m==22||m==23){c*=.8;sp=0.;}
  else if(m==24){c=mix(vec3(.55,.33,.22),vec3(.28,.17,.11),step(.5,fract(vB.r*7.)));sp=0.;}
  else if(m==25){c=mix(vec3(.05,.03,.02),vec3(.45,.30,.12),fract(vB.g*9.));sp=0.;}
  else if(m==26)sp=0.;
  float dp=vG>=4.?vW-vP.z:0.;if(dp>0.&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>exp(-dp*.85))discard;
  vec3 r=lit(c,n,vP,.92)+em;
  if(sp>0.){vec3 V=normalize(uEye-vP),R=reflect(-V,n);float f=.05+.55*pow(1.-max(dot(n,V),0.),3.);r+=sp*(f*uSky*(.5+.8*max(R.z,0.))+uSunC*shadow(vP,n)*pow(max(dot(R,uSun),0.),90.)*1.3);}
  if(dp>0.)r=mix(r,vec3(.020,.078,.090)*(uSky*1.3+uSunC*.55),1.-exp(-dp*1.5));
  o=vec4(r,1.);}`,'object');
// splashes and rings on the water: position, age | size, seed
const wave=prog(`layout(location=0)in vec2 aP;layout(location=4)in vec4 iA;layout(location=5)in vec4 iB;uniform mat4 uVP;out vec2 q;flat out vec4 w;void main(){float R=2.5+9.*iB.x;q=aP*R;w=vec4(iA.w,iB.x,iB.y,R);gl_Position=uVP*vec4(iA.xy+q,iA.z+.12,1.);}`,`in vec2 q;flat in vec4 w;uniform vec3 uSky,uSunC;out vec4 o;
float h2(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
void main(){float r=length(q),t=w.x,s=w.y,g=0.,n=vn(q*1.6+w.z*40.)*.6+vn(q*4.1-w.z*70.)*.4;
  for(int i=0;i<4;i++){float u=t-float(i)*.42;if(u>0.){float R=.5*s+u*(1.2+1.9*s),d=(r-R)/(.13+.12*u);g+=exp(-d*d)*exp(-u*1.5)*(.10+.62*n);}}
  float R0=s*(1.6+2.2*(1.-exp(-t*2.2))),f=smoothstep(R0,R0*.3,r+(n-.5)*1.7*s)*exp(-t*1.05)*smoothstep(.62,.36,1.-n-.35*exp(-t*2.));
  float a=atan(q.y,q.x),k=.55+.45*sin(a*9.+w.z*30.)*sin(a*5.-w.z*17.),R1=s*(1.+t*7.)*k,p=t<.7&&s>.45?smoothstep(R1,R1*.45,r)*(1.-t/.7)*(.6+.6*n):0.;
  float al=clamp(g*min(1.,s)+f*smoothstep(.2,.8,s)*1.05+p,0.,.9)*smoothstep(w.w,w.w*.75,r);if(al<.01)discard;o=vec4(vec3(.75,.85,.86)*(uSky*1.4+uSunC*.7),al);}`,'wave');
const dVS=`layout(location=0)in vec3 aP;uniform mat4 uVP;uniform vec2 uOff;uniform float uDrop;void main(){gl_Position=uVP*vec4(aP.xy+uOff,aP.z-uDrop,1.);}`;
const depth=prog(dVS,`void main(){}`,'depth');
// from high up the depth of the ground comes from a plain grid that never rises above it
const gridP=prog(`layout(location=0)in vec2 aP;uniform mat4 uVP;uniform vec2 uOff;uniform highp sampler2D uHt;uniform vec4 uHo;float hq(ivec2 i){return texelFetch(uHt,i&2047,0).r;}void main(){vec2 p=aP+uOff;ivec2 i=ivec2(floor(p*uHo.z+uHo.xy));float z=1e9;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)z=min(z,hq(i+ivec2(a*8,b*8)));gl_Position=uVP*vec4(p,z-.5,1.);}`,`void main(){}`,'grid');
const maskP=prog(dVS,`out vec4 o;void main(){o=vec4(1.);}`,'mask');
const dTree=prog(TREEV,`in vec3 vU;flat in vec2 vS;uniform sampler2D uLf;uniform float uSnowT;void main(){if(vU.x>-.5){vec4 q=texture(uLf,vU.xy);if((uSnowT>.5&&vS.x!=1.?q.g*2.:q.a)<.42)discard;}}`,'dtree');
const dObj=prog(`layout(location=0)in vec3 aP;layout(location=4)in vec4 iA;layout(location=6)in vec4 iC;uniform mat4 uVP;uniform vec2 uOff;uniform float uLift;uniform highp sampler2D uHt;uniform vec4 uHo;float hq(ivec2 i){return texelFetch(uHt,i&2047,0).r;}float hgt(vec2 p){p=p*uHo.z+uHo.xy;vec2 f=floor(p);ivec2 i=ivec2(f);f=p-f;return mix(mix(hq(i),hq(i+ivec2(1,0)),f.x),mix(hq(i+ivec2(0,1)),hq(i+ivec2(1,1)),f.x),f.y);}void main(){if(iC.z>.5){gl_Position=vec4(2,2,2,1);return;}float c=cos(iA.w),d=sin(iA.w);float r=cos(iC.x),s=sin(iC.x);vec3 p=aP-vec3(0,0,iC.w);p=vec3(p.x,p.y*r-p.z*s,p.y*s+p.z*r+iC.w);gl_Position=uVP*vec4(iA.xy+uOff+mat2(c,d,-d,c)*p.xy,iA.z+p.z+(uLift>.5?hgt(iA.xy+uOff):0.),1.);}`,`void main(){}`,'dobj');
const splat=prog(`layout(location=0)in vec2 aP;layout(location=4)in vec4 iA;layout(location=5)in vec4 iB;uniform vec4 uArea;uniform vec2 uOff;out vec2 q;out vec4 c;void main(){q=aP;c=iB;float a=iA.w;vec2 p=aP*iA.z;if(iB.w>0.)p=vec2(aP.x*.5+.5,aP.y*.38)*iA.z;p=mat2(cos(a),sin(a),-sin(a),cos(a))*p;gl_Position=vec4((iA.xy+uOff+p-uArea.xy)*uArea.z,0,1);}`,`in vec2 q;in vec4 c;out vec4 o;void main(){float f;if(c.w>0.){float x=q.x*.5+.5,y=q.y/(x*.85+.12);f=exp(-y*y*2.2)*smoothstep(0.,.10,x)*pow(1.-x,1.4)*1.6;}else{float d=max(0.,1.-dot(q,q));f=d*d*d*.75+d*.12*d;}o=vec4(c.rgb*f,1.);}`,'splat');
const lampSplat=prog(`layout(location=0)in vec2 aP;layout(location=4)in vec4 iA;uniform vec4 uArea;uniform vec2 uOff;uniform float uInt;out vec2 q;flat out vec3 c;void main(){q=aP;float h=fract(iA.x*.137+iA.y*.071);c=mix(vec3(1.,.66,.33),vec3(1.,.80,.58),step(.45,h))*uInt;vec2 d=vec2(cos(iA.w),sin(iA.w))*1.6;gl_Position=vec4((iA.xy+uOff+d+aP*17.-uArea.xy)*uArea.z,0,1);}`,`in vec2 q;flat in vec3 c;out vec4 o;void main(){float d=max(0.,1.-dot(q,q));o=vec4(c*(d*d*d*.8+d*d*.12),1.);}`,'lamp');
const FQ=`const vec2 Q[3]=vec2[3](vec2(-1,-1),vec2(3,-1),vec2(-1,3));out vec2 q;void main(){vec2 p=Q[gl_VertexID];q=p*.5+.5;gl_Position=vec4(p,0,1);}`;
const blur=prog(FQ,`in vec2 q;out vec4 o;uniform sampler2D uA;uniform vec2 uD;uniform float uTh;void main(){vec3 s=vec3(0);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)/14.);vec3 c=texture(uA,q+uD*float(i)).rgb;if(uTh>0.)c=min(max(c-uTh,0.),vec3(12.));s+=c*k;w+=k;}o=vec4(s/w,1.);}`,'blur');
const post=prog(FQ,`in vec2 q;out vec4 o;uniform sampler2D uA,uB,uB2;uniform float uExp,uTime,uFall,uDark,uAsp;uniform vec2 uCm;uniform vec3 uGrade;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){vec3 c=texture(uA,q).rgb;c+=texture(uB,q).rgb*.55+texture(uB2,q).rgb*.45;c*=uExp;c*=1.-uDark;
  c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);c=clamp(c,0.,1.);c=pow(c,vec3(1./2.2));
  float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,.98);c*=mix(vec3(1),uGrade,.5);
  if(uFall>0.){float s=0.;for(int i=0;i<4;i++){float z=6.+float(i)*5.;vec2 p=vec2(q.x*uAsp,q.y)*z+uCm*z*.012*(1.4-.2*float(i))+vec2(sin(uTime*.5+float(i))*.5,uTime*(.5+.12*float(i)));vec2 f=floor(p);float r=h(f+float(i)*17.);vec2 d=fract(p)-vec2(.2+.6*r,.2+.6*h(f+3.));s+=smoothstep(.05+.03*r,.01,length(d))*step(.45,r);}c=mix(c,vec3(.94,.96,1.),clamp(s,0.,1.)*.75*uFall);}
  vec2 v=q-.5;c*=1.-dot(v,v)*.42;c+=(h(q*731.+fract(uTime))-.5)*.012;o=vec4(c,1.);}`,'post');
const skid=prog(`layout(location=0)in vec3 aP;uniform highp sampler2D uHt;uniform vec4 uHo;float hq(ivec2 i){return texelFetch(uHt,i&2047,0).r;}float hgt(vec2 p){p=p*uHo.z+uHo.xy;vec2 f=floor(p);ivec2 i=ivec2(f);f=p-f;return mix(mix(hq(i),hq(i+ivec2(1,0)),f.x),mix(hq(i+ivec2(0,1)),hq(i+ivec2(1,1)),f.x),f.y);}uniform mat4 uVP;uniform vec2 uOff;out float a;void main(){a=aP.z;gl_Position=uVP*vec4(aP.xy+uOff,hgt(aP.xy+uOff)+.16,1.);}`,`in float a;out vec4 o;uniform vec4 uCol;void main(){o=vec4(uCol.rgb,a*uCol.a);}`,'skid');
const base=prog(`layout(location=0)in vec2 aP;uniform mat4 uVP;uniform vec4 uBox;out vec2 q;void main(){q=aP*.5+.5;gl_Position=uVP*vec4(mix(uBox.xy,uBox.zw,q),-.05,1.);}`,`in vec2 q;out vec4 o;uniform sampler2D uA;uniform vec3 uSky,uSunC;void main(){vec3 c=texture(uA,vec2(q.x,1.-q.y)).rgb;c*=c;o=vec4(c*(uSky*.9+uSunC*.6),1.);}`,'base');
const tun=prog(VS,LIGHT+`in vec3 vP,vN;in vec4 vU;flat in vec4 vC;out vec4 o;void main(){vec2 w=vP.xy+uCm;int m=int(vC.a*255.+.5);if(m==22){o=vec4(vec3(.16,.155,.15)*(.6+.5*tx(w/8.,2).r),1.);return;}vec3 c=vec3(.085,.085,.09)*tx(w/8.,2).rgb*2.;float hw=vU.w,l=pow(.5+.5*cos(vU.y/22.*6.283),3.);
 if(vC.r*255.<4.5&&(int(vC.g*255.+.5)&16)==0&&abs(vU.x)<.07&&fract(vU.y/8.)<.5)c=vec3(.7,.42,.05);if(abs(abs(vU.x)-hw+.3)<.06)c=vec3(.6);
 c*=.8+l*vec3(2.6,1.9,1.1)+texture(uLM,auv(vP.xy)).rgb*1.2;o=vec4(c,1.);}`,'tunnel');

// ---------- textures and targets
const tex=(w,h,f,fm,ty,flt=gl.LINEAR,wrap=gl.CLAMP_TO_EDGE)=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,f,w,h,0,fm,ty,null);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,flt);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,flt);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,wrap);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,wrap);return t};
const fbo=t=>{const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);return f};
const rt=(w,h)=>{const t=tex(w,h,F,gl.RGBA,FT);return{t,f:fbo(t),w,h}};
const SHN=Math.min(innerWidth>900?4096:2048,gl.getParameter(gl.MAX_TEXTURE_SIZE)),shT=tex(SHN,SHN,gl.DEPTH_COMPONENT24,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);
const shF=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,shF);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,shT,0);gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);
const AON=512,ao=[0,1].map(()=>{const t=tex(AON,AON,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE);return{t,f:fbo(t),w:AON,h:AON}}),lm=rt(768,768);
let S=null;const samples=Math.min(4,gl.getParameter(gl.MAX_SAMPLES));
function size(w,h){
  if(S&&S.w===w&&S.h===h)return;if(S){gl.deleteFramebuffer(S.ms);gl.deleteRenderbuffer(S.c);gl.deleteRenderbuffer(S.d);for(const r of[S.r,...S.b]){gl.deleteTexture(r.t);gl.deleteFramebuffer(r.f)}}
  cv.width=w;cv.height=h;const rb=(f)=>{const r=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,r);gl.renderbufferStorageMultisample(gl.RENDERBUFFER,samples,f,w,h);return r};
  const c=rb(F),d=rb(gl.DEPTH_COMPONENT24),ms=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,ms);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.RENDERBUFFER,c);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,d);
  const q=(n)=>rt(Math.max(4,w/n|0),Math.max(4,h/n|0));S={w,h,ms,c,d,r:rt(w,h),b:[q(4),q(4),q(16),q(16)]};
}
let arr=null,mapT=null;
// the overview map, shown wherever a detailed tile has not arrived yet
function backdrop(img){const c=document.createElement('canvas');c.width=2048;c.height=1724;c.getContext('2d').drawImage(img,0,0,2048,1724);mapT=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,mapT);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,c);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)}
function textures(img){
  arr=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D_ARRAY,arr);const n=img.height/512;
  const c=document.createElement('canvas');c.width=512;c.height=img.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(img,0,0);
  gl.texImage3D(gl.TEXTURE_2D_ARRAY,0,gl.RGBA8,512,512,n,0,gl.RGBA,gl.UNSIGNED_BYTE,new Uint8Array(x.getImageData(0,0,512,img.height).data.buffer));
  gl.generateMipmap(gl.TEXTURE_2D_ARRAY);gl.texParameteri(gl.TEXTURE_2D_ARRAY,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);if(maxAn)gl.texParameterf(gl.TEXTURE_2D_ARRAY,maxAn.TEXTURE_MAX_ANISOTROPY_EXT,4);
}
// ---------- meshes
const buf=(d,t=gl.ARRAY_BUFFER,u=gl.STATIC_DRAW)=>{const b=gl.createBuffer();gl.bindBuffer(t,b);gl.bufferData(t,d,u);return b};
function vao(v,i){const a=gl.createVertexArray();gl.bindVertexArray(a);const vb=buf(v),ib=buf(i,gl.ELEMENT_ARRAY_BUFFER);[[0,3,gl.FLOAT,false,0],[1,4,gl.FLOAT,false,12],[2,4,gl.BYTE,true,28],[3,4,gl.UNSIGNED_BYTE,true,32]].forEach(([l,n,t,z,o])=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,t,z,36,o)});gl.bindVertexArray(null);return{a,vb,ib,n:i.length}}
// big buffers are filled a little at a time, so that a new part of the city does not hold up the picture
const jobs=[];
function slow(T,d,target=gl.ARRAY_BUFFER){const b=gl.createBuffer();gl.bindVertexArray(null);gl.bindBuffer(target,b);gl.bufferData(target,d.byteLength,gl.STATIC_DRAW);if(d.byteLength){T.wait++;jobs.push({T,b,target,d:new Uint8Array(d.buffer,d.byteOffset,d.byteLength),o:0})}return b}
function pump(bytes){gl.bindVertexArray(null);while(jobs.length&&bytes>0){const j=jobs[0],n=Math.min(bytes,524288,j.d.length-j.o);if(!j.T.dead){gl.bindBuffer(j.target,j.b);gl.bufferSubData(j.target,j.o,j.d,j.o,n)}j.o+=n;bytes-=n;if(j.o>=j.d.length||j.T.dead){jobs.shift();j.T.wait--}}return jobs.length}
function vaoL(T,v,i){const a=gl.createVertexArray(),vb=slow(T,v),ib=slow(T,i,gl.ELEMENT_ARRAY_BUFFER);gl.bindVertexArray(a);gl.bindBuffer(gl.ARRAY_BUFFER,vb);gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);[[0,3,gl.FLOAT,false,0],[1,4,gl.FLOAT,false,12],[2,4,gl.BYTE,true,28],[3,4,gl.UNSIGNED_BYTE,true,32]].forEach(([l,n,t,z,o])=>{gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,t,z,36,o)});gl.bindVertexArray(null);return{a,vb,ib,n:i.length}}
function model(pos,nor,mat,idx){const a=gl.createVertexArray();gl.bindVertexArray(a);buf(new Float32Array(pos));gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);buf(new Float32Array(nor));gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,3,gl.FLOAT,false,0,0);if(mat){buf(new Float32Array(mat));gl.enableVertexAttribArray(3);gl.vertexAttribPointer(3,1,gl.FLOAT,false,0,0)}buf(new Uint16Array(idx),gl.ELEMENT_ARRAY_BUFFER);gl.bindVertexArray(null);return{a,n:idx.length}}
function smooth(p,ix){const n=new Float32Array(p.length);for(let i=0;i<ix.length;i+=3){const[a,b,c]=[ix[i]*3,ix[i+1]*3,ix[i+2]*3],u=[p[b]-p[a],p[b+1]-p[a+1],p[b+2]-p[a+2]],v=[p[c]-p[a],p[c+1]-p[a+1],p[c+2]-p[a+2]],q=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];for(const k of[a,b,c]){n[k]+=q[0];n[k+1]+=q[1];n[k+2]+=q[2]}}for(let i=0;i<n.length;i+=3){const l=Math.hypot(n[i],n[i+1],n[i+2])||1;n[i]/=l;n[i+1]/=l;n[i+2]/=l}return n}
// foliage: leaf cards on lumpy shells around a dark core, with a trunk
function foliage(P,N,U,I){const a=gl.createVertexArray();gl.bindVertexArray(a);for(const[d,l,n]of[[P,0,3],[U,1,3],[N,2,3]]){buf(new Float32Array(d));gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,gl.FLOAT,false,0,0)}buf(new Uint16Array(I),gl.ELEMENT_ARRAY_BUFFER);gl.bindVertexArray(null);return{a,n:I.length}}
const norm=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l)},crs=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function card(P,N,U,I,c,m,hs,rot,ln,sh,cell){const x0=norm(crs(Math.abs(m[2])>.9?[1,0,0]:[0,0,1],m)),y0=crs(m,x0),C=Math.cos(rot),S=Math.sin(rot),b=P.length/3;
  for(const[p,q]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const e=(p*C-q*S)*hs,f=(p*S+q*C)*hs,v=[0,1,2].map(k=>c[k]+x0[k]*e+y0[k]*f);P.push(...v);N.push(...norm([0,1,2].map(k=>ln[k]+(v[k]-c[k])*.30)));U.push((cell%2+(p+1)/2)/2,((cell>>1)+(q+1)/2)/2,sh)}I.push(b,b+1,b+2,b,b+2,b+3)}
function trunk(P,N,U,I,h,r){const b=P.length/3;for(let i=0;i<5;i++){const a=i*TAU_/5;for(const[z,q]of[[0,r],[h,r*.6]]){P.push(Math.cos(a)*q,Math.sin(a)*q,z);N.push(Math.cos(a),Math.sin(a),0);U.push(-2,0,z?.7:1)}}for(let i=0;i<5;i++){const j=(i+1)%5;I.push(b+i*2,b+j*2,b+j*2+1,b+i*2,b+j*2+1,b+i*2+1)}}
function core(P,N,U,I,rx,rz,cz,seg,rg){const b=P.length/3;for(let j=0;j<=rg;j++)for(let i=0;i<=seg;i++){const t=j/rg*Math.PI,a=i/seg*TAU_,d=[Math.sin(t)*Math.cos(a),Math.sin(t)*Math.sin(a),Math.cos(t)],w=1+.12*Math.sin(a*3+j*2);P.push(d[0]*rx*w,d[1]*rx*w,cz+d[2]*rz);N.push(...d);U.push(-1,0,.30+.18*d[2])}for(let j=0;j<rg;j++)for(let i=0;i<seg;i++){const k=b+j*(seg+1)+i;I.push(k,k+seg+1,k+1,k+1,k+seg+1,k+seg+2)}}
function broad(n,hs,sd){const P=[],N=[],U=[],I=[];let q=sd;const R=()=>rnd(q++);core(P,N,U,I,.66,.56,1.5,n>40?9:6,n>40?6:4);trunk(P,N,U,I,1.2,.075);
  const L=Array.from({length:11},(_,i)=>{const z=.95-1.35*(i+.5)/11,a=i*2.4+R(),r=Math.sqrt(Math.max(0,1-z*z));return[r*Math.cos(a),r*Math.sin(a),z]});
  for(let i=0;i<n;i++){const z=.98-1.45*(i+.5)/n,a=i*2.39996+R()*.5,r=Math.sqrt(Math.max(0,1-z*z)),d=[r*Math.cos(a),r*Math.sin(a),z];let g=0,near=L[0];for(const l of L){const e=1-Math.hypot(d[0]-l[0],d[1]-l[1],d[2]-l[2])/.8;if(e>g){g=e;near=l}}
    const rr=.70+.30*Math.sqrt(g)+(R()-.5)*.10,c=[d[0]*rr,d[1]*rr,1.5+d[2]*rr*.86],m=norm([d[0]*.7+(R()-.5)*.8,d[1]*.7+(R()-.5)*.8,d[2]*.5+.75]),ln=norm([d[0]*.8+(d[0]-near[0])*.9,d[1]*.8+(d[1]-near[1])*.9,d[2]*.8+.25]);
    card(P,N,U,I,c,m,hs*(.8+.45*R()),R()*TAU_,ln,Math.min(1.12,.42+.5*g+.30*(d[2]*.5+.5)+.12*R()),R()*4|0)}
  return foliage(P,N,U,I)}
// from high up a tree is only a few leaf cards
function far(up){const P=[],N=[],U=[],I=[],f=[[0,0,.95,0,0,1,.80],[.30,.12,.66,.6,.2,.8,.62],[-.24,.20,.60,-.5,.5,.8,.62]];for(const[x,y,z,a,b,c,h]of f)card(P,N,U,I,[x*(up?.6:1),y*(up?.6:1),up?z*2.2:.8+z*.9],norm([a,b,c]),h*(up?.98:1.3),x*9,norm([a*.8,b*.8,1]),up?.8:.95,(x*10|0)&3);return foliage(P,N,U,I)}
function fir(t,k,sd){const P=[],N=[],U=[],I=[];let q=sd;const R=()=>rnd(q++);core(P,N,U,I,.30,1.25,1.7,6,4);trunk(P,N,U,I,.8,.06);
  for(let i=0;i<t;i++){const f=i/t,z=.45+f*2.6,r=.92*(1-f*.86),m=Math.max(3,Math.round(k*(1-f*.6)));for(let j=0;j<m;j++){const a=j/m*TAU_+i*1.3+R()*.3,d=[Math.cos(a),Math.sin(a)];card(P,N,U,I,[d[0]*r*.56,d[1]*r*.56,z+(R()-.5)*.12],norm([d[0]*.62,d[1]*.62,.8]),r*.52+.06,a+.785,norm([d[0],d[1],.65]),.55+.45*f+.2*R(),R()*4|0)}}
  return foliage(P,N,U,I)}
const TAU_=Math.PI*2,trees={d0:broad(210,.215,11),d1:broad(90,.31,12),d2:broad(30,.50,13),d3:broad(9,.72,14),c0:fir(9,8,21),c1:fir(6,6,22),c2:fir(4,4,23),c3:fir(2,4,24),d4:far(0),c4:far(1)};
// one drawing of foliage and bare twigs, in four variations: red = brightness, green = twigs, alpha = leaves
const leafT=(()=>{const n=512,c=document.createElement('canvas');c.width=c.height=n;const x=c.getContext('2d',{willReadFrequently:true}),o=new Uint8Array(n*n*4);let q=77;const R=()=>rnd(q++),g=n/2;
  for(let k=0;k<4;k++){x.save();x.beginPath();x.rect(k%2*g,(k>>1)*g,g,g);x.clip();x.translate(k%2*g+g/2,(k>>1)*g+g/2);for(let i=0;i<330;i++){const a=R()*TAU_,d=Math.pow(R(),.62)*g*.45*(.70+.16*Math.sin(a*3+k*2)+.14*Math.sin(a*7+k*5)),b=95+160*(.35+.65*R())*(.55+.45*i/330)|0;x.fillStyle=`rgb(${b},0,0)`;x.save();x.translate(Math.cos(a)*d,Math.sin(a)*d);x.rotate(a+R()*2-1);x.beginPath();x.ellipse(0,0,g*(.030+.022*R()),g*(.017+.012*R()),0,0,TAU_);x.fill();x.restore()}x.restore()}
  let d=x.getImageData(0,0,n,n).data;for(let i=0;i<n*n;i++){o[i*4]=d[i*4+3]?d[i*4]:120;o[i*4+3]=d[i*4+3]}
  x.clearRect(0,0,n,n);x.strokeStyle='#fff';x.lineCap='round';for(let k=0;k<4;k++){x.save();x.translate(k%2*g+g/2,(k>>1)*g+g/2);const tw=(X,Y,a,l,w)=>{if(l<5)return;const u=X+Math.cos(a)*l,v=Y+Math.sin(a)*l;x.lineWidth=w;x.beginPath();x.moveTo(X,Y);x.lineTo(u,v);x.stroke();for(let i=0;i<3;i++)if(Math.hypot(u,v)<g*.38)tw(u,v,a+(R()-.5)*1.7,l*(.55+.25*R()),w*.7)};for(let i=0;i<9;i++)tw(0,0,i*.7+R()*.5,g*.17,6);x.restore()}
  d=x.getImageData(0,0,n,n).data;for(let i=0;i<n*n;i++)o[i*4+1]=d[i*4+3];
  const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,n,n,0,gl.RGBA,gl.UNSIGNED_BYTE,o);gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAX_LOD,5);return t})();
// lofted bodies: rings of [z, x0, x1, halfWidth, cornerRadius, material]
function loft(parts,extra){
  const P=[],N=[],M=[],I=[];
  const ring=(x0,x1,hw,r)=>{const o=[];r=Math.min(r,hw*.95,(x1-x0)*.45);for(const[cx,cy,a0]of[[x1-r,hw-r,0],[x0+r,hw-r,90],[x0+r,-hw+r,180],[x1-r,-hw+r,270]])for(let i=0;i<4;i++){const a=(a0+i*30)*Math.PI/180;o.push([cx+Math.cos(a)*r,cy+Math.sin(a)*r,Math.cos(a),Math.sin(a)])}return o};
  for(const rs of parts){let pv=null;rs.forEach((q,k)=>{const[z,x0,x1,hw,r,m]=q,R=ring(x0,x1,hw,r);
    if(pv){const nz=(pv.hw-hw+ (Math.abs(pv.x1-x1)+Math.abs(pv.x0-x0))*.25)/(Math.abs(z-pv.z)+.05),l=Math.hypot(1,nz),b=P.length/3;for(const[RR,Z]of[[pv.R,pv.z],[R,z]])for(const v of RR){P.push(v[0],v[1],Z);N.push(v[2]/l,v[3]/l,nz/l);M.push(m)}for(let i=0;i<16;i++){const j=(i+1)%16;I.push(b+i,b+j,b+16+j,b+i,b+16+j,b+16+i)}}
    if(k===rs.length-1){const b=P.length/3;P.push((x0+x1)/2,0,z);N.push(0,0,1);M.push(rs.top??m);for(const v of R){P.push(v[0],v[1],z);N.push(v[2]*.25,v[3]*.25,.95);M.push(rs.top??m)}for(let i=0;i<16;i++)I.push(b,b+1+i,b+1+(i+1)%16)}
    pv={R,z,hw,x0,x1}})}
  for(const[x,y,z,l,w,h,m]of extra){const b=P.length/3;let k=0;for(const[nx,ny,nz,q]of[[1,0,0,[[1,-1,-1],[1,1,-1],[1,1,1],[1,-1,1]]],[-1,0,0,[[-1,1,-1],[-1,-1,-1],[-1,-1,1],[-1,1,1]]],[0,1,0,[[1,1,-1],[-1,1,-1],[-1,1,1],[1,1,1]]],[0,-1,0,[[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1]]],[0,0,1,[[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]]]]){for(const v of q){P.push(x+v[0]*l/2,y+v[1]*w/2,z+v[2]*h/2);N.push(nx,ny,nz);M.push(m)}I.push(b+k,b+k+1,b+k+2,b+k,b+k+2,b+k+3);k+=4}}
  return model(P,N,M,I)}
const T=(a,top)=>{a.top=top;return a};
const lights=(f,b,y,z)=>[[f-.10,y,z,.22,.40,.13,3],[f-.10,-y,z,.22,.40,.13,3],[b+.07,y,z+.06,.16,.40,.14,4],[b+.07,-y,z+.06,.16,.40,.14,4]];
const wheels=(f,b,w)=>[f,b].flatMap(x=>[[x,w,.32,.64,.22,.62,2],[x,-w,.32,.64,.22,.62,2]]);
const sedan=[T([[.24,-2.2,2.2,.86,.45,6],[.45,-2.25,2.25,.92,.5,0],[.72,-2.22,2.22,.92,.5,0],[.90,-2.12,2.08,.86,.42,0]],0),T([[.88,-1.75,1.05,.80,.3,1],[1.40,-1.30,.38,.70,.28,1]],0)];
const cars=[
  loft(sedan,[...lights(2.22,-2.24,.62,.66),...wheels(1.36,-1.36,.84),[-.05,.93,.98,.2,.16,.1,0],[-.05+.75,.96,.96,.16,.2,.12,0],[.7,-.96,.96,.16,.2,.12,0]]),
  loft([T([[.28,-2.25,2.25,.88,.4,6],[.5,-2.32,2.3,.96,.5,0],[.88,-2.3,2.28,.96,.5,0],[1.04,-2.2,2.12,.9,.42,0]],0),T([[1.02,-2.1,1.0,.85,.28,1],[1.64,-1.85,.35,.72,.26,1]],0)],[...lights(2.27,-2.3,.66,.78),...wheels(1.42,-1.42,.87),[.72,1.0,1.1,.16,.2,.13,0],[.72,-1.0,1.1,.16,.2,.13,0],[-.7,.6,1.67,1.9,.05,.05,6],[-.7,-.6,1.67,1.9,.05,.05,6]]),
  loft([T([[.3,-2.6,2.6,.94,.35,6],[.5,-2.65,2.62,1.0,.4,0],[1.1,-2.65,2.55,1.0,.35,0],[1.2,-2.65,2.1,.98,.3,0]],0),T([[1.18,-2.62,2.0,.96,.25,1],[1.22,-2.62,1.95,.95,.25,1],[1.95,-2.6,1.35,.90,.22,0]],0)],[...lights(2.6,-2.64,.72,.85),...wheels(1.7,-1.6,.92),[1.5,1.08,1.25,.14,.22,.2,0],[1.5,-1.08,1.25,.14,.22,.2,0],[-1.6,0,1.98,.9,.9,.08,5]]),
  loft(sedan,[...lights(2.22,-2.24,.62,.66),...wheels(1.36,-1.36,.84),[-.4,0,1.5,.22,.62,.2,7],[.7,.96,.96,.16,.2,.12,0],[.7,-.96,.96,.16,.2,.12,0]]),
  // 4 city bus, 5 articulated-tram module, 6 metro / train car, 7 lorry
  loft([T([[.3,-6,6,1.2,.35,6],[.5,-6.05,6.05,1.27,.4,0],[1.25,-6.05,6.05,1.27,.4,0],[1.3,-6.02,6.02,1.25,.4,1],[2.45,-6.0,5.95,1.23,.4,1],[2.5,-6.0,5.95,1.24,.4,0],[3.0,-5.9,5.85,1.12,.4,0]],0)],[...lights(6.05,-6.06,.9,.75),...wheels(3.7,-3.2,1.14),[2.6,0,3.14,3.2,1.7,.28,5],[-1.2,0,3.12,1.0,1.0,.16,6],[-3.9,0,3.14,2.4,1.7,.28,5]]),
  loft([T([[.25,-3.75,3.75,1.2,.12,6],[.5,-3.8,3.8,1.25,.12,0],[1.2,-3.8,3.8,1.25,.12,0],[1.24,-3.8,3.8,1.24,.12,1],[2.5,-3.8,3.8,1.24,.12,1],[2.55,-3.8,3.8,1.25,.12,0],[3.2,-3.8,3.8,1.12,.12,0]],8)],[[0,0,3.32,4.6,1.6,.3,5],[2.9,0,3.27,.5,1.2,.16,6],[-2.9,0,3.27,.5,1.2,.16,6]]),
  loft([T([[.3,-8.7,8.7,1.4,.15,6],[.9,-8.8,8.8,1.5,.2,0],[1.6,-8.8,8.8,1.5,.2,0],[1.65,-8.8,8.8,1.49,.2,1],[2.6,-8.8,8.8,1.47,.2,1],[2.65,-8.8,8.8,1.48,.2,0],[3.4,-8.7,8.7,1.25,.2,0]],5)],[[4,0,3.5,3,1.5,.25,8],[-4,0,3.5,3,1.5,.25,8],[0,0,3.45,1.4,1.2,.14,8]]),
  loft([T([[.4,2.3,4.6,1.1,.3,6],[.7,2.3,4.7,1.2,.35,0],[1.7,2.3,4.7,1.2,.3,0],[1.72,2.35,4.65,1.18,.3,1],[2.45,2.4,4.4,1.12,.3,1]],0),T([[.95,-4.6,2.1,1.25,.06,5],[3.3,-4.6,2.1,1.25,.06,5]],5)],[...lights(4.7,-4.62,.85,.8),...wheels(3.6,-2.9,1.1),[-1.7,1.1,.32,.64,.22,.62,2],[-1.7,-1.1,.32,.64,.22,.62,2]])];
// 8 bicycle, 9 e-scooter, 10 finish arch, 11 finish ring
cars.push(
  loft([],[[.54,0,.34,.68,.055,.68,2],[-.54,0,.34,.68,.055,.68,2],[0,0,.62,.95,.075,.075,0],[-.12,0,.42,.62,.06,.075,0],[-.22,0,.84,.27,.16,.07,2],[.46,0,.86,.07,.07,.36,0],[.44,0,1.04,.07,.6,.05,2],[.74,0,.84,.36,.38,.24,6],[-.66,0,.70,.42,.14,.04,6],[.98,0,.72,.05,.09,.08,3],[-.92,0,.66,.04,.08,.07,4]]),
  loft([T([[.12,-.42,.34,.085,.07,0],[.185,-.42,.34,.09,.07,0]],8)],[[.52,0,.13,.25,.055,.25,2],[-.5,0,.13,.25,.055,.25,2],[.47,0,.62,.075,.07,.95,0],[.45,0,1.1,.06,.50,.05,2],[.40,0,.26,.18,.07,.08,0],[-.5,0,.28,.24,.09,.03,0],[.52,0,1.02,.05,.08,.08,3],[-.62,0,.27,.03,.07,.05,4],[.45,0,1.14,.09,.12,.03,1]]),
  loft([],[[0,4.6,2.1,.8,.8,4.2,0],[0,-4.6,2.1,.8,.8,4.2,0],...Array.from({length:22},(_,i)=>[(i%2?.25:-.25),-4.6+(i>>1)*.92,4.55,.5,.92,.7,(i%2)^((i>>1)%2)?5:2])]),
  (()=>{const P=[],N=[],M=[],I=[];for(let i=0;i<=72;i++){const a=i*TAU_/72;for(const r of[13.2,14]){P.push(Math.cos(a)*r,Math.sin(a)*r,.09);N.push(0,0,1);M.push(7)}if(i&&i%3)I.push(i*2-2,i*2-1,i*2+1,i*2-2,i*2+1,i*2)}return model(P,N,M,I)})(),
  // 12 waypoint pin
  loft([[[2.5,-.02,.02,.02,.02,0],[3.3,-.5,.5,.5,.5,0],[3.9,-.55,.55,.55,.55,0],[4.4,-.3,.3,.3,.3,0]]],[[0,0,1.3,.1,.1,2.6,5]]),
  // 13 traffic light, coloured by its lamp
  loft([T([[0,-.07,.07,.07,.06,6],[3,-.05,.05,.05,.04,6]],6)],[[0,0,3.05,.42,.42,.75,1],[0,0,3.5,.34,.34,.24,0]]));
// 14 paraglider: an arched wing, thin lines and a pilot in a harness. 15 bird. 16 landing mark
cars.push(
  (()=>{const P=[],N=[],M=[],I=[],n=24,R=6.4,tri=(a,b,c,m)=>{const u=[0,1,2].map(k=>b[k]-a[k]),v=[0,1,2].map(k=>c[k]-a[k]),q=norm(crs(u,v)),s=P.length/3;for(const p of[a,b,c]){P.push(...p);N.push(...q);M.push(m)}I.push(s,s+1,s+2)},quad=(a,b,c,d,m)=>{tri(a,b,c,m);tri(a,c,d,m)};
    const sec=i=>{const t=i/n*2-1,g=t*1.02,ch=2.9*Math.sqrt(1-.72*t*t),y=Math.sin(g)*R,z=7.4-R*(1-Math.cos(g)),x=.55-.35*t*t,ny=Math.sin(g),nz=Math.cos(g),pt=(u,h)=>[x+ch*(.42-u),y+ny*h,z+nz*h];return{f:pt(0,0),a:pt(.18,.34),b:pt(.55,.27),e:pt(1,0),lo:pt(.3,-.08),y,x}};
    for(let i=0;i<n;i++){const A=sec(i),B=sec(i+1),m=i<3||i>n-4?5:(i===8||i===15)?5:0;quad(A.f,B.f,B.a,A.a,m===0?0:5);quad(A.a,B.a,B.b,A.b,m);quad(A.b,B.b,B.e,A.e,m);quad(A.f,A.lo,B.lo,B.f,6);quad(A.lo,A.e,B.e,B.lo,m)}
    for(const i of[1,5,9,15,19,23])for(const u of[.05,.62]){const S_=sec(i),q=[S_.f[0]*(1-u)+S_.e[0]*u,S_.f[1],S_.f[2]-.05],p=[.05,i<12?-.24:.24,1.35];const w=.022;quad([p[0]-w,p[1],p[2]],[p[0]+w,p[1],p[2]],[q[0]+w,q[1],q[2]],[q[0]-w,q[1],q[2]],2);quad([p[0]+w,p[1],p[2]],[p[0]-w,p[1],p[2]],[q[0]-w,q[1],q[2]],[q[0]+w,q[1],q[2]],2)}
    for(const[x,y,z,l,w,h,m]of[[-.12,0,.62,.62,.5,.62,2],[.02,0,1.1,.34,.44,.55,0],[.02,0,1.52,.26,.24,.28,5],[.62,.11,.52,.95,.16,.17,20],[.62,-.11,.52,.95,.16,.17,20],[1.12,.11,.44,.24,.14,.24,2],[1.12,-.11,.44,.24,.14,.24,2],[.06,.32,1.42,.12,.11,.5,0],[.06,-.32,1.42,.12,.11,.5,0]]){const c=(a,b,d)=>[x+a*l/2,y+b*w/2,z+d*h/2];quad(c(1,-1,-1),c(1,1,-1),c(1,1,1),c(1,-1,1),m);quad(c(-1,1,-1),c(-1,-1,-1),c(-1,-1,1),c(-1,1,1),m);quad(c(1,1,-1),c(-1,1,-1),c(-1,1,1),c(1,1,1),m);quad(c(-1,-1,-1),c(1,-1,-1),c(1,-1,1),c(-1,-1,1),m);quad(c(-1,-1,1),c(1,-1,1),c(1,1,1),c(-1,1,1),m)}
    return model(P,N,M,I)})(),
  (()=>{const s=2.1,V=[[.5,0,0],[-.45,0,.03],[.12,.75,.22],[-.2,.7,.2],[-.12,1.7,.06],[.12,-.75,.22],[-.2,-.7,.2],[-.12,-1.7,.06],[-.75,.16,.02],[-.75,-.16,.02]].map(v=>v.map(q=>q*s)),I=[0,2,3,0,3,1,2,4,3,0,6,5,0,1,6,5,6,7,1,8,9];return model(V.flat(),V.flatMap(()=>[0,0,1]),V.map((_,i)=>i===4||i===7?2:5),I)})(),
  (()=>{const P=[],N=[],M=[],I=[];for(const[a,b,m]of[[0,5,7],[13.8,16,7],[28,30.5,7]]){const s=P.length/3;for(let i=0;i<=72;i++){const g=i*TAU_/72;for(const r of[a,b]){P.push(Math.cos(g)*r,Math.sin(g)*r,0);N.push(0,0,1);M.push(m)}if(i)I.push(s+i*2-2,s+i*2-1,s+i*2+1,s+i*2-2,s+i*2+1,s+i*2)}}return model(P,N,M,I)})());
const ped=loft([T([[.80,-.13,.13,.21,.12,26],[1.10,-.15,.15,.24,.14,26],[1.36,-.15,.15,.25,.14,26],[1.46,-.10,.10,.16,.09,26]],26),T([[1.46,-.10,.11,.095,.09,24],[1.60,-.12,.12,.11,.1,25],[1.74,-.09,.09,.08,.08,25]],25)],[[.02,.10,.42,.15,.13,.84,20],[.02,-.10,.42,.15,.13,.84,21],[0,.29,1.12,.12,.10,.55,22],[0,-.29,1.12,.12,.10,.55,23]]);
const pole=loft([T([[0,-.09,.09,.09,.08,6],[6.6,-.06,.06,.06,.05,6]],6)],[[.8,0,6.6,1.7,.08,.08,6],[1.6,0,6.55,.75,.26,.1,8],[1.6,0,6.49,.6,.2,.03,7]]);
const unit=(()=>{const a=gl.createVertexArray();gl.bindVertexArray(a);buf(new Float32Array([-1,-1,1,-1,-1,1,1,1]));gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);gl.bindVertexArray(null);return a})();
const grid=(()=>{const n=64,P=[],I=[];for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){P.push(i*1000/n,j*1000/n);if(i<n&&j<n){const k=j*(n+1)+i;I.push(k,k+1,k+n+2,k,k+n+2,k+n+1)}}const a=gl.createVertexArray();gl.bindVertexArray(a);buf(new Float32Array(P));gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);buf(new Uint16Array(I),gl.ELEMENT_ARRAY_BUFFER);gl.bindVertexArray(null);return{a,n:I.length}})();
const empty=gl.createVertexArray();
const skidB=gl.createBuffer(),skidA=gl.createVertexArray();gl.bindVertexArray(skidA);gl.bindBuffer(gl.ARRAY_BUFFER,skidB);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);
gl.bindVertexArray(null);const dyn=gl.createBuffer();

// ---------- tiles
function upload(o){
  const W={wait:0},T={W,ti:o.ti,tj:o.tj,x:o.ox,y:o.oy,g:vaoL(W,o.gv,o.gi),go:o.go,bo:o.bo,b:vaoL(W,o.bv,o.bi),t:slow(W,o.tf),to:o.to,co:o.co,l:slow(W,o.lf),lo:o.lo,hz:o.hz+6,bb:o.bb,cars:o.cf,lamps:o.lf,seg:o.seg,sc:o.sc,sl:o.sl,ras:o.ras,rf:o.rf,top:o.top,wp:o.wp,decks:o.decks.map(d=>{const p=d.p;let a=1e9,b=1e9,c=-1e9,e=-1e9;for(let i=0;i<p.length;i+=3){p[i]+=o.ox;p[i+1]+=o.oy;a=Math.min(a,p[i]);b=Math.min(b,p[i+1]);c=Math.max(c,p[i]);e=Math.max(e,p[i+1])}return{w:d.w,p,bb:[a-3,b-3,c+3,e+3]}})};return T}
function drop(T){T.W.dead=true;for(const m of[T.g,T.b]){gl.deleteVertexArray(m.a);gl.deleteBuffer(m.vb);gl.deleteBuffer(m.ib)}for(const b of[T.t,T.l])gl.deleteBuffer(b)}
// ---------- terrain heights (metres) and how much sky each place sees
// one square of 4 x 4 km that wraps round and follows the camera; each slot holds one tile
let HG0=[0,0];const SPN=512/1000,slot=new Array(16).fill(''),land2=(fmt,int,type,f)=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,int,2048,2048);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,f],[gl.TEXTURE_MAG_FILTER,f],[gl.TEXTURE_WRAP_S,gl.REPEAT],[gl.TEXTURE_WRAP_T,gl.REPEAT]])gl.texParameteri(gl.TEXTURE_2D,k,v);return t},htT=land2(gl.RED,gl.R32F,gl.FLOAT,gl.NEAREST),svT=land2(gl.RED,gl.R8,gl.UNSIGNED_BYTE,gl.LINEAR),hbuf=new Float32Array(512*512);
function origin(x,y){HG0=[x,y]}
let LJ=null;
function land(i,j,t,all){const k=(j&3)*4+(i&3),n=i+','+j;if(slot[k]===n)return false;if(!LJ||LJ.n!==n)LJ={n,y:0};
  if(!all){const y0=LJ.y,m=128;for(let y=0;y<m;y++)for(let x=0,p=(y0+y)*513,q=y*512;x<512;x++)hbuf[q+x]=t.h[p+x]/25-20;gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,htT);gl.texSubImage2D(gl.TEXTURE_2D,0,(i&3)*512,(j&3)*512+y0,512,m,gl.RED,gl.FLOAT,hbuf);LJ.y+=m;gl.activeTexture(gl.TEXTURE0);if(LJ.y<512)return true}
  else for(let y=0;y<512;y++)for(let x=0;x<512;x++)hbuf[y*512+x]=t.h[y*513+x]/25-20;
  slot[k]=n;LJ=null;
  if(all){gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,htT);gl.texSubImage2D(gl.TEXTURE_2D,0,(i&3)*512,(j&3)*512,512,512,gl.RED,gl.FLOAT,hbuf)}
  gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,svT);gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.pixelStorei(gl.UNPACK_ROW_LENGTH,513);gl.texSubImage2D(gl.TEXTURE_2D,0,(i&3)*512,(j&3)*512,512,512,gl.RED,gl.UNSIGNED_BYTE,t.s);gl.pixelStorei(gl.UNPACK_ROW_LENGTH,0);gl.pixelStorei(gl.UNPACK_ALIGNMENT,4);gl.activeTexture(gl.TEXTURE0);return true}
// ---------- matrices (column major)
let last=null;
// world position to CSS pixels, for name tags and signs
const project=(x,y,z=0)=>{if(!last)return null;const m=last.VP,a=x-last.cx,b=y-last.cy,w=m[3]*a+m[7]*b+m[11]*z+m[15];if(w<=0)return null;return[((m[0]*a+m[4]*b+m[8]*z+m[12])/w*.5+.5)*innerWidth,(.5-(m[1]*a+m[5]*b+m[9]*z+m[13])/w*.5)*innerHeight]};
const mul=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++){let s=0;for(let k=0;k<4;k++)s+=a[k*4+r]*b[c*4+k];o[c*4+r]=s}return o};
const persp=(f,a,n,z)=>{const t=1/Math.tan(f/2);return new Float32Array([t/a,0,0,0,0,t,0,0,0,0,(z+n)/(n-z),-1,0,0,2*z*n/(n-z),0])};
const look=(e,c,u)=>{let z=[e[0]-c[0],e[1]-c[1],e[2]-c[2]],l=Math.hypot(...z);z=z.map(v=>v/l);let x=[u[1]*z[2]-u[2]*z[1],u[2]*z[0]-u[0]*z[2],u[0]*z[1]-u[1]*z[0]];l=Math.hypot(...x);x=x.map(v=>v/l);const y=[z[1]*x[2]-z[2]*x[1],z[2]*x[0]-z[0]*x[2],z[0]*x[1]-z[1]*x[0]],d=v=>-(v[0]*e[0]+v[1]*e[1]+v[2]*e[2]);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,d(x),d(y),d(z),1])};
const use=(p,o)=>{gl.useProgram(p.p);for(const k in o){const l=p.u[k];if(!l)continue;const v=o[k];if(typeof v==='number')gl.uniform1f(l,v);else if(v.length===2)gl.uniform2fv(l,v);else if(v.length===3)gl.uniform3fv(l,v);else if(v.length===4)gl.uniform4fv(l,v);else gl.uniformMatrix4fv(l,false,v)}};
const samp=p=>{gl.useProgram(p.p);for(const[n,i]of[['uSh',0],['uAO',1],['uLM',2],['uT',3],['uA',0],['uB',1],['uB2',2],['uHt',4],['uSv',5],['uLf',6]])if(p.u[n])gl.uniform1i(p.u[n],i)};
[gridP,ground,bld,tree,obj,blur,post,tun,base,skid,dTree,dObj].forEach(samp);
const inst=(b,l,n,stride,off)=>{gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,n,gl.FLOAT,false,stride,off);gl.vertexAttribDivisor(l,1)};
const stats={tri:0,draw:0};
let tunnelMesh=null;
function render(V){
  // V: target {cx,cy}, height h, tilt, tiles, light, dyn lists
  const{cx,cy,h,tilt,L}=V,w=S.w,H=S.h,asp=w/H,fov=V.fov;stats.tri=stats.draw=0;
  const zc=V.zc||0,down=new Float32Array([1,0,0,0,0,1,0,0,0,0,1,0,0,0,-zc,1]),yaw=V.yaw??Math.PI/2,fx=V.yaw===undefined?0:Math.cos(yaw),fy=V.yaw===undefined?1:Math.sin(yaw),eye=[-fx*Math.sin(tilt)*h,-fy*Math.sin(tilt)*h,Math.cos(tilt)*h],P=persp(fov,asp,Math.max(1,h*.12),h*3+900),VP=mul(mul(P,look(eye,[0,0,0],[fx*Math.cos(tilt),fy*Math.cos(tilt),Math.sin(tilt)||0])),down);eye[2]+=zc;const wrapN=v=>((v*SPN)%2048+2048)%2048,ho=[wrapN(cx-HG0[0]),wrapN(cy-HG0[1]),SPN,0];
  last={VP,cx,cy};
  const hh=Math.tan(fov/2)*h,far=tilt>.05?1.9:1.06;let hx=hh*asp*(tilt>.05?1.5:1.04),hy=hh*far;let ax0=0,ay=tilt>.05?hh*.55:0;if(V.yaw!==undefined){const a=Math.abs(fx),b=Math.abs(fy),X=b*hx+a*hy,Y=a*hx+b*hy;ax0=fx*ay;ay*=fy;hx=X;hy=Y}
  const half=Math.max(hx,hy)+4,area=[ax0,ay,1/half,half];
  const cm=[((cx%1024)+1024)%1024,((cy%1024)+1024)%1024];
  // visibility
  const vis=(x0,y0,x1,y1,z,m)=>{const k=1+z/Math.max(20,h-z)*.0;return x1>ax0-hx*k-m&&x0<ax0+hx*k+m&&y1>ay-hy*k-m&&y0<ay+hy*k+m};
  const TV=[],SV=[];for(const t of V.tiles){const ox=t.x-cx,oy=t.y-cy,b=t.bb;t.o=[ox,oy];if(vis(ox+b[0],oy+b[1],ox+b[2],oy+b[3],0,2))TV.push(t);const e=Math.min(400,t.hz/Math.max(.2,L.sun[2]));if(vis(ox+b[0]-(L.sun[0]>0?0:-0)-(L.sun[0]>0?e:0)*0-e,oy+b[1]-e,ox+b[2]+e,oy+b[3]+e,0,2))SV.push(t)}
  // chunk ranges of instanced things inside a view margin
  const ranges=(t,off,m)=>{const r=[];for(let j=0;j<4;j++){let a=-1,b=-1;for(let i=0;i<4;i++){const x=t.o[0]+i*250,y=t.o[1]+j*250;if(vis(x,y,x+250,y+250,0,m)){if(a<0)a=j*4+i;b=j*4+i+1}}if(a>=0&&off[b]>off[a])r.push([off[a],off[b]-off[a]])}return r};
  // draw the cells of a list that lie inside the view, joined where they follow each other
  const cellsOf=(t,off,k,m,sa=0,sb=0)=>{const o=k*257,x0=t.o[0]-500,y0=t.o[1]-500,cl=v=>Math.max(0,Math.min(15,Math.floor(v/125))),i0=cl(ax0-hx-m-Math.max(sa,0)-x0),i1=cl(ax0+hx+m-Math.min(sa,0)-x0),j0=cl(ay-hy-m-Math.max(sb,0)-y0),j1=cl(ay+hy+m-Math.min(sb,0)-y0);let a=-1,b=-1;const go=()=>{if(a>=0&&b>a){gl.drawElements(gl.TRIANGLES,b-a,gl.UNSIGNED_INT,a*4);stats.tri+=(b-a)/3;stats.draw++}a=-1};
    for(let j=j0;j<=j1;j++){let c0=i0,c1=i1;if(wedge){const M=m+40,w=wedge(y0+j*125-M-Math.max(sb,0),y0+j*125+125+M-Math.min(sb,0));if(w[1]<w[0])continue;c0=Math.max(i0,cl(w[0]-M-Math.max(sa,0)-x0));c1=Math.min(i1,cl(w[1]+M-Math.min(sa,0)-x0));if(c1<c0)continue}const s=off[o+j*16+c0],e=off[o+j*16+c1+1];if(e===s)continue;if(a>=0&&b===s)b=e;else{go();a=s;b=e}}go()};
  const lod=h>420?3:h>190?2:h>78?1:0,high=V.yaw!==undefined&&h>300;
  // seen from a turning camera the picture covers a wedge of ground: per strip, how far it reaches to each side
  let wedge=null;if(V.yaw!==undefined){const t=Math.tan(fov/2),ez=eye[2]-zc,C=[];for(const[a,b]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const ct=Math.cos(tilt),si=Math.sin(tilt),dz=-ct+b*t*si,dh=si+b*t*ct,k=(ez+(V.low??40+h*.12))/Math.max(.06,-dz),F=dh*k,R=a*t*asp*k;C.push([eye[0]+fx*F+fy*R,eye[1]+fy*F-fx*R])}
    wedge=(y0,y1)=>{let a=1e9,b=-1e9;for(let i=0;i<4;i++){const p=C[i],q=C[(i+1)%4];for(const v of[p,q])if(v[1]>=y0&&v[1]<=y1){a=Math.min(a,v[0]);b=Math.max(b,v[0])}for(const y of[y0,y1])if((p[1]-y)*(q[1]-y)<0){const x=p[0]+(q[0]-p[0])*(y-p[1])/(q[1]-p[1]);a=Math.min(a,x);b=Math.max(b,x)}}return[a,b]}}
  const drawTrees=(p,list,m,low=0)=>{const l=high?4:Math.min(3,lod+low),cl=v=>Math.max(0,Math.min(15,Math.floor(v/62.5)));gl.uniform1f(p.u.uFar,lod===3?1:0);for(const[kind,M]of[[0,trees['d'+l]],[1,trees['c'+l]]]){gl.uniform1f(p.u.uKind,kind);gl.bindVertexArray(M.a);
    for(const t of list){gl.uniform2fv(p.u.uOff,t.o);const x0=t.o[0],y0=t.o[1],i0=cl(ax0-hx-m-x0),i1=cl(ax0+hx+m-x0),j0=cl(ay-hy-m-y0),j1=cl(ay+hy+m-y0);
      for(let k=0;k<(lod===3?1:2);k++){let a=-1,b=-1;const go=()=>{if(b>a&&a>=0){inst(t.t,4,4,16,a*16);gl.drawElementsInstanced(gl.TRIANGLES,M.n,gl.UNSIGNED_SHORT,0,b-a);stats.tri+=M.n/3*(b-a);stats.draw++}a=-1};
        for(let j=j0;j<=j1;j++){let c0=i0,c1=i1;if(wedge){const M=m+34,w=wedge(y0+j*62.5-M,y0+j*62.5+62.5+M);if(w[1]<w[0])continue;c0=Math.max(i0,cl(w[0]-M-x0));c1=Math.min(i1,cl(w[1]+M-x0));if(c1<c0)continue}const s=t.to[k*257+j*16+c0],e=t.to[k*257+j*16+c1+1];if(s===e)continue;if(a>=0&&b===s)b=e;else{go();a=s;b=e}}go()}}}};
  // dynamic objects: one buffer, groups of [mesh, start, count]
  gl.bindBuffer(gl.ARRAY_BUFFER,dyn);gl.bufferData(gl.ARRAY_BUFFER,V.obj,gl.DYNAMIC_DRAW);
  const drawObj=p=>{gl.uniform1f(p.u.uLift,0);gl.uniform2fv(p.u.uOff,[0,0]);for(const[k,s,n]of V.groups){if(!n)continue;const M=k==='ped'?ped:cars[k];gl.bindVertexArray(M.a);inst(dyn,4,4,48,s*48);inst(dyn,5,4,48,s*48+16);inst(dyn,6,4,48,s*48+32);gl.drawElementsInstanced(gl.TRIANGLES,M.n,gl.UNSIGNED_SHORT,0,n);stats.draw++}};
  const drawPoles=(p,list)=>{if(h>330)return;gl.uniform1f(p.u.uLift,1);gl.bindVertexArray(pole.a);gl.disableVertexAttribArray(5);gl.vertexAttrib4f(5,.1,.1,.1,1);gl.disableVertexAttribArray(6);gl.vertexAttrib4f(6,0,0,0,0);for(const t of list){gl.uniform2fv(p.u.uOff,t.o);for(const[s,n]of ranges(t,t.lo,12)){inst(t.l,4,4,16,s*16);gl.drawElementsInstanced(gl.TRIANGLES,pole.n,gl.UNSIGNED_SHORT,0,n)}}};
  const drawB=(p,list,m=14,sa=0,sb=0)=>{for(const t of list){gl.uniform2fv(p.u.uOff,t.o);gl.bindVertexArray(t.b.a);cellsOf(t,t.bo,0,m,sa,sb)}};
  // shadow casters: whatever can throw its shade into the picture
  const sx=L.sun[0]/Math.max(.2,L.sun[2]),sy=L.sun[1]/Math.max(.2,L.sun[2]),casts=T=>{const e=Math.min(150,T.hz)*1.05;return[-sx*e,-sy*e]};
  // 1 shadow map, snapped to texels
  const s=L.sun,up=Math.abs(s[2])>.99?[0,1,0]:[0,0,1],Vl=look([s[0],s[1],s[2]],[0,0,0],up),R=half*1.18+12,tl=2*R/SHN,lx=Vl[0]*cx+Vl[4]*cy,ly=Vl[1]*cx+Vl[5]*cy,cyl=[Vl[0]*ax0+Vl[4]*ay,Vl[1]*ax0+Vl[5]*ay];
  const ax=((lx+cyl[0])%tl),ayy=((ly+cyl[1])%tl),D=half*2+520;
  const O=new Float32Array([1/R,0,0,0,0,1/R,0,0,0,0,-1/D,0,-(cyl[0]-ax)/R,-(cyl[1]-ayy)/R,0,1]),SM=mul(mul(O,Vl),down);
  gl.activeTexture(gl.TEXTURE4);gl.bindTexture(gl.TEXTURE_2D,htT);gl.activeTexture(gl.TEXTURE5);gl.bindTexture(gl.TEXTURE_2D,svT);gl.activeTexture(gl.TEXTURE6);gl.bindTexture(gl.TEXTURE_2D,leafT);gl.activeTexture(gl.TEXTURE0);
  gl.bindFramebuffer(gl.FRAMEBUFFER,shF);gl.viewport(0,0,SHN,SHN);gl.clear(gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.depthMask(true);gl.disable(gl.BLEND);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.6,3);
  if(!V.tunnel){
    use(depth,{uVP:SM,uDrop:0});for(const t of SV)drawB(depth,[t],20,...casts(t));for(const t of SV){gl.uniform2fv(depth.u.uOff,t.o);gl.bindVertexArray(t.g.a);for(let k=6;k<9;k++)cellsOf(t,t.go,k,30)}
    use(dTree,{uVP:SM,uHo:ho,uTime:V.time,uSnowT:V.snow>.5?1:0});drawTrees(dTree,SV,26,1);
    use(dObj,{uVP:SM,uHo:ho});drawObj(dObj);drawPoles(dObj,TV);
  }
  gl.disable(gl.POLYGON_OFFSET_FILL);
  // 2 footprints blurred into ambient occlusion
  gl.disable(gl.DEPTH_TEST);const AM=new Float32Array([1/half,0,0,0,0,1/half,0,0,0,0,-.001,0,-ax0/half,-ay/half,0,1]);
  gl.bindFramebuffer(gl.FRAMEBUFFER,ao[0].f);gl.viewport(0,0,AON,AON);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT);if(!high||h<560){use(maskP,{uVP:AM});drawB(maskP,TV)}
  gl.bindVertexArray(empty);const bl=(src,dst,dx,dy,th=0)=>{gl.bindFramebuffer(gl.FRAMEBUFFER,dst.f);gl.viewport(0,0,dst.w,dst.h);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,src);use(blur,{uD:[dx,dy],uTh:th});gl.drawArrays(gl.TRIANGLES,0,3)};
  const br=Math.max(.35/AON,1.0/(2*half));bl(ao[0].t,ao[1],br,0);bl(ao[1].t,ao[0],0,br);
  // 3 light map
  gl.bindFramebuffer(gl.FRAMEBUFFER,lm.f);gl.viewport(0,0,lm.w,lm.h);gl.clearColor(0,0,0,1);gl.clear(gl.COLOR_BUFFER_BIT);
  if(L.night>.02||V.tunnel){
    gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.bindVertexArray(unit);
    if(!V.tunnel){use(lampSplat,{uArea:area,uInt:L.night*(1.75-.95*V.snow)});for(const t of TV){gl.uniform2fv(lampSplat.u.uOff,t.o);for(const[s,n]of ranges(t,t.lo,18)){inst(t.l,4,4,16,s*16);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,n)}}}
    if(V.lights.length){use(splat,{uArea:area,uOff:[0,0]});gl.bindBuffer(gl.ARRAY_BUFFER,dyn);gl.bufferData(gl.ARRAY_BUFFER,V.lights,gl.DYNAMIC_DRAW);inst(dyn,4,4,32,0);inst(dyn,5,4,32,16);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,V.lights.length/8);gl.bindBuffer(gl.ARRAY_BUFFER,dyn);gl.bufferData(gl.ARRAY_BUFFER,V.obj,gl.DYNAMIC_DRAW)}
    gl.disable(gl.BLEND);
  }
  // 4 the city
  gl.bindFramebuffer(gl.FRAMEBUFFER,S.ms);gl.viewport(0,0,w,H);const bg=V.tunnel?[.012,.012,.014]:L.sky.map((v,i)=>v*[.35,.42,.32][i]);gl.clearColor(...bg,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  [[0,gl.TEXTURE_2D,shT],[1,gl.TEXTURE_2D,ao[0].t],[2,gl.TEXTURE_2D,lm.t],[3,gl.TEXTURE_2D_ARRAY,arr]].forEach(([i,t,x])=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(t,x)});
  const U={uVP:VP,uShM:SM,uSun:L.sun,uSunC:L.sunC,uSky:L.sky,uGnd:L.gnd,uEye:eye,uArea:area,uNight:L.night,uSnow:V.snow,uTime:V.time,uCm:cm,uMe:V.me,uHo:ho};
  gl.enable(gl.DEPTH_TEST);
  if(V.tunnel){
    use(tun,U);if(tunnelMesh){gl.depthFunc(gl.ALWAYS);gl.uniform2fv(tun.u.uOff,[-cx,-cy]);gl.bindVertexArray(tunnelMesh.a);gl.drawElements(gl.TRIANGLES,tunnelMesh.n,gl.UNSIGNED_INT,0);gl.depthFunc(gl.LEQUAL)}
    use(obj,{...U,uSunC:[0,0,0],uSky:[.55,.48,.38],uGnd:[.3,.27,.22]});drawObj(obj);
  }else{
    gl.depthFunc(gl.ALWAYS);if(V.gap&&mapT){gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,mapT);use(base,{uVP:VP,uSky:L.sky,uSunC:L.sunC,uBox:[V.box[0]-cx,V.box[1]-cy,V.box[2]-cx,V.box[3]-cy]});gl.bindVertexArray(unit);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);gl.bindTexture(gl.TEXTURE_2D,shT)}
    // the ground is painted layer by layer; a slightly sunken copy hides only what is behind a hill or a quay
    const floor=d=>{gl.colorMask(false,false,false,false);gl.depthMask(true);if(high){const has=t=>slot[(t.tj&3)*4+(t.ti&3)]===t.ti+','+t.tj,no=TV.filter(t=>!has(t));if(no.length){use(depth,{uVP:VP,uDrop:.35});for(const t of no){gl.uniform2fv(depth.u.uOff,t.o);gl.bindVertexArray(t.g.a);cellsOf(t,t.go,0,2);cellsOf(t,t.go,1,60)}}use(gridP,{uVP:VP,uHo:ho});gl.bindVertexArray(grid.a);for(const t of TV){if(!has(t))continue;gl.uniform2fv(gridP.u.uOff,t.o);gl.drawElements(gl.TRIANGLES,grid.n,gl.UNSIGNED_SHORT,0);stats.tri+=grid.n/3}gl.colorMask(true,true,true,true);return}use(depth,{uVP:VP,uDrop:d});for(const t of TV){gl.uniform2fv(depth.u.uOff,t.o);gl.bindVertexArray(t.g.a);cellsOf(t,t.go,0,2);cellsOf(t,t.go,1,60)}gl.colorMask(true,true,true,true)};
    gl.depthFunc(gl.LEQUAL);gl.clear(gl.DEPTH_BUFFER_BIT);floor(.35);gl.depthMask(false);use(ground,{...U,uElev:0});
    for(let k=0;k<6;k++){if(k===4){gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE)}
      for(const t of TV){gl.uniform2fv(ground.u.uOff,t.o);gl.bindVertexArray(t.g.a);cellsOf(t,t.go,k,k===1||k===5?80:3)}}
    if(V.skids.length){gl.bindBuffer(gl.ARRAY_BUFFER,skidB);gl.bufferData(gl.ARRAY_BUFFER,V.skids,gl.DYNAMIC_DRAW);use(skid,{uVP:VP,uHo:ho,uOff:[V.sx-cx,V.sy-cy],uCol:[.01,.01,.012,1]});gl.bindVertexArray(skidA);gl.drawArrays(gl.TRIANGLES,0,V.skids.length/3)}
    if(V.route&&V.route.length){gl.bindBuffer(gl.ARRAY_BUFFER,skidB);gl.bufferData(gl.ARRAY_BUFFER,V.route,gl.DYNAMIC_DRAW);const g=1.1/L.exp;use(skid,{uVP:VP,uHo:ho,uOff:[V.rx-cx,V.ry-cy],uCol:[1.*g,.62*g,.05*g,1]});gl.bindVertexArray(skidA);gl.drawArrays(gl.TRIANGLES,0,V.route.length/3)}
    // raised streets go on top of the sunken copy, so the ground does not poke through where a ramp meets it
    gl.disable(gl.BLEND);gl.depthFunc(gl.LEQUAL);gl.depthMask(true);
    use(ground,{...U,uElev:1});for(let k=6;k<9;k++){if(k===8){gl.enable(gl.BLEND);gl.depthMask(false)}for(const t of TV){gl.uniform2fv(ground.u.uOff,t.o);gl.bindVertexArray(t.g.a);cellsOf(t,t.go,k,30)}}
    gl.disable(gl.BLEND);gl.depthMask(true);
    if(!high)floor(0);
    use(bld,U);drawB(bld,TV);
    if(V.waves&&V.waves.length){gl.enable(gl.BLEND);gl.blendFuncSeparate(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE);gl.depthMask(false);use(wave,{uVP:VP,uSky:L.sky,uSunC:L.sunC});gl.bindVertexArray(unit);gl.bindBuffer(gl.ARRAY_BUFFER,dyn);gl.bufferData(gl.ARRAY_BUFFER,V.waves,gl.DYNAMIC_DRAW);inst(dyn,4,4,32,0);inst(dyn,5,4,32,16);gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,4,V.waves.length/8);gl.bufferData(gl.ARRAY_BUFFER,V.obj,gl.DYNAMIC_DRAW);gl.disable(gl.BLEND);gl.depthMask(true)}
    use(obj,U);drawObj(obj);drawPoles(obj,TV);
    gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE);use(tree,{...U,uSnowT:V.snow>.5?1:0});drawTrees(tree,TV,10);gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE);
  }
  // 5 resolve, bloom, grade
  gl.disable(gl.DEPTH_TEST);gl.bindFramebuffer(gl.READ_FRAMEBUFFER,S.ms);gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER,S.r.f);gl.blitFramebuffer(0,0,w,H,0,0,w,H,gl.COLOR_BUFFER_BIT,gl.NEAREST);
  gl.bindVertexArray(empty);const[b0,b1,b2,b3]=S.b;bl(S.r.t,b1,1.2/b1.w,0,L.bloom);bl(b1.t,b0,0,1.2/b0.h);bl(b0.t,b3,1/b3.w,0);bl(b3.t,b2,0,1/b2.h);
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,w,H);[S.r.t,b0.t,b2.t].forEach((t,i)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t)});
  use(post,{uExp:L.exp,uTime:V.time%97,uFall:V.tunnel?0:V.snow*(V.still?.0:1),uDark:V.dark||0,uAsp:asp,uCm:[cx%4096,cy%4096],uGrade:L.grade});gl.drawArrays(gl.TRIANGLES,0,3);
  gl.activeTexture(gl.TEXTURE0);gl.bindVertexArray(null);
}
const setTunnels=(v,i)=>{tunnelMesh=vao(v,i)};
return{gl,cv,size,textures,backdrop,origin,land,slot,upload,pump,drop,render,setTunnels,project,stats,get dim(){return S}};
})();
