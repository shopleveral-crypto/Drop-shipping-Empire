#!/usr/bin/env python3
"""Build the paper trader's overview page from ledger.json.

    python3 paper-trader/page.py            # -> paper-trader/page.html

The daily run publishes page.html to the user's artifact page.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import daily  # noqa: E402

E = html.escape


def main():
    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    ledger = daily.load_ledger(cfg)
    days = ledger["days"]
    start = ledger["start_capital_ils"]
    eq = daily.equity_now(ledger)
    trades = [d for d in days if d.get("ticker")]
    wins = [d for d in trades if d["pnl_ils"] > 0]

    svg_path = os.path.join(HERE, "equity.svg")
    if days:
        daily.svg_chart(ledger, svg_path)
        with open(svg_path, encoding="utf-8") as f:
            svg = '<div dir="ltr">%s</div>' % f.read()
    else:
        svg = '<p class="note">עדיין אין ימי מסחר. ההרצה הראשונה היא ב-%s אחרי הסגירה.</p>' % E(cfg["start_date"])

    rows = ""
    for d in reversed(days):
        if d.get("ticker"):
            cls = "win" if d["pnl_ils"] > 0 else "loss"
            rows += ("<tr><td>{}</td><td><b>{}</b></td><td>${:.2f} · {}</td><td>${:.2f} · {}</td><td>{}</td>"
                     "<td>{:,}</td><td class='{}'>₪{:+,.2f}</td><td>₪{:,.2f}</td></tr>").format(
                E(d["date"]), E(d["ticker"]), d["entry"], E(d["entry_time"]), d["exit"], E(d["exit_time"]),
                E(d["exit_reason"]), d["qty"], cls, d["pnl_ils"], d["equity_ils"])
        else:
            rows += "<tr><td>{}</td><td>—</td><td colspan='4'>{}</td><td>₪0</td><td>₪{:,.2f}</td></tr>".format(
                E(d["date"]), E(d["reason"]), d["equity_ils"])
    log = ("<div class='tw'><table><tr><th>תאריך</th><th>מניה</th><th>כניסה</th><th>יציאה</th><th>סיבה</th>"
           "<th>כמות</th><th>רווח/הפסד</th><th>הון</th></tr>%s</table></div>" % rows) if days else \
        '<p class="note">היומן יתמלא אחרי ההרצה הראשונה.</p>'

    last = ""
    if days:
        p = os.path.join(HERE, "days", days[-1]["date"], "decision.json")
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                dec = json.load(f)
            ev = ""
            for e in dec.get("evaluated") or []:
                ok = e.get("chosen")
                ev += "<tr class='{}'><td>{}</td><td><b>{}</b></td><td>{}</td><td>{}</td></tr>".format(
                    "chosen" if ok else "", E(e["time"]), E(e["ticker"]),
                    "" if e.get("avg_R") is None else e["avg_R"], "✔ נבחרה" if ok else E(e.get("skip", "")))
            broke = [x["ticker"] for x in dec.get("entries") or [] if x.get("entry_status") == "triggered"]
            last = ("<div class='card'><h2>איך נבחרה המניה ב-{}</h2><p class='note'>פרצו את טווח הפתיחה: {}</p>{}</div>").format(
                E(days[-1]["date"]), E(", ".join(broke) or "אף מניה"),
                ("<div class='tw'><table><tr><th>שעת פריצה</th><th>מניה</th><th>ממוצע R</th><th>החלטה</th></tr>%s</table></div>" % ev)
                if ev else "<p class='note'>%s</p>" % E(days[-1].get("reason", "")))

    chips = "".join("<span class='chip'>%s</span>" % E(t) for t in cfg["tickers"])
    steps = [("כניסה", "/trader-entry", "מי פרצה את טווח 15 הדקות הראשונות, ומתי (סגירת נר 5 דק׳ מעל השיא)"),
             ("יציאה", "/trader-exit", "סטופ באמצע טווח הפתיחה, יעד פי 2 מהסיכון, סגירה ב-15:55"),
             ("מכונת הזמן", "/trader-timemachine", "10,000 הדמיות מ-60 הימים האחרונים. נכנסים רק אם ממוצע R חיובי"),
             ("תקציב", "/trader-budget", "כמה מניות: %s%% מהחשבון בסיכון" % cfg["risk_per_trade_pct"]),
             ("סיכונים", "/trader-risk", "PASS או BLOCK לפי המגבלות"),
             ("משחק", "daily.py", "העסקה רצה על הנרות האמיתיים, נרשמת בשקלים, הגרף מתעדכן")]
    st = "".join("<div class='step'><div class='n'>%d</div><div><b>%s</b> <code>%s</code><br><span>%s</span></div></div>"
                 % (i + 1, a, b, c) for i, (a, b, c) in enumerate(steps))
    ret = (eq / start - 1) * 100
    updated = days[-1]["date"] if days else "—"

    page = """<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>מערכת המסחר על נייר</title>
