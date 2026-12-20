const {chromium}=require('playwright'); const fs=require('fs');
const out=process.argv[2];
const b64=f=>fs.readFileSync(f).toString('base64');
const LOGO='data:image/png;base64,'+b64('/home/user/Drop-shipping-Empire/brand/leveral-logo.png');
const CSS=`
@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@500;700;800;900&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;font-family:Heebo;direction:rtl;overflow:hidden;color:#fff}
.bg{position:absolute;inset:0;background:
 radial-gradient(ellipse 620px 700px at 50% 36%,rgba(225,29,46,.42) 0%,rgba(225,29,46,.10) 45%,rgba(0,0,0,0) 70%),
 radial-gradient(circle at 50% 40%,#22161a 0%,#121417 62%,#0b0c0e 100%)}
.bg:after{content:'';position:absolute;left:50%;top:36%;width:760px;height:760px;transform:translate(-50%,-50%);border-radius:50%;border:2px solid rgba(255,255,255,.07);box-shadow:0 0 0 70px rgba(255,255,255,.025)}
.logo{position:absolute;top:110px;left:0;right:0;text-align:center}.logo img{width:520px}
.txt{position:absolute;top:1110px;left:0;right:0;text-align:center}
.tag{font-size:92px;font-weight:900;line-height:1.1;letter-spacing:-1px}
.tag span{color:#FF3B4A}
.chips{margin-top:34px;display:flex;justify-content:center;gap:18px;direction:rtl}
.chip{font-size:40px;font-weight:800;padding:12px 28px;border-radius:999px;background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.22)}
.btnw{display:inline-block;padding:14px}
.btn{display:inline-flex;align-items:center;gap:22px;background:linear-gradient(180deg,#F0283A,#C8101F);font-size:66px;font-weight:900;padding:26px 66px;border-radius:999px;box-shadow:0 14px 40px rgba(225,29,46,.55),inset 0 2px 0 rgba(255,255,255,.25)}
.url{position:absolute;top:1575px;left:0;right:0;text-align:center}
.url .u{font-size:50px;font-weight:800;letter-spacing:.5px}
.url .tr{margin-top:14px;font-size:36px;font-weight:600;opacity:.75}
`;
const pages={
 bg:`<div class="bg"></div><div class="logo"><img src="${LOGO}"></div>`,
 txt:`<div class="txt"><div class="tag">רגע לפני <span>שנתקעים.</span></div><div class="chips"><div class="chip">שובר חלון</div><div class="chip">חותך חגורה</div><div class="chip">נצמד לדשבורד</div></div></div>`,
 url:`<div class="url"><div class="u">tryleveral.com</div><div class="tr">משלוח חינם לכל הארץ · תשלום מאובטח</div></div>`,
};
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [k,h] of Object.entries(pages)){
 await p.setContent(`<html><head><style>${CSS}</style></head><body>${h}</body></html>`,{waitUntil:'networkidle'});
 await p.evaluate(()=>document.fonts.ready);
 await p.screenshot({path:`${out}/${k}.png`,omitBackground:true});
}
await p.setContent(`<html><head><style>${CSS} html,body{width:auto;height:auto}</style></head><body><div class="btnw"><div class="btn">לפרטים באתר <span>←</span></div></div></body></html>`,{waitUntil:'networkidle'});
await p.evaluate(()=>document.fonts.ready);
await p.locator('.btnw').screenshot({path:`${out}/cta.png`,omitBackground:true});
await b.close();})();
