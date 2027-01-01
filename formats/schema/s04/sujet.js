// Freinage d'urgence : deux voitures, 50 et 60 km/h, même réaction (1,5 s), même freinage (7 m/s²). Ralenti 2×, puis retour en arrière.
const TR=1.5,AF=7,K=.5,T0=2.5,TF=11.2,VA=50/3.6,VB=60/3.6,XC=35,RM=(TF-T0)*K;
const DSA=VA*TR+VA*VA/(2*AF),DSB=VB*TR+VB*VB/(2*AF),RHIT=TR+(VB-Math.sqrt(VB*VB-2*AF*(XC-VB*TR)))/AF,VHIT=Math.sqrt(VB*VB-2*AF*(XC-VB*TR));
const X=m=>240+17*m, YA=640, YB=940;
function mouv(v,r){if(r<TR)return[v*r,v];const u=r-TR,ts=v/AF;if(u<ts)return[v*TR+v*u-AF*u*u/2,v-AF*u];return[v*TR+v*v/(2*AF),0]}
function tr(t){return t<=TF?(t-T0)*K:RM-(RM+T0*K)*doux((t-TF)/(14-TF))}
function decor(yg,k){c.fillStyle=k?'#f6f4ee':'#f2f6f9';c.fillRect(-10,yg-185,1100,185);
  for(let i=0;i<7;i++){const x=20+i*160+(k?60:0),h=70+alea(i+k*9)*70,w=92;boite(x,yg-h,w,h,3,['#e3e7ec','#ece4da','#dfe8e1'][(i+k)%3],'#9aa0aa',2);
    for(let a=0;a<2;a++)for(let b=0;b<Math.floor(h/36);b++)boite(x+16+a*38,yg-h+12+b*34,22,18,2,'#fff','#9aa0aa',1.5);
    const xa=x+122;ligne(xa,yg,xa,yg-38,'#8a7560',5);disque(xa,yg-52,20,'#cfe3cf','#8aa08a',2)}}
function route(yg,v,pos,lab,col){c.fillStyle='#e4e6ea';c.fillRect(-10,yg,1100,72);ligne(-10,yg,1090,yg,INK,3);ligne(-10,yg+72,1090,yg+72,INK,2);
  for(let x=-10;x<1090;x+=70)ligne(x,yg+38,x+36,yg+38,'#fff',5);
  if(pos>0){const p1=Math.min(pos,v*TR);c.fillStyle='rgba(120,128,140,.35)';c.fillRect(X(0),yg+3,p1*17,66);
    if(pos>v*TR){c.fillStyle=col=='b'?'rgba(47,95,196,.28)':'rgba(212,56,27,.28)';c.fillRect(X(v*TR),yg+3,(pos-v*TR)*17,66)}
    if(p1*17>190)txt('réaction '+fr(p1,1)+' m',X(p1/2),yg+60,24,{al:'center',c:INK});
    const p2=pos-v*TR;if(p2*17>160)txt('freinage '+fr(p2,1)+' m',X(v*TR+p2/2),yg+60,24,{al:'center',c:col=='b'?BLUE:RED,b:1})}
  txt(lab,55,yg+60,28,{b:1,c:col=='b'?BLUE:RED})}
function panneau(x,yg,n){ligne(x,yg,x,yg-95,'#6d7480',6);disque(x,yg-120,30,'#fff',RED,8);txt(n,x,yg-110,28,{al:'center',b:1})}
function voiture(xf,yg,col,ang,frein){c.save();c.translate(xf,yg);c.scale(1.3,1.3);c.translate(-xf,-yg);const L=118,x0=xf-L;
  forme([[x0+20,yg-42],[x0+38,yg-72],[x0+80,yg-72],[x0+100,yg-42]],col,INK,2.5);
  forme([[x0+42,yg-67],[x0+57,yg-67],[x0+57,yg-46],[x0+32,yg-46]],'#cfe0f3',INK,2);forme([[x0+62,yg-67],[x0+78,yg-67],[x0+93,yg-46],[x0+62,yg-46]],'#cfe0f3',INK,2);
  boite(x0,yg-44,L,28,9,col,INK,2.5);ligne(x0+60,yg-44,x0+60,yg-18,INK,1.5);
  boite(xf-9,yg-39,8,8,2,'#ffe9a0',INK,1.5);if(frein)disque(x0+1,yg-34,13,'rgba(255,50,20,.35)',null);boite(x0+1,yg-40,7,10,2,frein?'#ff2a1a':'#8a2a20',INK,1.5);
  roue(x0+27,yg-14,14,ang,frein);roue(x0+93,yg-14,14,ang,frein);c.restore()}
function carton(x,y,a=0){c.save();c.translate(x+25,y-22);c.rotate(a);boite(-25,-22,50,44,2,'#c8965a',INK,2.5);ligne(-25,-8,25,-8,'#e8c48a',6);ligne(0,-22,0,-8,'#a87a44',1.5);c.restore()}
function compteur(cx,cy,R,v,col,lab){c.beginPath();c.arc(cx,cy,R,.75*Math.PI,2.25*Math.PI);c.lineWidth=14;c.strokeStyle='#e6e9ee';c.stroke();
  c.beginPath();c.arc(cx,cy,R,.75*Math.PI,.75*Math.PI+1.5*Math.PI*borne(v/80));c.strokeStyle=col;c.stroke();
  for(let k=0;k<=8;k++){const a=.75*Math.PI+1.5*Math.PI*k/8;ligne(cx+Math.cos(a)*(R-22),cy+Math.sin(a)*(R-22),cx+Math.cos(a)*(R-10),cy+Math.sin(a)*(R-10),INK,k%2?2:3.5);
    if(k%2==0)txt(k*10,cx+Math.cos(a)*(R+23),cy+Math.sin(a)*(R+23)+8,23,{al:'center',c:GREY})}
  const a=.75*Math.PI+1.5*Math.PI*borne(v/80);ligne(cx,cy,cx+Math.cos(a)*(R-16),cy+Math.sin(a)*(R-16),col,6);disque(cx,cy,9,INK,null);
  txt(fr(v,0)+' km/h',cx,cy+R+42,32,{al:'center',b:1,c:col});txt(lab,cx,cy+R+80,25,{al:'center',c:GREY})}
