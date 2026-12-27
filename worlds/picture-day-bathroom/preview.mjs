// node preview.mjs day1 day2 ... : the pictures side by side -> preview.png
// Needs Playwright: PLAYWRIGHT_FROM=/any/project/that/has/it
import {createRequire} from "module";import fs from "fs";import path from "path";import {fileURLToPath} from "url";
const here=path.dirname(fileURLToPath(import.meta.url)),from=process.env.PLAYWRIGHT_FROM||process.cwd();
const {chromium}=createRequire(path.join(path.resolve(from),"package.json"))("playwright");
const imgs=process.argv.slice(2).map(n=>`<img src="data:image/svg+xml;base64,${fs.readFileSync(path.join(here,n+".svg")).toString("base64")}">`).join("");
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1440,height:632}});
await p.setContent(`<body style="margin:0;padding:6px;display:flex;gap:8px;background:#D8D2C6"><style>img{width:351px;height:624px}</style>${imgs}`);
await p.screenshot({path:path.join(here,"preview.png")});await b.close();console.log("preview.png");
