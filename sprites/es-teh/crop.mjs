// node crop.mjs svg png : fits the words, crops each SVG to its drawing and writes a PNG preview.
// Needs Playwright: PLAYWRIGHT_FROM=/any/project/that/has/it
import {createRequire} from "module";import fs from "fs";import path from "path";
const from=process.env.PLAYWRIGHT_FROM||process.cwd(),{chromium}=createRequire(path.join(path.resolve(from),"package.json"))("playwright");
const [,,I="svg",O="png"]=process.argv;fs.mkdirSync(O,{recursive:true});
const b=await chromium.launch(),names=fs.readdirSync(I).filter(f=>f.endsWith(".svg")).sort(),N=5;
await Promise.all([...Array(N).keys()].map(async w=>{
  const p=await b.newPage({viewport:{width:1200,height:1200}});
  for(let i=w;i<names.length;i+=N){
    const f=path.join(I,names[i]);
    await p.setContent(`<body style="margin:0">${fs.readFileSync(f,"utf8")}`);
    let s=await p.evaluate(()=>{const e=document.querySelector("svg");
      const T=[...e.querySelectorAll("text[data-maxw]")],g=new Map();
      for(const t of T){const L=t.getComputedTextLength();if(L)g.set(t.dataset.g,Math.min(g.get(t.dataset.g)??1,t.dataset.maxw/L,1));}
      for(const t of T){const q=g.get(t.dataset.g);if(q<1){const z=+t.getAttribute("font-size")*q;t.setAttribute("font-size",z.toFixed(1));if(t.hasAttribute("stroke-width"))t.setAttribute("stroke-width",(z*.022).toFixed(1));}
        t.removeAttribute("data-maxw");t.removeAttribute("data-g");}
      const r=e.getBBox(),m=24;e.setAttribute("viewBox",[r.x-m,r.y-m,r.width+2*m,r.height+2*m].map(Math.round).join(" "));return e.outerHTML;});
    fs.writeFileSync(f,s+"\n");
    const [,,vw,vh]=s.match(/viewBox="([^"]*)"/)[1].split(" ").map(Number),k=Math.min(3,480/Math.max(vw,vh)),wd=Math.round(vw*k),ht=Math.round(vh*k);
    await p.setViewportSize({width:wd,height:ht});
    await p.setContent(`<body style="margin:0"><style>body>svg{display:block;width:${wd}px;height:${ht}px}</style>${s}`);
    await p.screenshot({path:path.join(O,names[i].replace(".svg",".png")),omitBackground:true});
    await p.setViewportSize({width:1200,height:1200});
  }}));
await b.close();console.log(names.length,"previews");
