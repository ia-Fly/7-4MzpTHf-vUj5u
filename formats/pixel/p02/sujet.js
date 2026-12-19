// Agrafeuse de bureau, vue en coupe au niveau de l'agrafe de tête (plan z = 0).
// Le magasin (violet) descend sur le papier, la lame (laiton) pousse l'agrafe de tête hors de la barrette,
// les pattes traversent le papier puis glissent dans la rainure de l'enclume (rouge) qui les replie vers l'intérieur.
// Unités arbitraires. Agrafe : demi-dos W, pattes L, fil de rayon R. Papier : dessus YT, enclume : dessus 0, pli à YK.
const W2=.6,L=.75,R=.04,YT=.25,YK=-.03,M0=.75,MP=.25,P=.1;
const D0=M0+L+R,DP=YT+2*R,DD=MP+L+R-DP;           // lame : 1.54 au repos, 0.33 à fond ; course après contact 0.71
// un coup d'agrafeuse : t1-t2 le magasin descend, drv = [[ta,tb,dd]...] la lame pousse, t4-t5 tout remonte, t6-t7 la barrette avance
function coup(t,c){let m=M0,dd=0;
  if(t>=c.t1)m=mix(M0,MP,doux(t,c.t1,c.t2));
  let v=0;for(const[a,b,x]of c.drv){if(t>=a)dd=mix(v,x,doux(t,a,b));v=x}
  if(t>=c.t4){m=mix(MP,M0,doux(t,c.t4,c.t5));dd=mix(DD,0,doux(t,c.t4,c.t5))}
  const tire=t>=c.t3,yc=tire?YT+R:m+L-dd;
  return{m,d:m+L+R-dd,yc,tire,av:doux(t,c.t6,c.t7)}}
