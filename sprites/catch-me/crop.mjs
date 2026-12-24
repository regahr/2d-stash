// node crop.mjs svg png : crops each SVG to its drawing and writes a PNG preview. Needs Playwright: PLAYWRIGHT_FROM=/any/project/that/has/it
import {createRequire} from "module";import fs from "fs";import path from "path";
const from=process.env.PLAYWRIGHT_FROM||process.cwd(),{chromium}=createRequire(path.join(path.resolve(from),"package.json"))("playwright");
const [,,I="svg",O="png"]=process.argv;fs.mkdirSync(O,{recursive:true});
const b=await chromium.launch(),names=fs.readdirSync(I).filter(f=>f.endsWith(".svg")).sort(),N=5;
await Promise.all([...Array(N).keys()].map(async w=>{
  const p=await b.newPage({viewport:{width:1200,height:1200}});
  for(let i=w;i<names.length;i+=N){
    const f=path.join(I,names[i]);let s=fs.readFileSync(f,"utf8");
    if(!names[i].startsWith("pool-")){
      await p.setContent(`<body style="margin:0">${s}`);
      const v=await p.evaluate(()=>{const e=document.querySelector("svg"),q=e.getBBox({stroke:true}),r=q.x===undefined?e.getBBox():q,m=20;return [r.x-m,r.y-m,r.width+2*m,r.height+2*m].map(n=>Math.round(n*10)/10).join(" ")});
      s=s.replace(/viewBox="[^"]*"/,`viewBox="${v}"`);fs.writeFileSync(f,s);
    }
    const [,,vw,vh]=s.match(/viewBox="([^"]*)"/)[1].split(" ").map(Number),k=Math.min(3,480/Math.max(vw,vh)),wd=Math.round(vw*k),ht=Math.round(vh*k);
    await p.setViewportSize({width:wd,height:ht});
    await p.setContent(`<body style="margin:0"><style>svg{display:block;width:${wd}px;height:${ht}px}</style>${s}`);
    await p.screenshot({path:path.join(O,names[i].replace(".svg",".png")),omitBackground:true});
  }}));
await b.close();
