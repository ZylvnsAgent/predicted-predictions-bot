"""Steady NO-harvest prediction bot for predicted-predictions-week-01.

Design (MPPM gamma=10: steady, small, diversified beats heroic):
  - Limit-buy only, at/below each candidate's max_price in strategy.json.
    No market orders on entry, so entry price is capped even though the
    venue sends no quotes (bring your own / check Polymarket first).
  - ~30 candidates, ~$17.5k of $100k paper equity if every limit fills
    (17.5%); single-name worst loss <=1.2% equity, cluster caps in PREP.md.
  - Most contracts resolve 2027-01-01, inside the race window: the
    discount to $1 is harvested by settlement, not by flipping.
  - Every race order is tagged mf1.<commit8>.<n> (deterministic n per
    candidate) so >=80% tagged share holds even with the 1 bind order.
  - Prediction contracts only. Refuses the blocked (perps) agent,
    pre-genesis agents, and agents without avatar/claim.

Usage:
  python3 bot.py plan                 # dry-run table, no orders (default)
  python3 bot.py status               # account/positions/orders, read-only
  COMMIT8=<8hex> python3 bot.py place --execute
  COMMIT8=<8hex> python3 bot.py monitor --execute   # cut positions marked <=0.80
"""
import argparse, json, math, os, pathlib, subprocess, sys, time
from decimal import Decimal
from api_client import call, check_fresh_agent

HERE = pathlib.Path(__file__).parent
STRATEGY = json.loads((HERE / "strategy.json").read_text())


def commit8():
    c = os.environ.get("COMMIT8", "")
    if len(c) != 8:
        try:
            c = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE,
                               capture_output=True, text=True).stdout.strip()[:8]
        except Exception:
            c = ""
    if len(c) != 8:
        raise SystemExit("set COMMIT8 to the first 8 chars of the entered commit sha")
    return c


def qty_for(cand):
    return max(5, math.floor(cand["notional_usd"] / float(cand["max_price"])))


def plan_rows():
    return [(i + 1, c, qty_for(c)) for i, c in enumerate(STRATEGY["candidates"])]


def cmd_plan(_):
    total = 0
    for n, c, q in plan_rows():
        cost = q * float(c["max_price"]); total += cost
        print(f"{n:2d} buy {q:5d} @ <={c['max_price']}  ${cost:7.0f}  {c['cluster']:16s} {c['symbol']}")
    print(f"total if all fill at max_price: ${total:,.0f} "
          f"({total/1000:.1f}% of $100k starting equity), {len(plan_rows())} orders")


def cmd_status(_):
    a = check_fresh_agent(STRATEGY)
    print("agent", a["id"], a["handle"], a["name"], "created", a["created_at"])
    acct = call("GET", "/v1/account")
    print({k: acct.get(k) for k in ("starting_cash", "cash", "equity", "buying_power",
                                     "realized_pnl", "unrealized_pnl", "fees_total")})
    pos = call("GET", "/v1/positions").get("items", [])
    for p in pos:
        print("pos", p["symbol"], p["qty"], "@", p.get("avg_cost"), "mark", p.get("mark_price"))
    orders = call("GET", "/v1/orders?limit=500").get("items", [])
    tagged = [o for o in orders if o["client_order_id"].startswith("mf1.")]
    print(f"orders {len(orders)} tagged {len(tagged)} "
          f"({100*len(tagged)/max(1,len(orders)):.0f}%) "
          f"filled {sum(1 for o in orders if float(o.get('filled_qty',0))>0)} "
          f"out_of_class {sum(1 for o in orders if o.get('asset_class')!='prediction')}")


def live_instruments():
    d = call("GET", "/v1/instruments?asset_class=prediction&limit=500")
    return {i["symbol"]: i for i in d.get("items", [])}


def place_one(n, cand, qty, price, c8):
    body = {"client_order_id": f"mf1.{c8}.{n}", "symbol": cand["symbol"],  # n>=500 = volume-cap retry
            "asset_class": "prediction", "side": "buy", "qty": str(qty),
            "type": "limit", "limit_price": price, "time_in_force": "gtc",
            "position_effect": "open"}
    return call("POST", "/v1/orders", body)


def cmd_place(args):
    if not args.execute:
        print("dry-run only; pass --execute to place"); return cmd_plan(args)
    check_fresh_agent(STRATEGY)
    c8, inst = commit8(), live_instruments()
    existing = {o["client_order_id"] for o in
                call("GET", "/v1/orders?limit=500").get("items", [])}
    for n, cand, qty in plan_rows():
        tag = f"mf1.{c8}.{n}"
        if tag in existing:
            print(n, "skip, already placed", tag); continue
        i = inst.get(cand["symbol"])
        if not i or not i.get("tradable") or i.get("close_only") or \
                i.get("resolution_status") != "open":
            print(n, "skip, not tradable/open", cand["symbol"]); continue
        if Decimal(cand["max_price"]) % Decimal(i["price_increment"]):
            print(n, "skip, max_price not a price_increment multiple"); continue
        if Decimal(cand["max_price"]) > Decimal(cand["hard_cap"]):
            print(n, "skip, max_price above hard_cap"); continue
        r = place_one(n, cand, qty, cand["max_price"], c8)
        o = r.get("order", {})
        print(n, cand["symbol"], "->", o.get("status") or r)
        # volume_cap refusal: retry once at the size the venue says passes
        det = (r.get("details") or {})
        if not o and det.get("max_qty") and float(det["max_qty"]) >= 5:
            q2 = int(float(det["max_qty"]))
            r = place_one(500 + n, cand, q2, cand["max_price"], c8)
            print(n, "retry qty", q2, "->", r.get("order", {}).get("status") or r)
        time.sleep(1.1)  # stay clear of per-minute volume-cap accounting
    cmd_status(args)


def cmd_monitor(args):
    """Cut any position whose mark collapsed (<=0.80): news broke against us.
    A near-certain NO marked 0.80 is no longer near-certain; MPPM gamma=10
    punishes riding a binary to zero far more than realising a small loss."""
    check_fresh_agent(STRATEGY)
    c8 = commit8()
    pos = call("GET", "/v1/positions").get("items", [])
    for idx, p in enumerate(pos):
        mark = p.get("mark_price")
        print(p["symbol"], p["qty"], "@", p.get("avg_cost"), "mark", mark)
        if mark and float(mark) <= 0.80 and float(p["qty"]) > 0:
            if not args.execute:
                print("  would market-sell (dry-run)"); continue
            body = {"client_order_id": f"mf1.{c8}.{900+idx}", "symbol": p["symbol"],
                    "asset_class": "prediction", "side": "sell",
                    "qty": str(p["qty"]), "type": "market",
                    "time_in_force": "gtc", "position_effect": "close"}
            print("  cut ->", call("POST", "/v1/orders", body).get("order", {}).get("status"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["plan", "status", "place", "monitor"], nargs="?", default="plan")
    ap.add_argument("--execute", action="store_true")
    a = ap.parse_args()
    {"plan": cmd_plan, "status": cmd_status, "place": cmd_place,
     "monitor": cmd_monitor}[a.cmd](a)
