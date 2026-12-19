// Boîte à outils des schémas. Tout dessin dépend seulement de t : pas de hasard, pas d'horloge, pas de réseau.
const G=9.8, INK='#16181d', RED='#d4381b', VIF='#FF4B2B', BLUE='#2f5fc4', VERT='#2e8b63', GREY='#5b6069', CLAIR='#eef1f4';
const POLICE='"Liberation Serif","DejaVu Serif",serif';
const c=document.getElementById('c').getContext('2d');
const mod=(a,b)=>((a%b)+b)%b, borne=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), doux=x=>{x=borne(x);return x*x*(3-2*x)}, mix=(a,b,u)=>a+(b-a)*u;
const fr=(x,d=1)=>{const s=Math.abs(x).toFixed(d).split('.');return (x<0&&+x.toFixed(d)!=0?'−':'')+s[0].replace(/\B(?=(\d{3})+$)/g,' ')+(s[1]?','+s[1]:'')};
const alea=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};      // faux hasard fixe : même n, même valeur
window.__textes=[];
// Texte. o : {c couleur, b gras, i italique, al 'left'|'center'|'right', halo}. Rend la largeur. Les boîtes servent au contrôle (débordement, chevauchement).
function txt(s,x,y,sz,o={}){s=String(s);c.font=`${o.i?'italic ':''}${o.b?'bold ':''}${sz}px ${POLICE}`;c.textAlign=o.al||'left';c.textBaseline='alphabetic';
  if(o.halo){c.strokeStyle='#fff';c.lineWidth=7;c.lineJoin='round';c.strokeText(s,x,y)}c.fillStyle=o.c||INK;c.fillText(s,x,y);
  const w=c.measureText(s).width,x0=x-(o.al=='center'?w/2:o.al=='right'?w:0),m=c.getTransform(),P=[[x0,y-sz*.68],[x0+w,y-sz*.68],[x0,y+sz*.18],[x0+w,y+sz*.18]].map(p=>[m.a*p[0]+m.c*p[1]+m.e,m.b*p[0]+m.d*p[1]+m.f]);
  if(s.trim()&&c.globalAlpha>.05)window.__textes.push({s,sz:sz*Math.hypot(m.a,m.b),x0:Math.min(...P.map(p=>p[0])),x1:Math.max(...P.map(p=>p[0])),y0:Math.min(...P.map(p=>p[1])),y1:Math.max(...P.map(p=>p[1]))});return w;}
// Suite de morceaux [texte, couleur, options] sur une ligne.
function suite(a,x,y,sz){for(const[s,col,o]of a)x+=txt(s,x,y,sz,{c:col||INK,...(o||{})});return x}
function boite(x,y,w,h,r=0,fond=null,trait=INK,ep=3){c.beginPath();c.roundRect(x,y,w,h,r);if(fond){c.fillStyle=fond;c.fill()}if(trait){c.strokeStyle=trait;c.lineWidth=ep;c.stroke()}}
function ligne(x1,y1,x2,y2,col=INK,ep=3,tirets=[]){c.beginPath();c.setLineDash(tirets);c.moveTo(x1,y1);c.lineTo(x2,y2);c.strokeStyle=col;c.lineWidth=ep;c.stroke();c.setLineDash([])}
function forme(pts,fond=null,trait=INK,ep=3,ferme=true){c.beginPath();pts.forEach((p,i)=>c[i?'lineTo':'moveTo'](p[0],p[1]));if(ferme)c.closePath();if(fond){c.fillStyle=fond;c.fill()}if(trait){c.strokeStyle=trait;c.lineWidth=ep;c.lineJoin='round';c.stroke()}}
function chemin(svg,fond=null,trait=INK,ep=3){const p=new Path2D(svg);if(fond){c.fillStyle=fond;c.fill(p)}if(trait){c.strokeStyle=trait;c.lineWidth=ep;c.lineJoin='round';c.stroke(p)}}
function disque(x,y,r,fond=null,trait=INK,ep=3){c.beginPath();c.arc(x,y,r,0,7);if(fond){c.fillStyle=fond;c.fill()}if(trait){c.strokeStyle=trait;c.lineWidth=ep;c.stroke()}}
// Flèche de longueur `long` (signée) dans la direction `ang` (radians, 0 = droite, PI/2 = bas).
function fleche(x,y,long,ang=Math.PI/2,col=RED,ep=7){if(Math.abs(long)<3)return;if(long<0){long=-long;ang+=Math.PI}c.save();c.translate(x,y);c.rotate(ang);const t=Math.min(20,long*.6);ligne(0,0,long-t*.6,0,col,ep);forme([[long,0],[long-t,-t*.6],[long-t,t*.6]],col,null);c.restore()}
function hachures(x,y,w,h){c.save();c.beginPath();c.rect(x,y,w,h);c.fillStyle='#d9dce1';c.fill();c.clip();for(let k=-h;k<w;k+=9)ligne(x+k,y+h,x+k+h,y,'#9aa0aa',1.2);c.restore();c.strokeStyle=INK;c.lineWidth=2.5;c.strokeRect(x,y,w,h)}
// Roue à rayons (poulie, roue, volant) tournée de `ang`.
function roue(x,y,r,ang,actif=false){disque(x,y,r,'#d3d7dd',INK,4);disque(x,y,r*.8,'#eef0f3',INK,2);
  for(let k=0;k<5;k++){const a=ang+k*Math.PI*2/5;ligne(x+Math.cos(a)*r*.2,y+Math.sin(a)*r*.2,x+Math.cos(a)*r*.78,y+Math.sin(a)*r*.78,'#7b828d',r*.12)}disque(x,y,r*.27,actif?VIF:'#8a909a')}