<meta name="claude:search" content="A Hebrew overview of a simulated paper-trading system that picks one day trade a day from a list of stocks. It shows the account balance and return, the daily decision steps, an equity growth chart, a trade log and how the latest day's stock was chosen. Light page with cards and tables, like a trading journal or portfolio dashboard.">
<style>:root{color-scheme:light dark;--bg:light-dark(#f6f7f9,#0f1419);--card:light-dark(#fff,#182029);--line:light-dark(#e5e7eb,#2a3440);--ink:light-dark(#1f2937,#e5e7eb);--mute:light-dark(#6b7280,#9ca3af);--soft:light-dark(#f9fafb,#1f2933)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}*{box-sizing:border-box;min-width:0}
body{font-family:Arial,sans-serif;background:var(--bg);color:var(--ink);margin:0 auto;padding:20px 16px;max-width:1000px;overflow-x:clip}
h1{margin:0 0 4px;font-size:30px}.sub{color:var(--mute);margin-bottom:20px}.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin-bottom:16px}
h2{font-size:17px;margin:0 0 12px}.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}.kpi{background:var(--soft);border-radius:10px;padding:12px}.kpi b{display:block;font-size:21px}
.kpi span{color:var(--mute);font-size:13px}.chip{display:inline-block;background:#eef2ff;color:#3730a3;border-radius:999px;padding:4px 12px;margin:3px;font-weight:bold;font-size:13px}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}.step{display:flex;gap:10px;background:var(--soft);border-radius:10px;padding:10px}.n{flex:none;width:26px;height:26px;border-radius:50%%;background:#2563eb;color:#fff;display:grid;place-items:center;font-weight:bold}
.step span{color:var(--mute);font-size:13px}code{background:var(--soft);padding:1px 6px;border-radius:5px;font-size:12px;direction:ltr;unicode-bidi:embed}.tw{overflow-x:auto}table{width:100%%;border-collapse:collapse;font-size:14px}
th,td{padding:7px 8px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}th{color:var(--mute);font-weight:normal}.win{color:#16a34a;font-weight:bold}.loss{color:#dc2626;font-weight:bold}
tr.chosen td{background:rgba(22,163,74,.12)}.note{color:var(--mute);font-size:13px}svg{width:100%%;height:auto;border-radius:8px}.pos{color:#16a34a}.neg{color:#dc2626}</style></head><body>
<h1>מערכת המסחר על נייר</h1><div class="sub">עסקה אחת ביום לפי סקילי ה-trader · חשבון דמה, בלי ברוקר ובלי כסף אמיתי · עודכן אחרי המסחר של %(updated)s</div>
<div class="card"><div class="kpis"><div class="kpi"><span>הון נוכחי</span><b>₪%(eq)s</b></div><div class="kpi"><span>תשואה מההתחלה</span><b class="%(rc)s">%(ret)s</b></div>
<div class="kpi"><span>עסקאות</span><b>%(nt)d</b><span>רווח ב-%(nw)d · ימי מסחר %(nd)d</span></div><div class="kpi"><span>הון התחלתי</span><b>₪%(start)s</b><span>מ-%(sd)s</span></div></div></div>
<div class="card"><h2>גרף צמיחה</h2>%(svg)s</div>
<div class="card"><h2>יומן עסקאות</h2>%(log)s</div>
%(last)s
<div class="card"><h2>מה קורה כל יום אחרי הסגירה</h2><div class="steps">%(st)s</div>
<p class="note">ריצה אוטומטית בימים א׳–ה׳ ב-16:40 ניו יורק (23:40 בישראל). כל החלטה משתמשת רק במידע שהיה ידוע ברגע הפריצה. אם כמה מניות פורצות באותו נר, נבחרת זו עם ממוצע R הגבוה ביותר; אם אף אחת לא עוברת, אין עסקה. סיכון %(risk)s%% מהחשבון לעסקה.</p>
<p style="margin:12px 0 6px">המניות (%(nk)d):</p>%(chips)s</div>
<p class="note">סימולציה בלבד. תוצאות על נייר לא כוללות החלקה ועמלות, ואינן ייעוץ השקעות.</p>
</body></html>""" % {
        "updated": E(updated), "eq": "{:,.2f}".format(eq), "rc": "pos" if ret > 0 else ("neg" if ret < 0 else ""),
        "ret": "{:+.2f}%".format(ret), "nt": len(trades), "nw": len(wins), "nd": len(days),
        "start": "{:,.0f}".format(start), "sd": E(cfg["start_date"]), "svg": svg, "log": log, "last": last,
        "st": st, "risk": cfg["risk_per_trade_pct"], "nk": len(cfg["tickers"]), "chips": chips}
    out = os.path.join(HERE, "page.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print("Wrote %s" % out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
