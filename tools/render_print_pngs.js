const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
// Renders print-files/*.svg to 300 DPI transparent PNGs (needs Node + Playwright): node tools/render_print_pngs.js [out-dir] [svg-dir]
const src=process.argv[3]||path.join(__dirname,'..','print-files'), out=process.argv[2]||path.join(__dirname,'..','print-files','png');fs.mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch();
for(const f of fs.readdirSync(src).filter(f=>f.endsWith('.svg'))){
  let svg=fs.readFileSync(path.join(src,f),'utf8');
  const vb=svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);const inches=+svg.match(/width="([\d.]+)in"/)[1];
  const W=Math.round(inches*300), H=Math.round(W*vb[2]/vb[1]);
  svg=svg.replace(/width="[^"]+in" height="[^"]+in"/,`width="${W}" height="${H}"`).replaceAll('font-family="Arial Black,Arial"',`font-family="'Archivo Black',Arial"`);
  const p=await b.newPage({viewport:{width:W,height:H}});
  await p.setContent(`<html><head><link href="https://fonts.googleapis.com/css2?family=Archivo+Black&display=block" rel="stylesheet"><style>html,body{margin:0;background:transparent}</style></head><body>${svg}</body></html>`);
  await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);
  await p.screenshot({path:path.join(out,f.replace('.svg','.png')),omitBackground:true,clip:{x:0,y:0,width:W,height:H}});
  await p.close();console.log(f,W,H);}
await b.close();})();
