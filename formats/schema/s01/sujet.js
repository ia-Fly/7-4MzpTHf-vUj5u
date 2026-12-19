// Ascenseur à contrepoids : temps réel x4.
const ACC=4,MC=800,MP=1100,PERS=75,N=8,H=12,V=1,A=0.8,DT=(H/V+V/A)/ACC,D0=.4,D1=D0+DT,U0=6.4,U1=U0+DT;
const monte=i=>4+i*.2, sort=i=>9.85+(N-1-i)*.1;
function trajet(tv){const tr=tv*ACC,ta=V/A,te=H/V+ta;if(tr<=0)return[0,0];if(tr>=te)return[H,0];if(tr<ta)return[A*tr*tr/2,A];if(tr>te-ta)return[H-A*(te-tr)**2/2,-A];return[V*(tr-ta/2),0]}
const YT=575,PX=42,XC=310,XP=170,PY=392,R=70,yDe=h=>YT+(H-h)*PX;
function immeuble(){for(let k=0;k<5;k++){const y=YT+k*126;c.fillStyle=k%2?'#f4f6f8':CLAIR;c.fillRect(413,y-126+(k?0:26),667,126-(k?0:26));
    txt(['4e','3e','2e','1er','RDC'][k],1035,k?y-78:y-66,25,{al:'right',c:GREY});
    if(k>0&&k<4){const w=560+k*70;boite(w,y-104,86,56,3,'#cfe0f3',INK,2);ligne(w+43,y-104,w+43,y-48,INK,2);const p=w+190;boite(p-13,y-25,26,23,3,'#b9714a',INK,2);
      for(const d of[-1,0,1]){c.beginPath();c.ellipse(p+d*11,y-42,7,19,d*.5,0,7);c.fillStyle='#5f9a74';c.fill();c.strokeStyle=INK;c.lineWidth=1.8;c.stroke()}}}
  c.fillStyle='#e6e9ee';c.fillRect(100,475,313,618);for(let k=0;k<5;k++)hachures(413,YT+k*126,680,9);hachures(84,471,16,622);hachures(84,1088,1010,18);
  hachures(84,465,66,10);hachures(190,465,100,10);hachures(330,465,83,10);for(const x of[222,398])ligne(x,476,x,1088,'#a8aeb8',3)}
function gens(t,y0,yt,yc){for(let i=0;i<N;i++){const place=XC-66+i*19,att=440+i*34,a0=1.5+i*.13;
  if(t>=a0&&t<monte(i)){const u=borne((t-a0)/1.6);personne(1130+(att-1130)*u,y0,i,u<1)}
  else if(t>=monte(i)&&t<sort(i)){const u=borne((t-monte(i))/.5);personne(att+(place-att)*doux(u),u<1?y0:yc,i,u<1)}
  else if(t>=sort(i)){const u=(t-sort(i))/1.4;if(u<1)personne(place+(1140-place)*u,yt,i,true)}}}
const SUJET={duree:12,titre:['L’ascenseur descend à vide :','le moteur se repose, ou il force ?'],infos:'cabine 800 kg · contrepoids 1 100 kg · 8 personnes de 75 kg · accéléré 4×',
  etat(t){let h,a=0,dir=0;if(t<D0)h=H;else if(t<D1){const r=trajet(t-D0);h=H-r[0];a=r[1];dir=-1}else if(t<U0)h=0;else if(t<U1){const r=trajet(t-U0);h=r[0];a=r[1];dir=1}else h=H;
    let n=0;for(let i=0;i<N;i++)if(t>=monte(i)+.3&&t<sort(i)+.1)n++;const m=MC+n*PERS;return{h,dir,n,m,ecart:Math.abs(m-MP),force:dir?(dir*(m-MP)*G+(m+MP)*a)/1000:0}},
  scene(s,t){immeuble();const yc=yDe(s.h),yp=yDe(H-s.h),ang=(H-s.h)*PX/R;ligne(XC,PY,XC,yc-96,INK,4);ligne(XP,PY,XP,yp-90,INK,4);boite(XP+R-34,PY+20,68,53,4,'#6d7480');roue(XP+R,PY,R,ang,s.dir!=0);txt('moteur',XP-14,PY-30,25,{al:'right'});
    pastille(s.dir?'le moteur force : '+fr(s.force)+' kN':'à l’arrêt : le frein tient',655,381,s.dir?'rouge':'gris');
    boite(XP-35,yp-90,70,90,4,'#4b5f8f');for(let k=1;k<5;k++)ligne(XP-35,yp-90+k*18,XP+35,yp-90+k*18,'#2c3a5e',2);
    boite(XC-85,yc-96,170,96,4,'#fff6dd');c.fillStyle='#f6e3a8';c.fillRect(XC-40,yc-93,80,6);gens(t,yDe(0),yDe(H),yc);boite(XC-85,yc-96,170,96,4,null,INK,4);boite(XC-88,yc-4,176,10,2,'#454a54');
    const op=t<D0?1-doux(t/.3):t<D1?0:t<U0?doux((t-D1)/.25)*(1-doux((t-6.05)/.3)):t<U1?0:doux((t-U1)/.15);ligne(XC+85,yc-92,XC+85,yc-92+86*(1-op),'#4d98a8',8)},
  calcul:s=>[['écart',RED,{i:1}],[' = | '],[fr(s.m,0),RED],[' − '],['1 100',BLUE],[' | = '],[s.ecart+' kg',RED,{b:1}],['  →  '],[fr(s.ecart*G/1000)+' kN',RED,{b:1}]],
  phrase:(s,t)=>t<D0||t>=U1+1?'Cabine vide : le contrepoids est plus lourd de 300 kg.':t<D1?'Vide en descente : il doit remonter le contrepoids.':t<U0?(s.n==4?'4 personnes : les deux côtés s’équilibrent !':'Les gens montent : l’écart change de côté.'):t<U1?'Pleine en montée : il force exactement pareil.':'Tout le monde descend, et on recommence.',
  detail(s){const X=235,Y=1412;txt('les deux côtés du câble',62,1312,26);ligne(X-80,Y,X-80,Y+86,INK,4);ligne(X+80,Y,X+80,Y+86,INK,4);roue(X,Y,80,(H-s.h)*PX/R,s.dir!=0);
    boite(X-125,Y+86,90,56,5,'#4b5f8f');boite(X+35,Y+86,90,56,5,'#fff6dd');txt('1 100',X-80,Y+123,27,{al:'center',c:'#fff'});txt(fr(s.m,0),X+80,Y+123,27,{al:'center'});
    fleche(X-80,Y+148,MP*.09,Math.PI/2,BLUE);fleche(X+80,Y+148,s.m*.09,Math.PI/2,RED);txt('contrepoids',X-80,Y+306,25,{al:'center',c:BLUE});txt('cabine + gens',X+90,Y+306,25,{al:'center',c:RED})},
  courbes:[{titre:'force du moteur / kN',f:s=>s.force,max:5,reperes:[0,3],couleur:RED},{titre:'hauteur de la cabine / m',f:s=>s.h,max:13,reperes:[0,6,12]}],
  sons:[{type:'moteur',t:D0,d:DT,f:92},{type:'moteur',t:U0,d:DT,f:104},{type:'ding',t:D1},{type:'ding',t:U1},...Array.from({length:N},(_,i)=>({type:'pas',t:monte(i),n:3})),...Array.from({length:N},(_,i)=>({type:'pas',t:sort(i),n:4}))]};
