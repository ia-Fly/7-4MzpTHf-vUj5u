// Mise en page commune : titre, scène (310–1110), calcul, détail (gauche), courbes (droite). SUJET est défini par sujet.js.
const S=SUJET,TB=S.duree;
function courbe(x,y,w,h,g,t){const L=w-25,M=360,X=k=>x+L*k/M,Y=v=>y+h-h*(v-(g.min||0))/(g.max-(g.min||0)),val=u=>g.f(S.etat(mod(u,TB)));
  txt(g.titre,x-40,y-26,26);for(const v of g.reperes)if(v!=(g.min||0))ligne(x,Y(v),x+L,Y(v),'#c9cdd4',1.5,[6,6]);
  c.beginPath();for(let k=0;k<=M;k++)c[k?'lineTo':'moveTo'](X(k),Y(val(t-TB+TB*k/M)));c.strokeStyle=g.couleur||INK;c.lineWidth=4;c.lineJoin='round';c.stroke();
  for(const v of g.reperes)txt(fr(v,g.dec||0),x-10,Y(v)+8,23,{al:'right'});
  ligne(x,y+h,x+w,y+h);ligne(x,y+h,x,y-12);forme([[x+w+10,y+h],[x+w-5,y+h-6],[x+w-5,y+h+6]],INK,null);forme([[x,y-22],[x-6,y-7],[x+6,y-7]],INK,null);
  disque(x+L,Y(val(t)),8,g.couleur||INK,null)}
function render(t){t=mod(t,TB);if(TB-t<1e-9)t=0;const s=S.etat(t);window.__textes=[];c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.fillStyle='#fff';c.fillRect(0,0,1080,1920);c.translate(0,-40);
  S.titre.forEach((l,i)=>txt(l,540,172+i*64,S.taille||56,{al:'center'}));txt(S.infos,540,282,27,{al:'center',c:GREY});
  c.save();S.scene(s,t);c.restore();
  suite(S.calcul(s,t),62,1190,S.tailleCalcul||44);txt(S.phrase(s,t),62,1240,31,{c:GREY});
  c.save();S.detail(s,t);c.restore();
  courbe(600,1345,360,130,S.courbes[0],t);courbe(600,1560,360,110,S.courbes[1],t);
  txt('@situation.douteuse',540,1765,28,{al:'center',c:GREY})}
document.fonts.ready.then(()=>{render(0);window.__ready=true});
