#!/usr/bin/env python3
"""Paper trader: one simulated day trade a day, chosen by the trader-* skills.

Run it after the US close (any time that evening). For the session date it:

1. downloads 60 days of 5-minute Yahoo bars for every ticker in config.json;
2. asks trader-entry, replaying the day, which tickers broke their 15-minute
   opening range and when (first 5-minute close above the range high);
3. walks the triggers in time order. At each trigger it runs trader-exit
   (stop at the range midpoint, target 2R), the Time Machine (10,000 replays
   from bars before the trigger), trader-budget (size: 1% of the account at
   risk) and trader-risk. It takes the first one that passes, preferring the
   best Time Machine average R when several trigger on the same bar.
   Everything it uses was known at that bar's close: nothing from later;
4. plays the bracket order out bar by bar on the real bars: stop, target or
   flat at 15:55. A bar that touches both is counted as the stop;
5. books the result in shekels (USD/ILS that day), updates ledger.json,
   equity.svg and README.md.

Paper money only. Nothing here talks to a broker.

    python3 paper-trader/daily.py                 # today (New York)
    python3 paper-trader/daily.py --date 2026-12-21
    python3 paper-trader/daily.py --date 2026-12-21 --force   # redo a day
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKILLS = os.path.join(ROOT, ".claude", "skills")
LEDGER = os.path.join(HERE, "ledger.json")
DAYS = os.path.join(HERE, "days")
UA = "Mozilla/5.0 (paper-trader)"


def tool(name):
    return os.path.join(SKILLS, name)


def fetch(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def chart(symbol, rng="60d", interval="5m"):
    url = ("https://query2.finance.yahoo.com/v8/finance/chart/%s?range=%s&interval=%s"
           "&includePrePost=false" % (symbol, rng, interval))
    return fetch(url)


def bars_for_day(raw, date):
    """5-minute bars of one session: list of dicts with NY start time."""
    res = json.loads(raw)["chart"]["result"][0]
    q = res["indicators"]["quote"][0]
    out = []
    for i, ts in enumerate(res.get("timestamp") or []):
        t = datetime.fromtimestamp(ts, timezone.utc).astimezone(NY)
        if t.strftime("%Y-%m-%d") != date or t.second:
            continue
        o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
        if None in (o, h, l, c):
            continue
        out.append({"start": t.strftime("%H:%M"), "o": o, "h": h, "l": l, "c": c})
    return out


def usd_ils(date):
    raw = json.loads(fetch("https://query2.finance.yahoo.com/v8/finance/chart/ILS=X?range=1mo&interval=1d"))
    res = raw["chart"]["result"][0]
    best = None
    for ts, c in zip(res["timestamp"], res["indicators"]["quote"][0]["close"]):
        if c is None:
            continue
        d = datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")
        if d <= date:
            best = c
    return round(best or res["meta"]["regularMarketPrice"], 4)


def run(args, cwd):
    p = subprocess.run([sys.executable] + args, cwd=cwd, capture_output=True, text=True, timeout=600)
    return p.returncode, p.stdout, p.stderr


def run_json(args, cwd):
    rc, out, err = run(args + ["--json"], cwd)
    try:
        return rc, json.loads(out)
    except ValueError:
        return rc, {"error": (err or out).strip()[-500:]}


def hm(label):
    """'11:50 AM' -> '11:50' (24h)."""
    return datetime.strptime(label.strip(), "%I:%M %p").strftime("%H:%M")


def add5(hhmm):
    t = datetime.strptime(hhmm, "%H:%M") + timedelta(minutes=5)
    return t.strftime("%H:%M")


def simulate(bars, entry_bar_start, entry, stop, target, flat_by):
    """Play a long bracket out on the bars after the entry bar."""
    after = [b for b in bars if b["start"] > entry_bar_start]
    for b in after:
        if add5(b["start"]) > flat_by:
            break
        hit_stop = b["l"] <= stop
        hit_target = b["h"] >= target
        if hit_stop:  # also when both: the conservative assumption
            px = b["o"] if b["o"] < stop else stop
            return round(px, 2), "stop", add5(b["start"]) if b["o"] >= stop else b["start"]
        if hit_target:
            px = b["o"] if b["o"] > target else target
            return round(px, 2), "target", add5(b["start"]) if b["o"] <= target else b["start"]
        if add5(b["start"]) == flat_by:
            return round(b["c"], 2), "flat by %s" % flat_by, flat_by
    last = [b for b in after if add5(b["start"]) <= flat_by] or [b for b in bars if b["start"] <= entry_bar_start]
    b = last[-1]
    return round(b["c"], 2), "flat by %s" % flat_by, add5(b["start"])


def load_ledger(cfg):
    if os.path.exists(LEDGER):
        with open(LEDGER, encoding="utf-8") as f:
            return json.load(f)
    return {"start_capital_ils": cfg["start_capital_ils"], "start_date": cfg["start_date"], "days": []}


def equity_now(ledger):
    return ledger["days"][-1]["equity_ils"] if ledger["days"] else ledger["start_capital_ils"]


def skill_config(cfg, equity_usd, path):
    risk = round(equity_usd * cfg["risk_per_trade_pct"] / 100.0, 2)
    c = {
        "budget": round(equity_usd, 2),
        "cash_buffer_pct": cfg["cash_buffer_pct"],
        "max_position_pct": cfg["max_position_pct"],
        "max_order_usd": round(equity_usd * cfg["max_position_pct"] / 100.0, 2),
        "min_order_usd": 5,
        "max_loss_per_trade_usd": risk,
        "max_daily_loss_usd": risk,
        "max_trades_per_day": 1,
        "max_orders_per_day": 3,
        "min_reward_risk": cfg["min_reward_risk"],
        "require_stop": True,
        "no_entries_before": cfg["no_entries_before"],
        "no_entries_after": cfg["no_entries_after"],
        "flat_by": cfg["flat_by"],
        "fractional": False,
        "paper": True,
        "blocked": [],
        "allow_options": False,
        "allow_margin": False,
        "allow_short": False,
        "pdt_guard": False,
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(c, f, indent=2)
    return c


def trim_tm(doc):
    mc = dict(doc.get("mc") or {})
    for k in ("bands", "band_paths"):
        mc.pop(k, None)
    hist = doc.get("history") or {}
    if isinstance(hist, dict):
        hist = {k: v for k, v in hist.items() if not isinstance(v, list)}
    return {"mc": mc, "history": hist, "verdict": doc.get("verdict"),
            "verdict_notes": doc.get("verdict_notes"), "warnings": doc.get("warnings")}


def decide(cfg, date, tickers, charts, equity_usd, work, log):
    """Return (trade dict or None, reason, evaluated list)."""
    triggers = []
    for t in tickers:
        if t not in charts:
            continue
        rc, e = run_json([tool("trader-entry/entry.py"), "check", t, "--offline", charts[t],
                          "--now", "%s %s" % (date, cfg["no_entries_after"]),
                          "--config", os.path.join(work, "config.json")], work)
        status = e.get("status")
        trig = e.get("trigger") or {}
        log.append({"ticker": t, "entry_status": status, "trigger": trig or None,
                    "opening_range": e.get("opening_range"), "reason": e.get("reason") or e.get("error")})
        if status == "triggered" and trig:
            triggers.append((hm(trig.get("time") or trig.get("at")), t, e))
    if not triggers:
        return None, "אף מניה ברשימה לא פרצה את טווח הפתיחה היום", []

    evaluated = []
    for when in sorted({w for w, _, _ in triggers}):
        group = []
        now = "%s %s" % (date, when)
        for _, t, e in [x for x in triggers if x[0] == when]:
            d = os.path.join(work, t)
            os.makedirs(d, exist_ok=True)
            ep = os.path.join(d, "entry.json")
            run([tool("trader-entry/entry.py"), "check", t, "--offline", charts[t], "--now", now,
                 "--config", os.path.join(work, "config.json"), "--write", ep], work)
            pp = os.path.join(d, "plan.json")
            rc, plan = run_json([tool("trader-exit/exit.py"), "plan", "--from", ep, "--now", now,
                                 "--stop", cfg["stop_rule"], "--target", cfg["target"],
                                 "--config", os.path.join(work, "config.json"), "--write", pp], work)
            if rc != 0 or "entry" not in plan:
                evaluated.append({"ticker": t, "time": when, "skip": "תוכנית יציאה נדחתה: %s" % plan.get("error", "")[:200]})
                continue
            rc, tm = run_json([tool("trader-timemachine/timemachine.py"), "run", "--plan", pp,
                               "--offline", charts[t], "--now", now,
                               "--seed", str(cfg["timemachine_seed"])], work)
            tm_t = trim_tm(tm)
            tm_t["error"] = tm.get("error")
            with open(os.path.join(d, "timemachine.json"), "w", encoding="utf-8") as f:
                json.dump(tm_t, f, indent=2, ensure_ascii=False)
            avg_r = (tm_t["mc"] or {}).get("avg_R")
            group.append({"ticker": t, "time": when, "plan": plan, "tm": tm_t, "avg_R": avg_r, "dir": d})
        group.sort(key=lambda g: -(g["avg_R"] if g["avg_R"] is not None else -99))
        for g in group:
            info = {"ticker": g["ticker"], "time": when, "avg_R": g["avg_R"],
                    "p_target": g["tm"]["mc"].get("p_target"), "p_stop": g["tm"]["mc"].get("p_stop"),
                    "verdict": g["tm"].get("verdict")}
            if g["avg_R"] is None or g["avg_R"] <= cfg["min_avg_r"]:
                if g["avg_R"] is None:
                    info["skip"] = "מכונת הזמן לא רצה: %s" % (g["tm"].get("error") or "אין נתונים")[:200]
                else:
                    info["skip"] = "מכונת הזמן: ממוצע R של %s, לא מעל %s" % (g["avg_R"], cfg["min_avg_r"])
                evaluated.append(info)
                continue
            op = os.path.join(g["dir"], "orders.json")
            rc, out, err = run([tool("trader-budget/size.py"), "--plan", os.path.join(g["dir"], "plan.json"),
                                "--config", os.path.join(work, "config.json"), "--now", now,
                                "--write", op], work)
            if rc != 0 or not os.path.exists(op):
                info["skip"] = "מנהל התקציב סירב: %s" % ((out or err).strip().splitlines() or [""])[-1]
                evaluated.append(info)
                continue
            vp = os.path.join(g["dir"], "verdicts.json")
            rc, out, err = run([tool("trader-risk/check.py"), "--orders", op,
                                "--config", os.path.join(work, "config.json"), "--now", now,
                                "--today", date, "--state", os.path.join(g["dir"], "state.json"),
                                "--out", vp], work)
            first = (out.strip().splitlines() or [""])[0]
            if rc != 0 or not first.startswith("PASS"):
                info["skip"] = "מנהל הסיכונים חסם: %s" % first
                evaluated.append(info)
                continue
            with open(op, encoding="utf-8") as f:
                order = json.load(f)["orders"][0]
            info["chosen"] = True
            evaluated.append(info)
            return {"ticker": g["ticker"], "time": when, "plan": g["plan"], "order": order,
                    "tm": g["tm"]}, "נבחרה", evaluated
    return None, "היו פריצות, אבל אף אחת לא עברה את מכונת הזמן ואת בדיקת הסיכונים", evaluated


def svg_chart(ledger, path):
    pts = [("start", ledger["start_capital_ils"], None)]
    pts += [(d["date"], d["equity_ils"], d.get("pnl_ils")) for d in ledger["days"]]
    W, H, L, R, T, B = 900, 420, 80, 30, 50, 60
    vals = [p[1] for p in pts]
    lo, hi = min(vals), max(vals)
    pad = max((hi - lo) * 0.15, ledger["start_capital_ils"] * 0.01)
    lo, hi = lo - pad, hi + pad
    n = len(pts)

    def x(i):
        return L + (W - L - R) * (i / (n - 1) if n > 1 else 0.5)

    def y(v):
        return T + (H - T - B) * (1 - (v - lo) / (hi - lo))

    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="Arial, sans-serif">' % (W, H),
         '<rect width="100%" height="100%" fill="#ffffff"/>']
    last = vals[-1]
    ret = (last / ledger["start_capital_ils"] - 1) * 100
    s.append('<text x="%d" y="28" font-size="18" font-weight="bold" fill="#1f2937">Paper account (ILS): %s  (%+.2f%%)</text>'
             % (L, "{:,.0f}".format(last), ret))
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        yy = y(v)
        s.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#e5e7eb"/>' % (L, W - R, yy, yy))
        s.append('<text x="%d" y="%.1f" font-size="12" fill="#6b7280" text-anchor="end">%s</text>'
                 % (L - 8, yy + 4, "{:,.0f}".format(v)))
    ys = y(ledger["start_capital_ils"])
    s.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="#9ca3af" stroke-dasharray="5,4"/>' % (L, W - R, ys, ys))
    path_d = " ".join("%s%.1f,%.1f" % ("M" if i == 0 else "L", x(i), y(v)) for i, v in enumerate(vals))
    s.append('<path d="%s" fill="none" stroke="#2563eb" stroke-width="2.5"/>' % path_d)
    for i, (d, v, p) in enumerate(pts):
        col = "#6b7280" if not p else ("#16a34a" if p > 0 else "#dc2626")
        s.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (x(i), y(v), col))
    step = max(1, n // 8)
    for i in range(0, n, step):
        s.append('<text x="%.1f" y="%d" font-size="11" fill="#6b7280" text-anchor="middle">%s</text>'
                 % (x(i), H - B + 20, pts[i][0] if pts[i][0] == "start" else pts[i][0][5:]))
    s.append('<text x="%d" y="%d" font-size="11" fill="#9ca3af">Simulated paper trading, not real money. Not financial advice.</text>'
             % (L, H - 12))
    s.append("</svg>")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(s))


def write_readme(ledger, cfg):
    days = ledger["days"]
    eq = equity_now(ledger)
    trades = [d for d in days if d.get("ticker")]
    wins = [d for d in trades if d["pnl_ils"] > 0]
    lines = [
        "# מסחר על נייר: עסקה אחת ביום",
        "",
        "חשבון דמה, לא כסף אמיתי. כל יום אחרי הסגירה `daily.py` מריץ את סקילי ה-trader על הרשימה,",
        "בוחר עסקה אחת לפי הכללים, ומשחק אותה על הנרות האמיתיים של אותו יום. אין כאן ייעוץ השקעות.",
        "",
        "![גרף צמיחה](equity.svg)",
        "",
        "| | |",
        "| --- | --- |",
        "| הון התחלתי | ₪{:,.0f} |".format(ledger["start_capital_ils"]),
        "| הון נוכחי | ₪{:,.2f} |".format(eq),
        "| תשואה | {:+.2f}% |".format((eq / ledger["start_capital_ils"] - 1) * 100),
        "| ימי מסחר | %d |" % len(days),
        "| עסקאות | %d (רווח ב-%d) |" % (len(trades), len(wins)),
        "| מניות | %s |" % ", ".join(cfg["tickers"]),
        "",
        "## יומן",
        "",
        "| תאריך | מניה | כניסה | יציאה | סיבה | כמות | רווח/הפסד | הון |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for d in reversed(days):
        if d.get("ticker"):
            lines.append("| {date} | {ticker} | ${entry:.2f} ב-{entry_time} | ${exit:.2f} ב-{exit_time} | {exit_reason} | {qty} | ₪{pnl:+,.2f} | ₪{eq:,.2f} |".format(
                pnl=d["pnl_ils"], eq=d["equity_ils"], **d))
        else:
            lines.append("| %s | — | | | %s | | ₪0 | ₪{:,.2f} |".format(d["equity_ils"]) % (d["date"], d["reason"]))
    lines += ["", "פירוט כל יום (מה פרץ, מה מכונת הזמן אמרה, למה נבחרה המניה) בתיקייה `days/`."]
    with open(os.path.join(HERE, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--date", help="session date YYYY-MM-DD (default: today in New York)")
    ap.add_argument("--force", action="store_true", help="redo a day already in the ledger")
    a = ap.parse_args()
    with open(os.path.join(HERE, "config.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    now_ny = datetime.now(NY)
    date = a.date or now_ny.strftime("%Y-%m-%d")
    if date < cfg["start_date"]:
        print("%s is before the start date %s." % (date, cfg["start_date"]))
        return 1
    if date == now_ny.strftime("%Y-%m-%d") and now_ny.strftime("%H:%M") < "16:05":
        print("The session of %s is not over yet (New York %s). Run after 16:05." % (date, now_ny.strftime("%H:%M")))
        return 1
    ledger = load_ledger(cfg)
    if any(d["date"] == date for d in ledger["days"]):
        if not a.force:
            print("%s is already in the ledger (use --force to redo it)." % date)
            return 0
        ledger["days"] = [d for d in ledger["days"] if d["date"] != date]
    if any(d["date"] > date for d in ledger["days"]):
        print("The ledger already has days after %s; refusing to insert out of order." % date)
        return 1

    tmp = tempfile.mkdtemp(prefix="paper-")
    charts = {}
    for t in cfg["tickers"]:
        try:
            raw = chart(t)
            p = os.path.join(tmp, "%s.json" % t)
            with open(p, "wb") as f:
                f.write(raw)
            if bars_for_day(raw, date):
                charts[t] = p
        except Exception as e:  # noqa: BLE001
            print("  %s: no chart (%s)" % (t, e))
        time.sleep(0.3)
    if not charts:
        print("No bars for %s: the market was closed (weekend or holiday) or Yahoo has no data." % date)
        shutil.rmtree(tmp, ignore_errors=True)
        return 0

    rate = usd_ils(date)
    eq_ils = equity_now(ledger)
    eq_usd = eq_ils / rate
    work = os.path.join(DAYS, date)
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work)
    skill_config(cfg, eq_usd, os.path.join(work, "config.json"))

    log = []
    trade, reason, evaluated = decide(cfg, date, cfg["tickers"], charts, eq_usd, work, log)
    day = {"date": date, "usd_ils": rate, "equity_start_ils": round(eq_ils, 2)}
    if trade:
        o, plan = trade["order"], trade["plan"]
        qty = int(float(o["qty"]))
        entry, stop, target = plan["entry"], plan["stop"], plan["target"]
        entry_start = (datetime.strptime(hm(plan["entry_time"]), "%H:%M") - timedelta(minutes=5)).strftime("%H:%M")
        with open(charts[trade["ticker"]], "rb") as f:
            bars = bars_for_day(f.read(), date)
        exit_px, why, exit_time = simulate(bars, entry_start, entry, stop, target, plan.get("flat_by", cfg["flat_by"]))
        pnl_usd = round((exit_px - entry) * qty, 2)
        pnl_ils = round(pnl_usd * rate, 2)
        heb = {"stop": "סטופ", "target": "יעד"}.get(why, "סגירה ב-" + cfg["flat_by"])
        day.update({
            "ticker": trade["ticker"], "qty": qty, "entry": entry, "entry_time": trade["time"],
            "stop": stop, "target": target, "exit": exit_px, "exit_time": exit_time, "exit_reason": heb,
            "r_multiple": round((exit_px - entry) / (entry - stop), 2),
            "pnl_usd": pnl_usd, "pnl_ils": pnl_ils,
            "tm_avg_R": trade["tm"]["mc"].get("avg_R"), "tm_p_target": trade["tm"]["mc"].get("p_target"),
            "tm_p_stop": trade["tm"]["mc"].get("p_stop"),
            "reason": "הפריצה הראשונה ברשימה שעברה את מכונת הזמן ואת בדיקת הסיכונים",
        })
        eq_ils = round(eq_ils + pnl_ils, 2)
    else:
        day.update({"ticker": None, "reason": reason, "pnl_usd": 0.0, "pnl_ils": 0.0})
    day["equity_ils"] = round(eq_ils, 2)
    ledger["days"].append(day)
    ledger["days"].sort(key=lambda d: d["date"])

    with open(os.path.join(work, "decision.json"), "w", encoding="utf-8") as f:
        json.dump({"day": day, "entries": log, "evaluated": evaluated}, f, indent=2, ensure_ascii=False)
    with open(LEDGER, "w", encoding="utf-8") as f:
        json.dump(ledger, f, indent=2, ensure_ascii=False)
    svg_chart(ledger, os.path.join(HERE, "equity.svg"))
    write_readme(ledger, cfg)
    shutil.rmtree(tmp, ignore_errors=True)

    trig = [l for l in log if l["entry_status"] == "triggered"]
    print("%s  USD/ILS %.4f  %d of %d tickers had bars, %d broke their opening range."
          % (date, rate, len(charts), len(cfg["tickers"]), len(trig)))
    for ev in evaluated:
        print("  %s %s avg R %s -> %s" % (ev["time"], ev["ticker"], ev.get("avg_R"),
                                         "CHOSEN" if ev.get("chosen") else ev.get("skip")))
    if day.get("ticker"):
        print("TRADE %s: buy %d at $%.2f (%s), stop $%.2f, target $%.2f -> out at $%.2f %s (%s): %+.2f USD = %+.2f ILS"
              % (day["ticker"], day["qty"], day["entry"], day["entry_time"], day["stop"], day["target"],
                 day["exit"], day["exit_time"], day["exit_reason"], day["pnl_usd"], day["pnl_ils"]))
    else:
        print("NO TRADE: %s" % day["reason"])
    print("Equity: %.2f ILS (start %.0f). Paper money, not financial advice." % (day["equity_ils"], ledger["start_capital_ils"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
