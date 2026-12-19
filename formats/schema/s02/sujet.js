// Casserole de pâtes : feu moyen puis feu fort. Retour à l'ébullition accéléré 20×.
const MW=3,CW=4.18,MPa=.5,CPa=1.8,TPa=20,CAP=MW*CW+MPa*CPa,TMIX=(MW*CW*100+MPa*CPa*TPa)/CAP,PERTES=.3,LV=2256,ACC=20,
  P0=1.2,P1=2.4,T_IN=1.2,T_MIX=1.6,T_REC=T_MIX+CAP*(100-TMIX)/((P0-PERTES)*ACC),U0=6,U1=10,B_UP=12.3,DUR=15;
// position du panier : 0 = dans l'eau, 1 = levé au-dessus de la casserole
const panier=t=>t<.3?1:t<T_IN?1-doux((t-.3)/(T_IN-.3)):t<B_UP?0:doux((t-B_UP)/1);
const feu=t=>doux((t-U0)/.8)-doux((t-U1)/.8);
const XP=400,PT=600,PB=840,PL=190,PR=610,EAU=640,HB=240;
function carrelage(){c.fillStyle='#f7f8fa';c.fillRect(0,320,1080,580);for(let y=330;y<900;y+=70)ligne(0,y,1080,y,'#dde1e7',2);
  for(let y=330,r=0;y<900;y+=70,r++)for(let x=(r%2)*45;x<1080;x+=90)ligne(x,y,x,Math.min(y+70,900),'#dde1e7',2)}
function etagere(){const Y=720;ligne(30,Y,170,Y,'#8a6a4a',8);for(const x of[50,150])ligne(x,Y,x,Y+20,'#8a6a4a',5);boite(50,Y-80,70,76,10,'#fff',INK,3);boite(56,Y-92,58,16,4,'#c94f4f',INK,2);txt('sel',85,Y-32,25,{al:'center'});
  boite(128,Y-50,34,46,6,'#e7d7b6',INK,2.5)}
function cuisiniere(s,t){c.fillStyle='#e9ecf0';c.fillRect(-10,918,1100,200);boite(-10,900,1100,20,0,'#c2c7cf',INK,3);
  boite(90,985,620,110,10,'#3a3f48',INK,3);boite(110,1000,580,80,6,'#59606b',null);ligne(130,1012,330,1012,'#8d949e',4);txt('four',400,1050,26,{al:'center',c:'#e6e8ec'});
  for(const x of[150,240,330])disque(x,950,17,'#d0d4da',INK,2.5);
  // petit brûleur éteint à droite
  boite(780,885,150,15,4,'#4a4f58',INK,2);ligne(770,880,940,880,INK,5);
  // gros bouton du brûleur allumé
  const K=885,KY=1025,a=-Math.PI/4-s.u*Math.PI/2;disque(K,KY,52,'#d9dce1',INK,4);disque(K,KY,38,'#f1f2f4',INK,2);
  ligne(K,KY,K+Math.cos(a)*44,KY+Math.sin(a)*44,RED,9);disque(K,KY,8,INK,null);
  txt('moyen',K+40,965,25,{c:s.u<.5?RED:GREY,b:s.u<.5});txt('fort',K-40,965,25,{al:'right',c:s.u>=.5?RED:GREY,b:s.u>=.5})}
function flammes(s,t){const n=9+Math.round(4*s.u);for(let k=0;k<13;k++){const vis=k<n;if(!vis)continue;const x=XP+(k-6)*(18+6*s.u),
  h=(22+30*s.u)*(1+.18*Math.sin(2*Math.PI*(t*(3+k%3)/DUR*5)+k)),y=886;
  forme([[x-8,y],[x,y-h],[x+8,y]],'#5a8ff0',null);forme([[x-4,y],[x,y-h*.55],[x+4,y]],'#bcd4ff',null)}
  boite(XP-95,884,190,12,4,'#2e323a',INK,2)}
function pates(x0,y0,t,boul){for(let k=0;k<26;k++){const x=x0+20+alea(k)*270,y=y0+HB-30-alea(k+40)*120,w=boul*3*Math.sin(2*Math.PI*t*4/DUR+k),a=alea(k+80)*3;
  c.save();c.translate(x+w,y);c.rotate(a);boite(-17,-6,34,12,5,'#f0c75e','#a8791f',2);ligne(-9,-5,-13,5,'#c99a35',1.5);ligne(1,-6,-3,6,'#c99a35',1.5);ligne(11,-5,7,5,'#c99a35',1.5);c.restore()}}
