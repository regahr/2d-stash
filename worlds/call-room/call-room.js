// The video-call room: a hand-drawn bedroom wall behind someone on a call. Canvas 2D, no packages.
// drawCallRoom(ctx, seconds, {wide:false, fan:0}) then draw your character on top.
// Tall is 1080x1920, wide is 1920x1080. fan: 0 faces us, 1 is turned to the side, null leaves it out.
// CC BY 4.0, regahr, 2d-stash.
const INK='#1F2428',PAPER='#F4EFE6',WARM='#E07A4B';
const rnd=n=>{const s=Math.sin(n*127.1+3.7)*43758.5453;return s-Math.floor(s)};
let sid=0;
function path(c,p,closed,j){c.beginPath();const n=p.length,q=p.map((v,i)=>[v[0]+(rnd(sid*31+i*2+j*7)-.5)*5.5,v[1]+(rnd(sid*31+i*2+1+j*7)-.5)*5.5]);const g=i=>closed?q[(i+n)%n]:q[Math.max(0,Math.min(n-1,i))];c.moveTo(q[0][0],q[0][1]);for(let i=0;i<(closed?n:n-1);i++){const a=g(i-1),b=g(i),d=g(i+1),e=g(i+2);c.bezierCurveTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,d[0],d[1])}if(closed)c.closePath()}
function S(c,p,o={}){sid++;const cl=!!o.closed;if(o.fill){path(c,p,cl,0);c.fillStyle=o.fill;c.fill()}if(o.w===0)return;c.strokeStyle=o.col||INK;c.lineJoin=c.lineCap='round';for(let j=0;j<1;j++){path(c,p,cl,j);c.globalAlpha=(o.a||1);c.lineWidth=(o.w||6);c.stroke()}c.globalAlpha=1}
const ell=(x,y,a,b,n=14,r=0)=>[...Array(n)].map((_,i)=>{const u=i/n*2*Math.PI,X=a*Math.cos(u),Y=b*Math.sin(u);return[x+X*Math.cos(r)-Y*Math.sin(r),y+X*Math.sin(r)+Y*Math.cos(r)]});
function wideShelf(c){const o={w:4,a:.42};sid=1200; // wide picture: the shelf moves to the right, with books and a plant
 S(c,[[1130,860],[1310,857],[1500,860]],o);S(c,[[1130,884],[1310,881],[1500,884]],o);[[1160,120],[1200,150],[1246,105],[1290,136]].forEach(([x,h],k)=>S(c,[[x,857],[x,857-h],[x+34,855-h],[x+36,857]],{...o,closed:1,fill:['#CBD9E4','#EFD9AE','#EBC4AE','#CBD9E4'][k]}));
 for(const[a,b]of[[-58,-86],[-24,-124],[20,-120],[58,-80]])S(c,[[1426,800],[1426+a*.4,800+b*.6],[1426+a,800+b]],{w:9,a:.55,col:'#6f8f7a'});S(c,[[1390,857],[1382,798],[1470,798],[1462,857]],{...o,closed:1,fill:'#EBC4AE'});
 S(c,[[-900,1296],[-420,1286],[180,1290],[330,1290]],o);S(c,[[900,1290],[1300,1284],[1700,1294]],o)}
function drawRoom(c,WIDE){c.fillStyle=PAPER;c.fillRect(-900,-300,2900,2600);if(WIDE)wideShelf(c);const o={w:4,a:.42};if(!WIDE){S(c,[[700,560],[900,556],[1100,560]],o);S(c,[[700,584],[900,580],[1100,584]],o);[[735,120],[775,150],[822,105],[868,140],[915,125]].forEach(([x,h])=>S(c,[[x,556],[x,556-h],[x+34,554-h],[x+36,556]],o));}[[70,640],[190,628],[78,770]].forEach(([x,y],i)=>S(c,[[x,y],[x+92,y-6],[x+96,y+88],[x+4,y+92]],{...o,closed:1,fill:['#EFD9AE','#CBD9E4','#EBC4AE'][i]}));if(!WIDE)S(c,[[-40,1290],[180,1270],[330,1290]],o)}
function drawFan(c,t,side){const p={fan:side},f=1-p.fan,x=905,y=900,rx=52+118*f*f*(3-2*f),off=-60*p.fan;S(c,[[x+4,y+165],[x+6,y+420],[x+4,y+720]],{w:12,col:'#A7A59D'});if(p.fan>.25)S(c,ell(x+off-34,y,52*p.fan+8,46),{closed:1,fill:'#fff',w:6});
 sid=250;S(c,ell(x,y,rx,172,20),{closed:1,fill:'#fdfbf5',w:7});for(let k=0;k<3;k++){const a=t*17+k*2.094;S(c,ell(x+Math.cos(a)*rx*.45,y+Math.sin(a)*77,rx*.36,48,10,a*(rx/172)),{closed:1,fill:WARM,w:0})}c.globalAlpha=.6;for(const r of[.35,.68])S(c,ell(x,y,rx*r,172*r,18),{closed:1,w:3,a:.5});for(let k=0;k<12;k++){const a=k*Math.PI/6;S(c,[[x+Math.cos(a)*rx*.2,y+Math.sin(a)*34],[x+Math.cos(a)*rx,y+Math.sin(a)*172]],{w:2.5,a:.45})}c.globalAlpha=1;S(c,ell(x,y,rx*.2,32,10),{closed:1,fill:'#fff',w:5});}
export function placeCallRoom(c,wide=false){if(wide){c.translate(960-560*.9,1080-1650*.9);c.scale(.9,.9)}else c.translate(0,90)} // the same space your character should use: face about x 500, y 900
export function drawCallRoom(c,t=0,{wide=false,fan=0}={}){c.save();placeCallRoom(c,wide);sid=0;drawRoom(c,wide);if(fan!==null)drawFan(c,t,fan);c.restore()}