const SUJET={duree:14,titre:['À 50, elle s’arrête pile.','À 60, tu tapes à 10 ou 42 km/h ?'],infos:'réaction 1,5 s · freinage 7 m/s² · route sèche · ralenti 2×',
  etat(t){const r=tr(t),a=mouv(VA,r),b=mouv(VB,r),db=borne(b[0]-VB*TR,0,99),touche=r>=RHIT,u=r-RHIT;
    return{r,xa:a[0],xb:b[0],va:a[1]*3.6,vb:b[1]*3.6,vms:b[1],db,vchoc:VHIT*3.6,touche,rew:t>TF,freinA:r>=TR&&a[1]>0,freinB:r>=TR&&b[1]>0,
      cbx:touche?XC+1.3*VHIT*u:XC,cbh:touche?Math.max(0,5*u-4.9*u*u):0,cba:touche?7*u:0,chute:r<0?-1:Math.max(0,1-(r/.3)**2)}},
  scene(s,t){decor(YA,0);decor(YB,1);route(YA,VA,s.xa,'à 50 km/h','b');route(YB,VB,s.xb,'à 60 km/h','r');panneau(150,YA,'50');panneau(150,YB,'60');
    ligne(X(0),YA-180,X(0),YB+72,GREY,2,[8,8]);ligne(X(XC),YA-180,X(XC),YB+34,'#a87a44',2,[8,8]);ligne(X(XC),YB+74,X(XC),1042,'#a87a44',2,[8,8]);
    txt('carton à 35 m',X(XC)+6,YA-196,25,{al:'center',c:'#8a5a2b',halo:true});txt('ici, on voit le carton tomber',X(0),YA-196,25,{al:'center',c:GREY,halo:true});
    const ca=s.chute<0?null:160*s.chute;if(ca!==null){carton(X(XC),YA-ca);if(!s.touche)carton(X(XC),YB-ca);else carton(X(s.cbx),YB-17*s.cbh,s.cba)}
    if(s.touche&&s.r<RHIT+.2&&!s.rew){const k=1-(s.r-RHIT)/.2;forme(Array.from({length:16},(_,i)=>{const a=i*Math.PI/8,q=(i%2?30:70)*(.6+.4*k);return[X(XC)+Math.cos(a)*q,YB-40+Math.sin(a)*q]}),'#ffd84a',RED,3)}
    voiture(X(s.xa),YA,'#5b86d6',s.xa/.3,s.freinA);voiture(X(s.xb),YB,'#e0644a',s.xb/.3,s.freinB);
    const p=s.rew?['◀◀ retour en arrière','gris']:s.r<0?['deux voitures, même route','gris']:s.r<TR?['réaction : on ne freine pas encore','gris']:s.touche?['choc à '+fr(s.vchoc,0)+' km/h','rouge']:['les deux freinent','vert'];
    pastille(p[0],540,370,p[1]);
    ligne(X(0),1050,X(45),1050,INK,2.5);for(let m=0;m<=45;m+=5){ligne(X(m),1042,X(m),1058,INK,m%10?2:3);if(m%10==0)txt(m+' m',X(m),1086,23,{al:'center',c:GREY})}},
  tailleCalcul:40,
  calcul:s=>[['à 60 : v',RED,{i:1}],[' = √(16,7² − 2 × 7 × '],[fr(s.db,1),RED],[') = '],[fr(s.vms,1)+' m/s',RED,{b:1}],[' = '],[fr(s.vb,0)+' km/h',RED,{b:1}]],
  phrase:(s,t)=>s.rew?'10 km/h de plus au départ, 42 km/h au choc.':s.r<0?'Même route, même voiture : l’une à 50, l’autre à 60.':s.r<TR?'Un carton tombe : 1,5 s de réaction, sans freiner.':!s.touche?'Elles freinent pareil : 7 m/s² chacune.':s.xa<DSA-.01?'À 60, le carton est touché : la voiture à 50 freine encore.':'Celle à 50 s’arrête pile, 40 cm avant le carton.',
  detail(s){txt('les deux compteurs',62,1312,26);compteur(170,1465,80,s.va,BLUE,'voiture à 50');compteur(405,1465,80,s.vb,RED,'voiture à 60');
    if(s.touche&&!s.rew)txt('au choc : '+fr(s.vchoc,0)+' km/h',405,1690,27,{al:'center',b:1,c:RED})},
  courbes:[{titre:'vitesse de la voiture à 60 / km/h',f:s=>s.vb,max:65,reperes:[0,42,60],couleur:RED},{titre:'vitesse de la voiture à 50 / km/h',f:s=>s.va,max:65,reperes:[0,50],couleur:BLUE}],
  sons:[{type:'moteur',t:0,d:T0+TR/K,f:96},{type:'souffle',t:T0,d:.6},{type:'clac',t:T0+.6,g:.5},{type:'souffle',t:T0+TR/K,d:4,f:300},{type:'clac',t:T0+RHIT/K},{type:'grave',t:T0+RHIT/K},{type:'ding',t:T0+(TR+VA/AF)/K},{type:'souffle',t:TF,d:2.8}]};
