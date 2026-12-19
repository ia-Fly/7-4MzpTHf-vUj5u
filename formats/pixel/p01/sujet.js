// Serrure à goupilles. Le barillet (laiton) tourne dans le corps (bleu) seulement si toutes les séparations sont à y = 1.
const PX=[-1.6,-.8,0,.8,1.6],CUT=[-.30,-.05,-.38,-.12,-.25],REST=-.5;
// profil du haut de la clé, dans son repère (pointe à gauche)
function prof(x){let h=.1;PX.forEach((g,i)=>{h=Math.min(h,CUT[i]+Math.max(0,Math.abs(x-g)-.07)*1.45)});return Math.min(h,-.62+(x+2.25)*1.6)}
const SUJET={duree:14,titre:['COMMENT UNE CLÉ','OUVRE UNE SERRURE?'],ralenti:[2.75,3.1],
  etapes:[[3.1,5,'SANS CLÉ : BLOQUÉ',1],[5,7.9,'LA CLÉ SOULÈVE'],[7.9,9.8,"TOUT S'ALIGNE"],[9.8,13.2,'ÇA TOURNE !']],
  etat(t){const L=3.3,F=6.2,s=t<.25?L:t<1.1?mix(L,0,doux(t,.25,1.1)):t<2.5?0:t<3.1?mix(0,F,doux(t,2.5,3.1)):t<5?F:t<7.7?mix(F,0,(t-5)/2.7*(1-.15*(1-borne((t-5)/2.7)))):t<12.7?0:mix(0,L,doux(t,12.7,13.9));
    const r=1.25*(doux(t,1.2,1.65)-doux(t,1.95,2.4)+doux(t,9.9,11.1)-doux(t,11.7,12.5));
    const bas=PX.map(x=>{const v=x-s;return v<-2.25||v>2.6?REST:Math.max(REST,prof(v))}),haut=bas.map((y,i)=>y+1-CUT[i]);
    return{s,r,bas,haut,haut1:haut[0],haut3:haut[2],ok:haut.every(h=>Math.abs(h-1)<.02)}},
  uniformes:s=>({s:s.s,r:s.r,by:s.bas,tp:s.haut,px:PX,ct:CUT}),
  glsl:`uniform float s,r;uniform float by[5],tp[5],px[5],ct[5];
float prof(float u){float h=.1;for(int i=0;i<5;i++)h=min(h,ct[i]+max(0.,abs(u-px[i])-.07)*1.45);return min(h,-.62+(u+2.25)*1.6);}
vec2 map(vec3 p){vec2 o=vec2(1e3,0.);float ch=1e3;for(int i=0;i<5;i++)ch=min(ch,length(p.xz-vec2(px[i],0.))-.215);
 float co=min(cylx(p,1.4,2.35),box(p-vec3(0.,1.9,0.),vec3(2.35,1.45,.62),.12)),creux=min(cylx(p,1.02,3.),max(ch,max(-p.y,p.y-3.1)));o=mn(o,max(max(co,-creux),p.z),1.);
 vec3 q=rx(p,r);float ro=min(cylx(q,1.,2.35),cylx(q-vec3(2.45,0.,0.),1.18,.1)),cq=1e3;for(int i=0;i<5;i++)cq=min(cq,length(q.xz-vec2(px[i],0.))-.215);
 ro=max(max(ro,-box(q-vec3(0.,-.24,0.),vec3(3.,.42,.13),0.)),-max(cq,-q.y-.3));o=mn(o,max(ro,min(q.z,2.36-q.x)),2.);
 for(int i=0;i<5;i++){vec3 g=q-vec3(px[i],0.,0.),h=p-vec3(px[i],0.,0.);float y=by[i],z=tp[i]+.72;
  o=mn(o,max(cyly(g,.18,y,tp[i]),(length(g.xz)-.06-(g.y-y)*1.1)*.67),3.);o=mn(o,cyly(h,.18,tp[i]+.015,z),4.);o=mn(o,ressort(h,.13,.035,z,3.08,6.),5.);}
 vec3 k=q-vec3(s,0.,0.);float la=max(box(k-vec3(.2,-.26,0.),vec3(2.45,.36,.075),0.),(k.y-(k.x<2.3?prof(k.x):.1))*.55);
 float an=max(max(length(k.xy-vec2(3.55,-.25))-1.,abs(k.z)-.11),.24-length(k.xy-vec2(4.05,-.25)));return mn(o,min(la,an),6.);}
float matiere(float id,vec3 p,vec3 n){if(id==1.&&n.z>.98&&abs(p.z)<.01)return 11.;if(id==2.&&rx(n,r).z>.98&&p.x<2.34)return 12.;return id;}`,
  // [cible x,y,z, lacet, tangage, unités par pixel]
  vues:{loin:[1.2,.75,0,.62,.36,.031],goup:[0,1,0,.22,.2,.0195],large:[.5,.8,0,.38,.26,.0255],face:[0,.95,0,.06,.1,.0192],tour:[.5,.6,0,.72,.3,.0255]},
  cles:[[0,'loin'],[2.6,'loin'],[3.3,'goup'],[4.7,'goup'],[5.3,'large'],[7.3,'large'],[8,'face'],[9.5,'face'],[10.1,'tour'],[12.4,'tour'],[13.6,'loin'],[14,'loin']],
  dessus(S,t,K){if(t>3.5&&t<9.9){const a=projette(K,[-2.5,1.01,.2]),b=projette(K,[2.5,1.01,.2]);if(S.ok)trait(a,b,MENTHE,1+Math.floor(t*6)%2);else for(let i=0;i<16;i++)trait(a.map((x,j)=>mix(x,b[j],i/16)),a.map((x,j)=>mix(x,b[j],(i+.55)/16)),ROUGE)}
    if(t>3.5&&t<4.9){etiquette('RESSORT',12,118,K,[-1.6,2.6,.15]);etiquette('GOUPILLE',196,392,K,[.8,.55,.2])}
    if(t>5.6&&t<7.7)etiquette('CLÉ',218,392,K,[2+Math.min(S.s,1),-.45,.1]);if(t>8.1&&t<9.8)etiquette('LIGNE DE COUPE',12,392,K,[-2.2,1,.2]);if(t>10.4&&t<12.3)etiquette('BARILLET',12,392,K,[-1.3,.45,.9])},
  sons:[...[5.9,6.25,6.6,6.95,7.3,.55,.7,.85].map(t=>({type:'clac',t,g:.45})),{type:'grave',t:1.1},{type:'grave',t:7.7},{type:'ding',t:8},{type:'clac',t:11.1,g:.9},{type:'grave',t:11.1},{type:'clac',t:1.65,g:.8}]};
