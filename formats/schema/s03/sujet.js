// Biceps et levier du coude : on lève un sac de 5 kg, l'avant-bras tourne autour du coude.
const MB=5,MA=2.5,DUR=12,
  K=[[0,0],[.2,0],[1.8,45],[3.6,45],[4.8,90],[8.6,90],[11.2,0],[12,0]];
function angle(t){for(let i=1;i<K.length;i++)if(t<=K[i][0]){const[a,x]=K[i-1],[b,y]=K[i];return x+(y-x)*doux((t-a)/(b-a))}return 0}
const SOL=1095,XS=300,YS=472,YC=616,LA=175,INS=18;   // épaule, coude, main (px) ; 4,6 px/cm
const peau='#f0c9a4',tshirt='#4d98a8';
function decor(){c.fillStyle='#f4f6f8';c.fillRect(0,320,1080,SOL-320);for(let x=0;x<1080;x+=120)ligne(x,320,x,SOL,'#e4e7ec',2);
  hachures(-10,SOL,1100,24);
  // tapis de sol
  boite(150,SOL-10,330,10,4,'#7a6a58',INK,2)}
function corps(s){const sh='#2b2f38';
  // jambes et chaussures
  boite(262,700,34,SOL-712,10,'#3b4660',INK,2.5);boite(304,700,34,SOL-712,10,'#46526e',INK,2.5);
  boite(258,SOL-24,58,22,8,sh,INK,2);boite(300,SOL-24,58,22,8,sh,INK,2);
  // bras arrière (caché en partie) et torse
  boite(240,455,120,260,34,tshirt,INK,3);boite(240,690,120,30,8,'#3b4660',INK,2.5);
  // cou et tête (de profil, regarde à droite)
  boite(290,420,26,44,6,peau,INK,2.5);disque(305,392,50,peau,INK,3);
  c.beginPath();c.arc(300,385,52,Math.PI*.95,Math.PI*1.9);c.lineTo(296,352);c.closePath();c.fillStyle='#4b3020';c.fill();
  forme([[353,388],[364,404],[352,410]],peau,INK,2.5);disque(332,385,4.5,INK,null);ligne(330,420,346,418,INK,2.5);
  c.beginPath();c.ellipse(292,396,9,13,0,0,7);c.fillStyle=peau;c.fill();c.strokeStyle=INK;c.lineWidth=2;c.stroke()}
function sac(x,y){// y = main ; le sac pend toujours à la verticale
  ligne(x-6,y+4,x-30,y+48,'#6b4b2e',5);ligne(x+6,y+4,x+30,y+48,'#6b4b2e',5);
  // bouteilles qui dépassent
  for(const d of[-22,0,22]){boite(x+d-9,y+30,18,40,5,'#cfe6f7',INK,2);boite(x+d-5,y+24,10,8,2,'#2f5fc4',INK,1.5)}
  forme([[x-48,y+48],[x+48,y+48],[x+42,y+168],[x-42,y+168]],'#e7d7b6',INK,3);ligne(x-46,y+62,x+46,y+62,'#b79e72',2);
  txt('5 kg',x,y+122,30,{al:'center',b:1,c:BLUE})}
function bras(s){const f=s.phi*Math.PI/180,xe=XS,ye=YC,xm=xe+LA*Math.sin(f),ym=ye+LA*Math.cos(f),xi=xe+INS*Math.sin(f),yi=ye+INS*Math.cos(f),k=s.kg/57.5;
  sac(xm,ym);
  // bras : épaule → coude (vertical)
  ligne(XS,YS+10,xe,ye,peau,36);c.lineCap='round';ligne(XS,YS+10,xe,ye,INK,40);ligne(XS,YS+10,xe,ye,peau,34);
  // biceps qui gonfle avec la force
  const bw=7+16*k;c.beginPath();c.ellipse(XS+12+bw*.35,(YS+ye)/2+6,bw,52,0,0,7);c.fillStyle=k>.05?`rgba(212,56,27,${.25+.55*k})`:peau;c.fill();c.strokeStyle=INK;c.lineWidth=2.5;c.stroke();
  ligne(XS+14,(YS+ye)/2+56,xi+8*Math.cos(f),yi-8*Math.sin(f),RED,4);
  // manche
  boite(XS-24,YS-8,48,58,14,tshirt,INK,3);
  // avant-bras : coude → main
  ligne(xe,ye,xm,ym,INK,34);ligne(xe,ye,xm,ym,peau,28);c.lineCap='butt';
  disque(xe,ye,9,'#fff',INK,3);disque(xm,ym,17,peau,INK,3)}
