// Pixel art 3D : image de 270x480 agrandie x4. Tout dépend de t seulement : pas de hasard, pas d'horloge, pas de réseau.
const W=270,H=480,CY=250,MENTHE='#5ef5b4',ROUGE='#ff4b2b',NUIT='#0d0b16',CREME='#f5ecd6';
const c=document.getElementById('c').getContext('2d');window.__textes=[];
const borne=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,u)=>a+(b-a)*u,mod=(a,b)=>((a%b)+b)%b;
const doux=(t,a=0,b=1)=>{const x=borne((t-a)/(b-a));return x*x*(3-2*x)};      // passe de 0 à 1 entre les instants a et b
const alea=n=>{const x=Math.sin(n*127.1+311.7)*43758.5453;return x-Math.floor(x)};
const hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
// Matières 1 à 9 : 5 tons chacune. Matière + 10 = même couleur en à-plat sombre, pour une face coupée.
const PAL={1:['#141b2e','#2a3a5c','#48628c','#7d9bc0','#d5e6f2'] /*bleu acier*/,2:['#3a2108','#7a4a12','#b8791f','#e8b33c','#fff0a0'] /*laiton*/,3:['#4a0f12','#93201d','#e0402a','#ff7a4a','#ffd9b8'] /*rouge*/,
  4:['#0c3a33','#15705a','#2bb98a','#5ef5b4','#dcffee'] /*menthe*/,5:['#2a2f38','#59616d','#98a2ae','#d0d8df','#ffffff'] /*chrome*/,6:['#33303f','#6b6680','#a9a5bd','#e2dff0','#ffffff'] /*argent clair*/,
  7:['#2e1a12','#5e3822','#946040','#c48f62','#eccb9c'] /*bois*/,8:['#0c0c12','#1e1f2a','#363846','#5a5d70','#9ea2b8'] /*noir, caoutchouc*/,9:['#23103f','#4a2480','#7d45c4','#b184f0','#ead8ff'] /*violet*/};
for(const k of Object.keys(PAL)){const p=PAL[k]=PAL[k].map(hex),m=(a,b)=>a.map((x,i)=>Math.round((x+b[i])/2));PAL[+k+10]=[p[0],m(p[0],p[1]),p[1],m(p[1],p[2]),p[2]]}
const F={};`A0E11111F111111 B1E11111E11111E C0E11101010110E D1E11111111111E E1F10101E10101F F1F10101E101010 G0E11101711110F H1111111F111111 I0E04040404040E J0702020202120C K11121418141211 L1010101010101F M111B1515111111 N11191513111111 O0E11111111110E P1E11111E101010 Q0E11111115120D R1E11111E141211 S0F10100E01011E T1F040404040404 U1111111111110E V11111111110A04 W11111115151B11 X11110A040A1111 Y11110A04040404 Z1F01020408101F 00E11131519110E 1040C040404040E 20E11010608101F 31E01010E01011E 402060A121F0202 51F101E0101110E 60E10101E11110E 71F010204080808 80E11110E11110E 90E11110F01010E ?0E110102040004 !04040404040004 .00000000000C0C ,00000000000C08 '04040800000000 :000C0C000C0C00 /01020204080810 @0E11171517100F -0000001F000000 +0004041F040400 =00001F001F0000 %19190204081313 °06090600000000`.split(' ').forEach(s=>F[s[0]]=s.slice(1).match(/../g).map(x=>parseInt(x,16)));
F[' ']=[0,0,0,0,0,0,0];
const ACC={'É':['E',2,4],'È':['E',8,4],'Ê':['E',4,10],'À':['A',8,4],'Â':['A',4,10],'Î':['I',4,10],'Ô':['O',4,10],'Ù':['U',8,4],'Û':['U',4,10],'Ç':['C',0,0,4,12]},larg=(s,k=1)=>s.length*6*k-k;
// Texte pixel (majuscules), k = taille 1 ou 2.
function ecris(s,x,y,col=CREME,k=1){c.fillStyle=col;window.__textes.push({s,sz:28*k,x0:x*4,x1:(x+larg(s,k))*4,y0:y*4,y1:(y+7*k)*4});
  [...s].forEach((ch,i)=>{const a=ACC[ch],g=F[a?a[0]:ch],X=x+i*6*k;if(!g)throw Error('caractère absent de la police : '+ch);const L=(b,r)=>{for(let j=0;j<5;j++)if(b>>(4-j)&1)c.fillRect(X+j*k,y+r*k,k,k)};g.forEach(L);if(a){if(a[1])L(a[1],-3),L(a[2],-2);if(a[3])L(a[3],7),L(a[4],8)}})}
const centre=(s,y,col,k=1)=>ecris(s,Math.round((W-larg(s,k))/2),y,col,k);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const projette=(K,p)=>{const q=p.map((x,i)=>x-K.c[i]);return[Math.round(W/2+dot(q,K.r)/K.e),Math.round(CY-dot(q,K.u)/K.e)]};
function trait(a,b,col,ep=1){c.fillStyle=col;const n=Math.max(Math.abs(a[0]-b[0]),Math.abs(a[1]-b[1]),1);for(let i=0;i<=n;i++)c.fillRect(Math.round(mix(a[0],b[0],i/n)),Math.round(mix(a[1],b[1],i/n)),ep,ep)}
// Étiquette à l'écran en (x,y), reliée au point 3D p.
function etiquette(s,x,y,K,p){const[a,b]=projette(K,p),w=larg(s)+8;trait([x+(a<x?0:w-1),y+7],[a,b],MENTHE);c.fillRect(a-2,b-2,5,5);c.fillRect(x,y,w,15);c.fillStyle=NUIT;c.fillRect(x+1,y+1,w-2,13);ecris(s,x+4,y+4)}
// Fonctions GLSL disponibles dans SUJET.glsl (distances signées, repère : x droite, y haut, z vers la caméra).
const GLSL=`float box(vec3 p,vec3 b,float k){vec3 q=abs(p)-b+k;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-k;}
float _c(float r,float h){vec2 d=vec2(r,h);return min(max(d.x,d.y),0.)+length(max(d,0.));}
float cylx(vec3 p,float R,float h){return _c(length(p.yz)-R,abs(p.x)-h);}
float cyly(vec3 p,float R,float a,float b){return _c(length(p.xz)-R,abs(p.y-(a+b)*.5)-(b-a)*.5);}
float cylz(vec3 p,float R,float h){return _c(length(p.xy)-R,abs(p.z)-h);}
float boule(vec3 p,float R){return length(p)-R;}
float capsule(vec3 p,vec3 a,vec3 b,float R){vec3 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.))-R;}
float ressort(vec3 p,float R,float ep,float a,float b,float n){float pas=(b-a)/n,k=clamp(floor((p.y-a)/pas+.5),0.,n);vec2 w=vec2(length(p.xz)-R,p.y-a-k*pas-p.x*.25*pas/R);return(length(w)-ep)*.75;}
vec3 rx(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(p.x,c*p.y+s*p.z,-s*p.y+c*p.z);}
vec3 ry(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(c*p.x-s*p.z,p.y,s*p.x+c*p.z);}
vec3 rz(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(c*p.x+s*p.y,-s*p.x+c*p.y,p.z);}
vec2 mn(vec2 a,float d,float m){return d<a.x?vec2(d,m):a;}
`;
