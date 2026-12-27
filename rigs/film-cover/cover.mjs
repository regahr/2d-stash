// A vertical film cover: a picture from the film plus one line, safe inside the profile grid's crop.
// node cover.mjs picture.png "The line" [--box top|bottom] [--shift 190] [--out cover.jpg]
// node cover.mjs covers.json        [{"picture":"a.png","line":"...","box":"top","shift":190,"out":"cover-1.jpg"}]
// Needs Playwright: PLAYWRIGHT_FROM=/any/project/that/has/it
import {createRequire} from "module";import fs from "fs";import path from "path";
const from=process.env.PLAYWRIGHT_FROM||process.cwd(),{chromium}=createRequire(path.join(path.resolve(from),"package.json"))("playwright");
const W=1080,H=1920,SAFE=[240,1680];                       // the grid shows the middle 3:4 of a 9:16 cover
const TYPE={".png":"image/png",".jpg":"image/jpeg",".jpeg":"image/jpeg",".svg":"image/svg+xml",".webp":"image/webp"};
const args=process.argv.slice(2);let jobs;
if(args[0]?.endsWith(".json")){
  const dir=path.dirname(args[0]);
  jobs=JSON.parse(fs.readFileSync(args[0],"utf8")).map(j=>({...j,picture:path.resolve(dir,j.picture),out:path.resolve(dir,j.out)}));
}else{
  const [picture,line,...rest]=args,o={picture,line,out:"cover.jpg"};
  for(let i=0;i<rest.length;i+=2)o[rest[i].replace("--","")]=rest[i+1];
  if(!picture||!line){console.error('node cover.mjs picture.png "The line" [--box top|bottom] [--shift 190] [--out cover.jpg]');process.exit(1);}
  jobs=[o];
}
const esc=s=>s.replace(/&/g,"&amp;").replace(/</g,"&lt;");
const b=await chromium.launch(),p=await b.newPage({viewport:{width:W,height:H}});
for(const {picture,line,box="top",shift=0,out} of jobs){
  const dy=+shift,url=`data:${TYPE[path.extname(picture).toLowerCase()]};base64,${fs.readFileSync(picture).toString("base64")}`;
  const where=box==="bottom"?`bottom:${H-SAFE[1]+50}px`:`top:${SAFE[0]+22}px`;
  await p.setContent(`<style>body{margin:0;width:${W}px;height:${H}px;position:relative;overflow:hidden}#f{position:absolute;left:0;top:${dy}px;width:${W}px;height:${H}px;object-fit:cover}
#t{position:absolute;left:60px;right:60px;${where};text-align:center}#t span{display:inline-block;white-space:nowrap;background:#FAF3E3;color:#3B2621;font:700 100px 'Arial Rounded MT Bold','Nunito',system-ui,sans-serif;line-height:1;padding:36px 48px 40px;border-radius:44px;box-shadow:0 10px 0 rgba(40,15,15,.22)}</style><img id="f" src="${url}"><div id="t"><span>${esc(line)}</span></div>`);
  // moving the picture leaves a strip empty: fill it with the colour of the picture's own edge
  const r=await p.evaluate(async ([dy,W])=>{
    const f=document.getElementById("f");await f.decode();
    if(dy){const c=document.createElement("canvas");c.width=1;c.height=1;const x=c.getContext("2d"),h=f.naturalHeight;
      x.drawImage(f,0,dy>0?0:h-8,f.naturalWidth,8,0,0,1,1);const d=x.getImageData(0,0,1,1).data;document.body.style.background=`rgb(${d[0]},${d[1]},${d[2]})`;}
    await document.fonts.ready;
    const s=document.querySelector("span");let z=130;s.style.fontSize=z+"px";while(s.offsetWidth>W-120&&z>40)s.style.fontSize=(z-=2)+"px";
    const q=s.getBoundingClientRect();return {top:q.top,bottom:q.bottom,size:z,width:q.width};},[dy,W]);
  if(r.top<SAFE[0]||r.bottom>SAFE[1]||r.width>W-120)throw new Error(`"${line}" does not fit the safe part: make it shorter`);
  await p.screenshot({path:out,type:"jpeg",quality:94});
  console.log(out,`words ${r.size}px`);
}
await b.close();
