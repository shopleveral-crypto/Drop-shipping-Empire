// input: JSON list [{file, kind, html}] via argv[2]
const {chromium}=require('playwright'); const fs=require('fs');
const items=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const LOGO='data:image/png;base64,'+fs.readFileSync('/home/user/Drop-shipping-Empire/brand/leveral-logo.png').toString('base64');
const CSS=`
@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@500;700;800;900&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;font-family:Heebo;direction:rtl;overflow:hidden}
.hook{position:absolute;top:290px;left:50px;right:50px;text-align:center;font-weight:900;font-size:88px;line-height:1.18;color:#fff;
 paint-order:stroke fill;-webkit-text-stroke:14px #000;text-shadow:0 6px 18px rgba(0,0,0,.55)}
.hook .r{color:#fff;background:#E11D2E;-webkit-text-stroke:0;padding:0 18px;border-radius:14px;box-decoration-break:clone;-webkit-box-decoration-break:clone;text-shadow:none}
.hook small{display:block;font-size:56px;font-weight:800;margin-top:18px}
.cap{position:absolute;bottom:720px;left:70px;right:70px;text-align:center}
.cap span.b{display:inline-block;background:rgba(18,20,23,.86);color:#fff;font-weight:800;font-size:72px;line-height:1.22;padding:18px 36px;border-radius:26px;border:4px solid #E11D2E}
.cap .r{color:#FF3B4A}
.capt{position:absolute;top:290px;left:60px;right:60px;text-align:center}
.capt span.b{display:inline-block;background:rgba(18,20,23,.9);color:#fff;font-weight:800;font-size:68px;line-height:1.2;padding:16px 34px;border-radius:26px;border:4px solid #E11D2E}
.capt .r{color:#FF3B4A}
.badge{position:absolute;top:120px;right:60px;background:#E11D2E;color:#fff;font-weight:900;font-size:60px;padding:10px 30px;border-radius:20px}
.end{position:absolute;inset:0;background:radial-gradient(circle at 50% 35%,#2a1215 0%,#121417 60%);display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;text-align:center;gap:38px;padding-bottom:380px;padding-top:120px}
.end img{width:760px}
.end .t{font-size:70px;font-weight:900;line-height:1.2}
.end .o{background:#E11D2E;font-size:74px;font-weight:900;padding:22px 50px;border-radius:30px}
.end .s{font-size:56px;font-weight:700;opacity:.9;line-height:1.35}
.end .u{font-size:50px;font-weight:800;border:4px solid #fff;padding:14px 44px;border-radius:999px}
`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const it of items){
  let body=it.html.replaceAll('{LOGO}',LOGO);
  await p.setContent(`<html><head><style>${CSS}</style></head><body>${body}</body></html>`,{waitUntil:'networkidle'});
  await p.evaluate(()=>document.fonts.ready); 
  await p.screenshot({path:it.file,omitBackground:true});
}
await b.close();})();
