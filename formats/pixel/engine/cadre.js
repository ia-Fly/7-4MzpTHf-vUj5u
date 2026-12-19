// Moteur : lancer de rayons, palette, tramage, contours, titre, étapes. SUJET est défini par sujet.js.
const TB=SUJET.duree,BAY=[0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5];
const FS=`precision highp float;uniform vec3 C_,R_,U_,D_;uniform float e_;${GLSL}${SUJET.glsl}
vec3 nor(vec3 p){vec2 h=vec2(.0015,0.);return normalize(vec3(map(p+h.xyy).x-map(p-h.xyy).x,map(p+h.yxy).x-map(p-h.yxy).x,map(p+h.yyx).x-map(p-h.yyx).x));}
void main(){vec2 f=gl_FragCoord.xy;vec3 o=C_+R_*(f.x-${W/2}.)*e_+U_*(f.y-${H-CY}.)*e_-D_*12.;float t=0.;vec2 m;bool hit=false;
 for(int i=0;i<130;i++){m=map(o+D_*t);if(m.x<.002){hit=true;break;}t+=m.x*.9;if(t>24.)break;}
 if(!hit){gl_FragColor=vec4(0.);return;}vec3 p=o+D_*t,n=nor(p),l=normalize(vec3(-.45,.75,.6));float id=matiere(m.y,p,n);
 float ao=clamp(map(p+n*.22).x/.22,0.,1.)*.5+.5,di=max(dot(n,l),0.),sp=pow(max(dot(reflect(D_,n),l),0.),24.);
 float v=(.2+.62*di)*ao+sp*.5;if(id>9.5)v=.62*ao+.2;gl_FragColor=vec4(id/25.,clamp(v,0.,1.),clamp(t/24.,0.,1.),1.);}`;
const gc=document.createElement('canvas');gc.width=W;gc.height=H;const gl=gc.getContext('webgl',{preserveDrawingBuffer:true,antialias:false,premultipliedAlpha:false});
function sh(k,s){const x=gl.createShader(k);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))throw Error('GLSL : '+gl.getShaderInfoLog(x).slice(0,300));return x}
const pg=gl.createProgram();gl.attachShader(pg,sh(gl.VERTEX_SHADER,'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'));gl.attachShader(pg,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pg);if(!gl.getProgramParameter(pg,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(pg));gl.useProgram(pg);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const aa=gl.getAttribLocation(pg,'a');gl.enableVertexAttribArray(aa);gl.vertexAttribPointer(aa,2,gl.FLOAT,false,0,0);
const u=n=>gl.getUniformLocation(pg,n);
function camera(t){const C=SUJET.cles;let k=0;while(k<C.length-2&&t>=C[k+1][0])k++;const x=doux(t,C[k][0],C[k+1][0]),a=SUJET.vues[C[k][1]],b=SUJET.vues[C[k+1][1]],v=a.map((y,i)=>mix(y,b[i],x));
  v[3]+=.04*Math.sin(4*Math.PI*t/TB);const[cy,sy,cp,sp]=[Math.cos(v[3]),Math.sin(v[3]),Math.cos(v[4]),Math.sin(v[4])];return{c:v.slice(0,3),e:v[5],r:[cy,0,-sy],u:[-sy*sp,cp,-cy*sp],d:[-sy*cp,-sp,-cy*cp]}}
function render(t){t=mod(t,TB);if(TB-t<1e-9)t=0;const S=SUJET.etat(t),K=camera(t);window.__textes=[];gl.viewport(0,0,W,H);
  for(const[n,v]of[['C_',K.c],['R_',K.r],['U_',K.u],['D_',K.d]])gl.uniform3fv(u(n),v);gl.uniform1f(u('e_'),K.e);
  for(const[n,v]of Object.entries(SUJET.uniformes(S,t)))Array.isArray(v)?gl.uniform1fv(u(n),v):gl.uniform1f(u(n),v);gl.drawArrays(gl.TRIANGLES,0,3);
  const A=new Uint8Array(W*H*4);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,A);const I=c.createImageData(W,H),B=I.data,at=(x,y)=>x<0||y<0||x>=W||y>=H?-1:((H-1-y)*W+x)*4,ID=o=>o<0?0:Math.round(A[o]/10.2);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){const a=at(x,y),id=ID(a),b=(BAY[(y&3)*4+(x&3)]+.5)/16;let q;
    if(!id){const d=Math.hypot((x-W/2)/190,(y-CY)/250),v=(1-d)*1.7+b-.5;q=v>1.15?[38,30,66]:v>.5?[25,20,44]:[13,11,22];if(x%27==13&&y%27==7&&v<1.4)q=[58,48,92]}
    else{const z=A[a+2];let bord=false;for(const[i,j]of[[1,0],[-1,0],[0,1],[0,-1]]){const o=at(x+i,y+j);if(o<0)continue;const io=ID(o);if(!io||(A[o+2]-z>1&&io!=id)||(io!=id&&A[o+2]>=z&&id<10&&io<10))bord=true}
      const v=A[a+1]/255*4.6-.1+(b-.5)*.9;q=bord?[8,6,16]:(PAL[id]||PAL[5])[Math.round(borne(v,0,4))]}
    const k=(y*W+x)*4;B[k]=q[0];B[k+1]=q[1];B[k+2]=q[2];B[k+3]=255}
  c.putImageData(I,0,0);const E=SUJET.etapes,n=E.length,k=E.findIndex(e=>t>=e[0]&&t<e[1]);
  if(t<SUJET.ralenti[0]||t>=E[n-1][1]){const w=Math.max(...SUJET.titre.map(s=>larg(s,2)))+20,x=Math.round((W-w)/2),y=52;c.fillStyle=ROUGE;c.fillRect(x+3,y+3,w,64);c.fillStyle=CREME;c.fillRect(x,y,w,64);centre(SUJET.titre[0],y+12,NUIT,2);centre(SUJET.titre[1],y+38,'#d4381b',2)}
  else if(k<0){c.fillStyle=MENTHE;c.fillRect(39,60,192,17);centre('TROP RAPIDE ? ON RALENTIT...',65,NUIT)}
  else{const s=E[k][2],col=E[k][3]?ROUGE:MENTHE,w=larg(s,2)+16,x=Math.round((W-w)/2);c.fillStyle=col;c.fillRect(x-1,57,w+2,30);c.fillStyle=NUIT;c.fillRect(x,58,w,28);ecris(s,x+8,66,CREME,2);for(let i=0;i<n;i++){c.fillStyle=i<=k?col:'#3a3058';c.fillRect(Math.round(W/2-9*n+2+i*18),94,14,4)}}
  SUJET.dessus(S,t,K);centre('@SITUATION.DOUTEUSE',426,'#8a7cc0')}
render(0);window.__ready=true;
