// node preview.mjs : out/stills.json side by side -> preview.png. Needs Playwright: PLAYWRIGHT_FROM=/any/project/that/has/it
import {createRequire} from "module";import fs from "fs";import path from "path";import {fileURLToPath} from "url";
const here=path.dirname(fileURLToPath(import.meta.url)),from=process.env.PLAYWRIGHT_FROM||process.cwd();
const {chromium}=createRequire(path.join(path.resolve(from),"package.json"))("playwright");
const svgs=JSON.parse(fs.readFileSync(path.join(here,"out/stills.json")));
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1440,height:506}});
await p.setContent(`<body style="margin:0;padding:6px;display:flex;gap:8px;background:#D8D2C6"><style>svg{width:279px;height:494px;flex:none}</style>${svgs.join("")}`);
await p.screenshot({path:path.join(here,"preview.png")});await b.close();console.log("preview.png");