const HABITS=['#d9694a','#3f7d63','#e0a93b','#5579c6','#8a5aa8','#c94f6d','#4d98a8','#7a6a58'],PEAUX=['#f0c9a4','#8d5a3b','#e3b088','#c98d62'];
// Personnage : pieds en (x,y), 78 px de haut à l'échelle 1 ; i = numéro (couleurs), marche = jambes en mouvement selon x.
function personne(x,y,i=0,marche=false,e=1){c.save();c.translate(x,y);c.scale(e,e);const p=marche?Math.sin(x*.09+i)*9:0,b=marche?Math.abs(Math.cos(x*.09+i))*2:0;
  ligne(-3,-27,-3-p,-1,'#2b2f38',8);ligne(3,-27,3+p,-1,'#2b2f38',8);boite(-11,-57-b,22,33,8,HABITS[i%8],INK,2.2);ligne(0,-50-b,p*.8,-31-b,INK,3);
  disque(0,-67-b,9.5,PEAUX[i%4],INK,2.2);c.beginPath();c.arc(0,-69-b,9.5,Math.PI,0);c.fillStyle=['#33261e','#111','#8a5a2b','#4b3020'][(i*3)%4];c.fill();c.restore()}
// Pastille d'état. ton : 'rouge' | 'vert' | 'gris'. Centrée en (x,y).
function pastille(s,x,y,ton='gris'){const[f,b]={rouge:['#ffe5df',RED],vert:['#e0f3ea',VERT],gris:['#eef0f3',GREY]}[ton];c.font=`bold 30px ${POLICE}`;const w=c.measureText(s).width+56;boite(x-w/2,y-29,w,58,29,f,b,2.5);txt(s,x,y+10,30,{al:'center',c:b,b:true})}
// Étiquette avec trait vers l'objet désigné.
function etiquette(s,x,y,xo,yo,al='left'){ligne(x+(al=='left'?-6:al=='right'?6:0),y-8,xo,yo,GREY,2);disque(xo,yo,4,GREY,null);txt(s,x,y,25,{al,halo:true})}
// n points qui bougent dans un rectangle (gaz, liquide). v = vitesse : nombre ENTIER de tours par boucle, pour boucler sans saut.
function particules(x,y,w,h,n,t,T,v=2,col=BLUE,r=3.5){for(let k=0;k<n;k++){const a=2*Math.PI*(alea(k)+(1+k%3)*v*t/T),b=2*Math.PI*(alea(k+500)+(1+(k+1)%3)*v*t/T);disque(x+w*(.5+.46*Math.sin(a)),y+h*(.5+.46*Math.sin(b)),r,col,null)}}