const RAP={t1:.2,t2:.45,drv:[[.45,.85,DD]],t3:.85,t4:1,t5:1.35,t6:1.4,t7:1.65};
const LENT={t1:3.1,t2:5,drv:[[5,7.4,MP-YK],[7.4,9.8,DD]],t3:9.8,t4:10,t5:11.2,t6:11.5,t7:12.5};
// 1re poussée lente : la pointe arrive au fond de la rainure (yc-L = YK  =>  dd = MP-YK = 0.28), puis le pli commence
const SUJET={duree:14,titre:['QUI PLIE LES PATTES',"DE L'AGRAFE ?"],ralenti:[2.75,3.1],
  etapes:[[3.1,5,'ON APPUIE'],[5,7.4,'LA LAME POUSSE'],[7.4,9.8,'LA RAINURE PLIE',1],[9.8,13,'LA SUIVANTE AVANCE']],
  etat(t){let s,px=0,py=0;
    if(t<2.4){s=coup(t,RAP);py=.13*doux(t,1.7,1.85);px=10*doux(t,1.85,2.4)}
    else if(t<13.35){s=coup(t,LENT);if(t<3.1)px=-10*(1-doux(t,2.4,3.05));else{py=.13*doux(t,12.7,12.85);px=10*doux(t,12.85,13.35)}}
    else{s=coup(0,RAP);px=-10*(1-doux(t,13.35,13.9))}
    const yc=s.yc,b=Math.max(0,L-(yc-YK));
    return{m:s.m,d:s.d,yc,b,av:s.av,px,py,sx:s.tire?px:0,sy:yc+(s.tire?py:0),sk:YK+(s.tire?py:0),
      am:Math.asin((M0-s.m)/5.2),ac:Math.asin((D0-s.d)/5.4)}},
  uniformes:s=>({mg:s.m,dv:s.d,sx:s.sx,sy:s.sy,sb:s.b,sk:s.sk,av:s.av,px:s.px,py:s.py,am:s.am,ac:s.ac}),
  glsl:`uniform float mg,dv,sx,sy,sb,sk,av,px,py,am,ac;
float seg2(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/max(dot(d,d),1e-6),0.,1.));}
vec2 map(vec3 p){vec2 o=vec2(1e3,0.);
 float ba=min(box(p-vec3(0.,-.45,-2.75),vec3(.95,.25,3.3),.08),box(p-vec3(0.,.9,-5.6),vec3(.45,1.2,.35),.1));o=mn(o,max(ba,p.z),8.);
 vec2 cq=vec2(abs(p.x)-.38,p.y-.04)/vec2(.3,.19);float cu=max((length(cq)-1.)*.19,abs(p.z)-.12);
 float an=max(box(p-vec3(0.,-.15,-.1),vec3(.8,.15,.5),.02),-cu);o=mn(o,max(an,p.z),3.);
 o=mn(o,max(box(p-vec3(px,py+.125,-.9),vec3(1.6,.125,.9),0.),p.z),6.);
 vec3 H=vec3(0.,1.,-5.2),q=rx(p-H,am)+H;
 float mz=max(box(q-vec3(0.,1.2,-2.55),vec3(.75,.45,2.6),.03),-box(q-vec3(0.,.9,-2.5),vec3(.66,.67,2.8),0.));
 mz=max(mz,-box(q-vec3(0.,1.6,0.),vec3(.66,.1,.05),0.));mz=max(mz,-box(q-vec3(1.,1.2,-1.),vec3(.45,1.,1.),0.));
 mz=min(mz,box(q-vec3(0.,1.11,-2.6),vec3(.5,.3,2.55),0.));o=mn(o,max(mz,p.z),9.);
 float zz=q.z-av*.1,k=clamp(floor(zz/.1+.5),-50.,-1.),lz=zz-k*.1;vec2 s2=vec2(abs(q.x),q.y);
 float st=length(vec2(min(seg2(s2,vec2(0.,1.5),vec2(.6,1.5)),seg2(s2,vec2(.6,1.5),vec2(.6,.75))),lz))-.04;
 vec2 t2=vec2(abs(p.x-sx),p.y);float dg=min(seg2(t2,vec2(0.,sy),vec2(.6,sy)),seg2(t2,vec2(.6,sy),vec2(.6,max(sy-.75,sk))));
 if(sb>.001)dg=min(dg,seg2(t2,vec2(.6,sk),vec2(.6-sb,sk)));st=min(st,length(vec2(dg,p.z))-.04);o=mn(o,max(st,p.z-.015),5.);
 o=mn(o,max(box(p-vec3(0.,dv+.5,0.),vec3(.62,.5,.035),0.),p.z-.01),2.);
 vec3 G=vec3(0.,2.,-5.4),r=rx(p-G,ac)+G;
 float cv=max(box(r-vec3(0.,2.3,-2.6),vec3(.85,.5,2.95),.2),-box(r-vec3(0.,1.9,-2.6),vec3(.78,.5,3.),0.));
 cv=max(cv,-box(r-vec3(1.,1.9,-1.),vec3(.22,.5,1.),0.));o=mn(o,max(cv,p.z),1.);return o;}
float matiere(float id,vec3 p,vec3 n){bool cut=n.z>.98&&abs(p.z)<.01;
 if(id==6.&&cut)return mod(floor((p.y-py)/.0625),2.)<1.?16.:6.;
 if(id==3.&&!cut&&length(vec2(abs(p.x)-.38,p.y-.04)/vec2(.3,.19))<1.03&&abs(p.z)<.125)return 8.;
 if(cut&&(id==1.||id==3.||id==8.||id==9.))return id+10.;return id;}`,
  // [cible x,y,z, lacet, tangage, unités par pixel]
  vues:{loin:[0,1,-2.4,.75,.38,.028],face:[0,1.1,0,.3,.15,.0145],perce:[0,.6,0,.2,.12,.0125],plie:[0,.15,0,.14,.06,.0078],suiv:[.3,1.1,-1,1.25,.25,.016]},
  cles:[[0,'loin'],[2.6,'loin'],[3.3,'face'],[4.8,'face'],[5.3,'perce'],[7.1,'perce'],[7.6,'plie'],[9.6,'plie'],[10.1,'suiv'],[12.4,'suiv'],[13.3,'loin'],[14,'loin']],
  dessus(S,t,K){
    if(t>3.3&&t<4.9){etiquette('MAGASIN',12,108,K,[-.72,S.m+.6,0]);etiquette('AGRAFE',190,390,K,[.25,S.yc,0])}
    if(t>5.3&&t<7.3){etiquette('LAME',200,108,K,[.3,S.d+.25,0]);etiquette('PAPIER',12,390,K,[-1.1,.18,0])}
    if(t>7.6&&t<9.7){etiquette('RAINURE',12,390,K,[-.38,-.09,0]);if(S.b>.05)etiquette('PATTE',200,390,K,[.6-S.b*.6,YK,0])}
    if(t>10.2&&t<12.6)etiquette('AGRAFE SUIVANTE',12,108,K,[.64,1.1+S.m-M0,-.1+S.av*.1])},
  sons:[{type:'clac',t:.85,g:.9},{type:'grave',t:.85},{type:'clac',t:1.62,g:.4},{type:'souffle',t:1.85},{type:'souffle',t:2.45},
    {type:'grave',t:4.95},{type:'clac',t:5.2,g:.5},{type:'clac',t:7.4,g:.6},{type:'clac',t:9.7,g:.9},{type:'ding',t:9.85},
    {type:'clac',t:12.45,g:.5},{type:'souffle',t:12.9},{type:'souffle',t:13.4}]};