function piles(s){const B=1030,XA=690,XB=900,P=42;
  txt('le biceps tire autant que :',800,440,28,{al:'center',c:GREY});
  const pile=(x,kg,col)=>{const n=kg/5;for(let i=0;i<Math.ceil(n-1e-6);i++){const h=Math.min(1,n-i)*P,y=B-i*(P+4)-h;
      boite(x-62,y,124,h,6,col,INK,2.5);if(h>P-.5)txt('5 kg',x,y+30,23,{al:'center',c:'#fff',b:1})}
    return B-n*(P+4)};
  hachures(600,B,400,12);for(const x of[620,980])ligne(x,B+12,x,SOL,'#8a909a',6);
  const ya=pile(XA,MB,'#4b6aa8'),yb=pile(XB,s.kg,'#b8442a');
  txt('5 kg',XA,ya-16,34,{al:'center',b:1,c:BLUE});txt(fr(s.kg,0)+' kg',XB,Math.min(yb,B)-16,34,{al:'center',b:1,c:RED});
  txt('le sac',XA,B+46,26,{al:'center'});txt('le biceps',XB,B+46,26,{al:'center'})}
const SUJET={duree:DUR,titre:['Coude plié, tu tiens 5 kg :','ton biceps tire 5 kg ou 58 kg ?'],
  infos:'sac 5 kg · avant-bras 2,5 kg · biceps à 4 cm du coude, main à 38 cm',
  etat(t){const phi=angle(t),sn=Math.sin(phi*Math.PI/180),kg=(MA*16+MB*38)/4*sn;   // moments en kg·cm, bras du biceps 4 cm
    return{phi,levier:38*sn,kg,force:kg*G,fois:kg/MB}},
  scene(s,t){decor();corps(s);bras(s);piles(s);
    etiquette('biceps',205,560,XS+14,548,'right');etiquette('coude = pivot',205,650,XS-6,YC+4,'right');
    pastille(s.kg<.5?'bras tendu : biceps au repos':'biceps : '+fr(s.fois,1)+' × le poids du sac',700,368,s.kg<.5?'vert':'rouge')},
  calcul:s=>[['biceps',RED],[' = (5×'],['38',BLUE],[' + 2,5×16) × sin '],[fr(s.phi,0)+'°',BLUE],[' ÷ '],['4',RED],[' = '],[fr(s.kg,0)+' kg',RED,{b:1}]],
  tailleCalcul:40,
  phrase:(s,t)=>t<.2||t>11.2?'Bras tendu : ce sont les os qui portent le sac.':t<1.8?'Le bras se plie : le sac s’éloigne du coude.':t<3.6?'À 45° : déjà 41 kg pour le biceps.':t<4.8?'On monte jusqu’à l’horizontale…':t<8.6?'Le sac à 38 cm du coude, le biceps à 4 cm !':'Le bras redescend : l’effort retombe.',
  detail(s){txt('le coude est un levier',62,1312,26);const f=s.phi*Math.PI/180,X=140,Y=1480,L=190,xm=X+L*Math.sin(f),ym=Y+L*Math.cos(f),xi=X+20*Math.sin(f),yi=Y+20*Math.cos(f);
    ligne(X,Y,X,1345,'#a8aeb8',14);txt('bras',X-16,1380,24,{al:'right',c:GREY});  // humérus
    if(s.levier>.5){ligne(X,Y,X,ym,GREY,2,[6,6]);ligne(X,ym,xm,ym,BLUE,4,[10,6])}
    ligne(X,Y,xm,ym,'#c9a27a',16);disque(X,Y,11,'#fff',INK,3);
    fleche(xi,yi,-s.force*.22,Math.PI/2,RED,8);fleche(xm,ym+10,(MB*G)*.22+8,Math.PI/2,BLUE,8);disque(xm,ym,9,BLUE,null);
    txt('coude',X-20,Y+8,24,{al:'right',c:GREY});
    const XT=355;txt('biceps tire',XT,1375,26,{c:RED});txt(fr(s.force,0)+' N',XT,1412,32,{c:RED,b:1});
    txt('sac : 49 N',XT,1462,26,{c:BLUE});txt('soit '+fr(s.fois,1)+' ×',XT,1520,30,{c:RED,b:1});txt('le poids du sac',XT,1556,24,{c:GREY});
    txt('bras de levier',XT,1620,26,{c:BLUE});txt('du sac : '+fr(s.levier,0)+' cm',XT,1656,26,{c:BLUE,b:1});txt('biceps : 4 cm',XT,1700,26,{c:RED})},
  courbes:[{titre:'force du biceps / kg',f:s=>s.kg,max:65,reperes:[0,41,58],couleur:RED},{titre:'bras de levier du sac / cm',f:s=>s.levier,max:42,reperes:[0,27,38],couleur:BLUE}],
  sons:[{type:'souffle',t:.2,d:1.6,g:.5},{type:'bip',t:1.8},{type:'souffle',t:3.6,d:1.2,g:.7},{type:'grave',t:4.8,d:3.8,f:70},{type:'bip',t:4.8},{type:'souffle',t:8.6,d:2.6,g:.4},{type:'clac',t:11.2}]};