function bulles(t,b,u){for(let k=0;k<55;k++){const cy=6+k%4,ph=t*cy/DUR+alea(k),n=Math.floor(ph),f=ph-n,t0=mod((n-alea(k))*DUR/cy,DUR);
  const d=SUJET.etat(t0).dens;if(alea(k*7+mod(n,cy)*13+1)>d)continue;const x=PL+30+alea(k+99)*360+Math.sin(f*9+k)*5,y=PB-12-f*(PB-12-EAU-6),r=3+f*7+alea(k+3)*4;
  disque(x,y,r,'#eaf4ff','#4d86c9',2)}}
function vapeur(t,i){c.save();for(let k=0;k<18;k++){const cy=2+k%2,ph=t*cy/DUR+alea(k+200),n=Math.floor(ph),f=ph-n;if(alea(k*5+mod(n,cy)*11+3)>i)continue;
  c.globalAlpha=.55*(1-f)*borne(f*6);disque(PL+60+alea(k+300)*300+Math.sin(f*5+k)*30,PT-20-f*230,22+f*36,'#c7cfd9',null)}c.restore()}
const SUJET={duree:DUR,titre:['Pâtes : tu montes le feu à fond,','elles cuisent plus vite, ou pas ?'],infos:'eau 3 L · pâtes 500 g · chaleur reçue 1,2 ou 2,4 kW · temps accéléré',
  etat(t){const u=feu(t),P=P0+(P1-P0)*u;let T;if(t<T_IN)T=100;else if(t<T_MIX)T=100-(100-TMIX)*doux((t-T_IN)/(T_MIX-T_IN));
    else if(t<T_REC)T=TMIX+(t-T_MIX)*ACC*(P-PERTES)/CAP;else T=100;
    const b=t<T_IN||t>=T_REC?1:0,vap=b*(P-PERTES)/LV*60000,chauffe=t>=T_IN&&t<T_REC?P-PERTES:0;
    return{u,P,T,vap,chauffe,b,dens:b*(.35+.55*u),pan:panier(t)}},
  scene(s,t){carrelage();etagere();cuisiniere(s,t);
    // grille et flammes
    ligne(XP-180,PB+6,XP+180,PB+6,INK,6);for(const x of[XP-170,XP+170])ligne(x,PB+6,x,900,INK,6);flammes(s,t);
    // casserole
    boite(PL,PT,PR-PL,PB-PT,6,'#cfd5dc',INK,4);
    c.beginPath();c.moveTo(PL+4,PB-4);c.lineTo(PL+4,EAU);
    for(let x=PL+4;x<=PR-4;x+=8)c.lineTo(x,EAU+(1+5*s.dens)*Math.sin(x*.05+2*Math.PI*t*6/DUR));c.lineTo(PR-4,PB-4);c.closePath();c.fillStyle='#d6e8fa';c.fill();
    const by=PT-10-s.pan*(HB+10);pates(PL+35,by,t,s.b);
    if(s.b)bulles(t,s.b,s.u);
    // panier à pâtes (grillage) avec poignée à gauche
    c.save();c.beginPath();c.rect(PL+35,by,PR-PL-70,HB);c.clip();for(let x=PL+35;x<PR-35;x+=16)ligne(x,by,x,by+HB,'#7f8792',1.5);for(let y=by;y<by+HB;y+=16)ligne(PL+35,y,PR-35,y,'#7f8792',1.5);c.restore();
    boite(PL+35,by,PR-PL-70,HB,8,null,'#3d434c',4);ligne(PL+35,by,70,by,INK,7);ligne(70,by,70,by+24,INK,7);
    boite(PL-12,PT-8,PR-PL+24,14,5,'#b3bac3',INK,3);boite(PR+10,PT+22,46,16,6,'#3a3f48',INK,2);ligne(PR,PT+30,PR+12,PT+30,INK,4);
    vapeur(t,s.vap/56);
    // thermomètre de cuisine
    ligne(PR-14,PT-56,PR-18,PB-40,'#7f8792',5);boite(PR-34,PT-110,40,56,6,'#3a3f48',INK,2);ligne(PR+6,PT-96,720,516,INK,3);
    boite(720,480,210,72,10,'#fff',INK,3);txt(fr(s.T,1)+' °C',825,530,38,{al:'center',b:1,c:s.T>99.95?RED:BLUE});txt('eau',825,470,25,{al:'center',c:GREY});
    etiquette('vapeur : '+fr(s.vap,0)+' g/min',640,420,PL+330,PT-120);
    pastille(s.b?(s.u>.5?'feu fort':'feu moyen')+' : '+fr(s.P,1)+' kW':'l’eau se réchauffe',790,360,s.b&&s.u>.5?'rouge':s.b?'gris':'vert');
    // minuteur au mur
    disque(880,700,72,'#fff',INK,4);disque(880,700,60,'#fde9c4',INK,2);ligne(880,628,880,640,INK,4);txt('cuisson',880,690,25,{al:'center',c:GREY});txt('9 min',880,730,36,{al:'center',b:1});
    if(s.pan<.05)etiquette('pâtes',150,790,PL+60,PB-70,'right')},
  calcul:s=>s.b?[['vapeur',RED],[' = ('],[fr(s.P,1),RED],[' − 0,3) kW ÷ 2 256 kJ/kg = '],[fr(s.vap,0)+' g/min',RED,{b:1}]]
    :[['eau',BLUE],[' : +'],[fr(s.chauffe,1),BLUE],[' kW ÷ 13,4 kJ/°C = '],['+'+fr(s.chauffe/CAP*60,1)+' °C/min',BLUE,{b:1}]],
  tailleCalcul:36,
  phrase:(s,t)=>t<T_IN?'Feu moyen : l’eau bout, elle est à 100 °C.':t<T_REC?'Pâtes froides : la chaleur sert à remonter à 100 °C.':t<U0?'Ça rebout : l’eau ne dépasse plus 100 °C.':t<U1+.8?(s.u>.9?'Feu fort : plus de vapeur, mais toujours 100 °C !':'On monte le feu…'):t<B_UP?'Feu moyen : même 100 °C, mêmes 9 minutes.':'Ce sont les 100 °C qui cuisent, pas les bulles.',
  detail(s){txt('où part la chaleur du feu',62,1312,26);const X=110,Y0=1350,Y1=1660,yT=Y1-(s.T-20)/90*(Y1-Y0-20);
    boite(X-16,Y0,32,Y1-Y0,16,'#fff',INK,3);disque(X,Y1+18,26,s.T>99.95?RED:BLUE,INK,3);boite(X-8,yT,16,Y1-yT+10,6,s.T>99.95?RED:BLUE,null);
    const y100=Y1-80/90*(Y1-Y0-20);ligne(X+16,y100,X+30,y100,INK,3);txt('100',X-24,y100+8,23,{al:'right'});txt(fr(s.T,1)+' °C',X+6,Y1+80,27,{al:'center',b:1,c:s.T>99.95?RED:BLUE});
    const L=[['reçue',s.P,'#e39b3b'],['vapeur',s.vap/60000*LV,BLUE],['pertes',PERTES,'#9aa0aa'],['eau plus chaude',s.chauffe,RED]];
    L.forEach(([n,v,col],i)=>{const y=1365+i*90;txt(n+' : '+fr(v,1)+' kW',190,y,26,{b:i==3,c:i==3?RED:INK});boite(190,y+14,300,26,5,'#f1f2f4','#c9cdd4',1.5);if(v>.01)boite(190,y+14,v*125,26,5,col,INK,2)})},
  courbes:[{titre:'température de l’eau / °C',f:s=>s.T,min:90,max:105,reperes:[90,100],couleur:RED},{titre:'vapeur produite / g/min',f:s=>s.vap,max:65,reperes:[0,24,56],couleur:BLUE}],
  sons:[{type:'clac',t:.3},{type:'eau',t:T_IN-.1,d:.6},{type:'souffle',t:0,d:T_IN,g:.4},{type:'souffle',t:T_REC,d:U0-T_REC,g:.4},{type:'clac',t:U0},{type:'souffle',t:U0+.4,d:U1-U0,g:.8},{type:'clac',t:U1},{type:'souffle',t:U1+.6,d:DUR-U1-.6,g:.4},{type:'eau',t:B_UP,d:.8},{type:'ding',t:T_REC}]};
