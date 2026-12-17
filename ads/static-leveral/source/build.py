import json, os
D = os.path.dirname(os.path.abspath(__file__))
IMG = 'img/'
RED = '#E11D2E'

ICON = {
 'glass': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3h18v18H3z"/><path d="M12 12 7 3M12 12l9-3M12 12l-4 9M12 12l9 7M12 12 3 10"/></svg>',
 'cut': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12"/></svg>',
 'pin': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 17v5M9 3h6l-1 7 3 3v2H7v-2l3-3z"/></svg>',
 'bolt': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2 3 14h9l-1 8 10-12h-9z"/></svg>',
 'truck': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 3h15v13H1zM16 8h4l3 3v5h-7z"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/></svg>',
}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@500;700;800;900&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:%(H)dpx;overflow:hidden;font-family:Heebo;direction:rtl;color:#fff;background:#121417}
.bg{position:absolute;inset:0;background-size:cover;background-position:%(pos)s}
.shade{position:absolute;inset:0}
.wrap{position:absolute;left:64px;right:64px;top:%(wtop)dpx;bottom:%(bot)dpx;display:flex;flex-direction:column}
.kick{align-self:flex-start;background:%(red)s;color:#fff;font-weight:800;font-size:34px;padding:8px 22px;border-radius:12px;margin-bottom:26px}
h1{font-weight:900;font-size:%(h1)dpx;line-height:1.08;letter-spacing:-1px;text-shadow:0 4px 24px rgba(0,0,0,.45)}
h1 em{font-style:normal;color:%(red)s}
h1 .w{color:#fff;background:%(red)s;padding:0 14px;border-radius:12px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.sub{font-weight:700;font-size:40px;line-height:1.3;margin-top:24px;max-width:900px;text-shadow:0 2px 14px rgba(0,0,0,.6);color:#F2F3F5}
.grow{flex:1}
.bar{display:flex;align-items:center;justify-content:space-between;gap:24px}
.logo{height:52px}
.cta{background:%(red)s;color:#fff;font-weight:900;font-size:40px;padding:20px 40px;border-radius:18px;box-shadow:0 10px 30px rgba(225,29,46,.45);white-space:nowrap}
.price{font-weight:800;font-size:34px;color:#fff;background:rgba(18,20,23,.78);padding:14px 24px;border-radius:16px;border:2px solid rgba(255,255,255,.18)}
.feat{display:flex;flex-direction:column;gap:22px;margin-top:34px}
.f{display:flex;align-items:center;gap:22px;font-weight:800;font-size:42px;line-height:1.15}
.f i{flex:none;width:84px;height:84px;border-radius:22px;background:%(red)s;display:grid;place-items:center;color:#fff}
.f i svg{width:48px;height:48px}
.f small{display:block;font-weight:600;font-size:30px;color:#C9CDD3;margin-top:4px}
.dark .f small{color:#C9CDD3}
.light{color:#121417}
.light h1{text-shadow:none}
.light .sub{text-shadow:none;color:#3A3F47}
.light .f small{color:#5A616B}
.tiers{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:34px}
.t{background:rgba(255,255,255,.06);border:2px solid rgba(255,255,255,.16);border-radius:24px;padding:22px 26px}
.t.hi{border-color:%(red)s;background:rgba(225,29,46,.14)}
.t b{display:block;font-weight:900;font-size:58px;line-height:1}
.t span{display:block;font-weight:700;font-size:32px;margin-top:8px;color:#E6E8EB}
.t small{display:block;font-weight:600;font-size:27px;color:#AEB4BC;margin-top:4px}
.tag{display:inline-block;background:%(red)s;font-weight:800;font-size:24px;padding:3px 12px;border-radius:8px;margin-top:10px}
.note{display:flex;align-items:center;gap:14px;font-weight:700;font-size:34px;margin-top:26px;color:#E6E8EB}
.note svg{width:40px;height:40px;color:%(red)s}
.prod{position:absolute}
.what{align-self:flex-start;display:inline-block;background:#fff;color:#121417;font-weight:900;font-size:36px;padding:10px 24px;border-radius:14px;margin-bottom:28px;box-shadow:0 8px 24px rgba(0,0,0,.3)}
.light .what{background:#121417;color:#fff}
"""

def f(icon, t, s=''):
    return f'<div class="f"><i>{ICON[icon]}</i><div>{t}{f"<small>{s}</small>" if s else ""}</div></div>'

def bar(price, cta='לפרטים והזמנה', logo='leveral-logo.png'):
    p = f'<div class="price">{price}</div>' if price else ''
    return f'<div class="bar"><div class="cta">{cta} ←</div>{p}</div>'

ADS = {}

# ---------------- Michal ----------------
def cut(fmt, left45, bot45, h45, left916, bot916, h916, rot=-14):
    l, b, h = (left45, bot45, h45) if fmt == '45' else (left916, bot916, h916)
    return f'<img class="prod" src="{IMG}studio_cut.png" style="left:{l}px;bottom:{b}px;height:{h}px;transform:rotate({rot}deg);filter:drop-shadow(0 30px 40px rgba(0,0,0,.65))">'

WHAT = '<div class="what">שובר חלון + חותך חגורות לרכב</div>'

ADS['M1_parents'] = dict(bg='kid_2.jpg', pos={'45':'center 60%','916':'center'},
 shade='linear-gradient(180deg,rgba(10,11,13,.94) 0%,rgba(10,11,13,.6) 45%,rgba(10,11,13,.1) 66%,rgba(10,11,13,.8) 100%)',
 extra=lambda fmt: cut(fmt, 60, 150, 560, 70, 430, 640),
 body=lambda fmt: f'''{WHAT}
<h1>החגורה של הילד<br>נתקעה ברכב.<br><em>מה עושים?</em></h1>
<div class="sub">חותכים אותה בתנועה אחת – עם הכלי שמחכה לכם על הדשבורד.</div>
<div class="grow"></div>{bar('119 ₪ · משלוח חינם')}''')

ADS['M2_home'] = dict(bg='dashday.jpg', pos={'45':'center 70%','916':'center'},
 shade='linear-gradient(180deg,rgba(10,11,13,.92) 0%,rgba(10,11,13,.45) 42%,rgba(10,11,13,0) 60%,rgba(10,11,13,.8) 100%)',
 body=lambda fmt: f'''{WHAT}
<h1>הכלי הקטן<br>שכל הורה <em>צריך<br>ברכב.</em></h1>
<div class="sub">שובר את החלון וחותך את החגורה – כדי שתוכלו להוציא את כולם.</div>
<div class="grow"></div>{bar('2 ב-179 ₪ · משלוח חינם')}''')

ADS['M3_family_car'] = dict(bg=None, light=True,
 shade='linear-gradient(160deg,#FFFFFF 0%,#F1F2F4 60%,#E4E6EA 100%)',
 extra=lambda fmt: f'<img class="prod" src="{IMG}studio_cut.png" style="left:{-10 if fmt=="45" else 0}px;bottom:{110 if fmt=="45" else 400}px;height:{960 if fmt=="45" else 1120}px">',
 body=lambda fmt: f'''<h1 style="color:#121417;font-size:{84 if fmt=="45" else 92}px">3 סיבות שכל<br>רכב משפחתי<br>צריך <em>מנפץ<br>חלונות</em></h1>
<div class="feat" style="max-width:560px">
{f('glass','הדלת לא נפתחת?','שוברים את חלון הצד ויוצאים')}
{f('cut','החגורה נתקעה?','חותכים אותה בתנועה אחת')}
{f('pin','תמיד ליד היד','נצמד לדשבורד, לא בתא הכפפות')}
</div><div class="grow"></div>{bar('119 ₪ · משלוח חינם')}''')

# ---------------- Broad / Noam ----------------
ADS['N1_one_thing'] = dict(bg='wet2.jpg', pos={'45':'center 55%','916':'center'},
 shade='linear-gradient(180deg,rgba(8,12,22,.88) 0%,rgba(8,12,22,.25) 40%,rgba(8,12,22,0) 60%,rgba(8,12,22,.85) 100%)',
 body=lambda fmt: f'''<h1>מנפץ חלונות לרכב.<br><em>בגודל של טוש.</em></h1>
<div class="sub">שובר חלון צד, חותך חגורה ונצמד לדשבורד.<br>עולה פחות ממילוי דלק.</div>
<div class="grow"></div>{bar('119 ₪ · משלוח חינם', 'לפרטים')}''')

ADS['N2_gadget_friend'] = dict(bg='dash.jpg', pos={'45':'center 55%','916':'center'},
 shade='linear-gradient(180deg,rgba(8,10,14,.92) 0%,rgba(8,10,14,.4) 42%,rgba(8,10,14,0) 60%,rgba(8,10,14,.88) 100%)',
 body=lambda fmt: f'''{WHAT}
<h1 style="font-size:{84 if fmt=="45" else 92}px">עזוב עוד מחזיק לטלפון.<br><em>זה הגאדג'ט שבאמת<br>צריך ברכב.</em></h1>
<div class="sub">אחד לך ואחד לחבר – 2 ב-179 ₪.</div>
<div class="grow"></div>{bar('2 ב-179 ₪ · משלוח חינם')}''')

ADS['N3_ready'] = dict(bg='night.jpg', pos={'45':'center 70%','916':'center'},
 shade='linear-gradient(180deg,rgba(8,10,14,.94) 0%,rgba(8,10,14,.5) 42%,rgba(8,10,14,.05) 60%,rgba(8,10,14,.85) 100%)',
 extra=lambda fmt: cut(fmt, 70, 150, 520, 80, 430, 620),
 body=lambda fmt: f'''{WHAT}
<h1>הדלת לא נפתחת.<br><em>איך יוצאים מהרכב?</em></h1>
<div class="sub">לוחצים על החלון – הוא נשבר. חותכים את החגורה – ויוצאים.</div>
<div class="grow"></div>{bar('119 ₪ · משלוח חינם')}''')

# ---------------- Retargeting ----------------
ADS['R1_bundles'] = dict(bg=None, shade='radial-gradient(120% 80% at 20% 30%,#2A1013 0%,#121417 60%)',
 extra=lambda fmt: '' if fmt=="916" else f'<img class="prod" src="{IMG}studio_cut.png" style="left:110px;bottom:-90px;height:500px;transform:rotate(62deg);transform-origin:center;filter:drop-shadow(0 30px 40px rgba(0,0,0,.6))">',
 body=lambda fmt: f'''<div>{WHAT}
<h1>מנפץ חלונות לכל רכב<br>במשפחה – <em>מ-60 ₪<br>ליחידה.</em></h1></div>
<div class="tiers" style="margin-top:{50 if fmt=="45" else 110}px">
<div class="t"><b>119 ₪</b><span>יחידה אחת</span></div>
<div class="t hi"><b>179 ₪</b><span>2 יחידות</span><small>89.5 ₪ ליחידה</small></div>
<div class="t"><b>229 ₪</b><span>3 יחידות</span><small>כ-76 ₪ ליחידה</small></div>
<div class="t"><b>299 ₪</b><span>5 יחידות</span><small>כ-60 ₪ ליחידה</small></div>
</div>
<div class="note">{ICON['truck']} משלוח חינם לכל הארץ</div>
<div class="grow"></div>{bar('', 'לבחירת חבילה')}''')

ADS['R2_how_it_works'] = dict(bg='wet.jpg', pos={'45':'70% center','916':'70% center'},
 shade='linear-gradient(90deg,rgba(10,12,16,0) 0%,rgba(10,12,16,.55) 35%,rgba(10,12,16,.95) 62%)',
 body=lambda fmt: f'''<div style="max-width:660px">
<h1 style="font-size:{82 if fmt=="45" else 90}px">יש לך פטיש חירום בתא הכפפות?<br><em>חגור, לא תגיע אליו.</em></h1>
<div class="feat">
{f('pin','על הדשבורד','ליד היד, גם כשאתה חגור')}
{f('bolt','בלי להניף','קפיץ טעון – לוחצים והחלון נשבר')}
{f('cut','חותך חגורה נסתר','הלהב לא חשוף לידיים')}
</div></div>
<div class="grow"></div>{bar('119 ₪ · משלוח חינם')}''')


FMT = {'45': (1350, 70, 70, 96), '916': (1920, 250, 330, 104)}

def page(name, ad, fmt):
    H, top, bot, h1 = FMT[fmt]
    pos = ad.get('pos', {}).get(fmt, 'center')
    css = CSS % dict(wtop=top+84, H=H, pos=pos, top=top, bot=bot, h1=h1, red=RED)
    bg = f'<div class="bg" style="background-image:url({IMG}{ad["bg"]})"></div>' if ad.get('bg') else ''
    extra = ad['extra'](fmt) if 'extra' in ad else ''
    cls = 'light' if ad.get('light') else 'dark'
    logo = 'leveral-logo.png'
    lg = f'<img src="{IMG}{logo}" style="position:absolute;left:64px;top:{top+6}px;height:46px;{"filter:brightness(0)" if ad.get("light") else "filter:brightness(0) invert(1)"}">'
    return f'''<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><style>{css}</style></head>
<body class="{cls}"><div style="position:absolute;inset:0;overflow:hidden">{bg}<div class="shade" style="background:{ad['shade']}"></div>{extra}</div>{lg}
<div class="wrap">{ad['body'](fmt)}</div></body></html>'''

os.makedirs(f'{D}/html', exist_ok=True)
jobs = []
for n, ad in ADS.items():
    for fmt in FMT:
        p = f'{D}/html/{n}_{fmt}.html'
        open(p, 'w').write(page(n, ad, fmt).replace(f'src="{IMG}', f'src="../{IMG}').replace(f'url({IMG}', f'url(../{IMG}'))
        jobs.append([p, f'{D}/out/{n}_{"4x5" if fmt=="45" else "9x16"}.png', FMT[fmt][0]])
json.dump(jobs, open(f'{D}/jobs.json', 'w'))
print(len(jobs))
