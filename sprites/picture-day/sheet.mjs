// node sheet.mjs : all PNG previews with their names on one sheet -> ../../previews/picture-day.png
// Needs Playwright: PLAYWRIGHT_FROM=/any/project/that/has/it
import {createRequire} from "module";import fs from "fs";import path from "path";import {fileURLToPath} from "url";
const here=path.dirname(fileURLToPath(import.meta.url)),from=process.env.PLAYWRIGHT_FROM||process.cwd();
const {chromium}=createRequire(path.join(path.resolve(from),"package.json"))("playwright");
const names=fs.readdirSync(path.join(here,"png")).filter(f=>f.endsWith(".png")).sort();
const cells=names.map(n=>`<figure><i style="background-image:url(data:image/png;base64,${fs.readFileSync(path.join(here,"png",n)).toString("base64")})"></i><figcaption>${n.slice(0,-4)}</figcaption></figure>`).join("");
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1440,height:600}});
await p.setContent(`<style>body{margin:0;padding:12px;background:#D8D2C6;display:grid;grid-template-columns:repeat(6,1fr);gap:10px;font:13px sans-serif;color:#222}figure{margin:0;text-align:center}i{display:block;height:200px;background:center/contain no-repeat}</style>${cells}`);
await p.screenshot({path:path.join(here,"../../previews/picture-day.png"),fullPage:true});
await b.close();console.log(names.length,"on the sheet");
