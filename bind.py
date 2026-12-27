"""Bind-by-receipt: write PREDICTED.json for predicted-predictions-week-01.

Nonce (from requirements entry_link):
  mf1:<40-char lowercase unpadded RFC4648 base32 of
       sha256("makefun predicted bind v1\\n<slug>\\n<makefunAccountId>\\n<agentId>")>

Places ONE far-below-touch resting limit buy (5 @ 0.001, min_qty/tick)
with client_order_id = nonce, then writes
  {"handle": ..., "order": {...}, "receipt": {...}}
to PREDICTED.json. Do not cancel the bind order afterwards.

Refuses the blocked perps agent, pre-genesis agents, no-avatar/unclaimed.
Dry-run by default; --execute places the bind order (the only order here).

Usage:
  PREDICTED_HELPER=... python3 bind.py --makefun-account-id <id>          # dry
  PREDICTED_HELPER=... python3 bind.py --makefun-account-id <id> --execute
"""
import argparse, base64, hashlib, json, pathlib
from api_client import call, check_fresh_agent

HERE = pathlib.Path(__file__).parent
STRATEGY = json.loads((HERE / "strategy.json").read_text())
SLUG = STRATEGY["slug"]
BIND_SYMBOL = "WILL_JESUS_CHRIST_RETURN_BEFORE_2027_NO.POLYMARKET"


def bind_nonce(slug, account_id, agent_id):
    digest = hashlib.sha256(
        f"makefun predicted bind v1\n{slug}\n{account_id}\n{agent_id}".encode()
    ).digest()
    # 40 chars = first 25 digest bytes (40*5=200 bits); same as truncating the
    # full unpadded base32 to 40 chars, since base32 blocks align at 25 bytes.
    return "mf1:" + base64.b32encode(digest[:25]).decode().rstrip("=").lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--makefun-account-id", required=True)
    ap.add_argument("--symbol", default=BIND_SYMBOL)
    ap.add_argument("--execute", action="store_true")
    a = ap.parse_args()

    agent = check_fresh_agent(STRATEGY)  # raises on blocked/pre-genesis/no-avatar
    nonce = bind_nonce(SLUG, a.makefun_account_id, agent["id"])
    assert len(nonce) == 4 + 40, nonce
    body = {"client_order_id": nonce, "symbol": a.symbol,
            "asset_class": "prediction", "side": "buy", "qty": "5",
            "type": "limit", "limit_price": "0.001", "time_in_force": "gtc",
            "position_effect": "open"}
    print("agent", agent["id"], agent["handle"], "created", agent["created_at"])
    print("nonce", nonce)
    print("bind order", json.dumps(body))
    if not a.execute:
        print("dry-run only; pass --execute to place bind order + write PREDICTED.json")
        return
    # Idempotency: same client_order_id + same body replays the first receipt.
    r = call("POST", "/v1/orders", body)
    if "order" not in r or "receipt" not in r:
        raise SystemExit(f"bind refused, PREDICTED.json NOT written: {r}")
    if r["order"].get("client_order_id") != nonce or \
            r["receipt"].get("client_order_id") != nonce:
        raise SystemExit(f"receipt nonce mismatch, NOT writing: {r}")
    out = {"handle": agent["handle"], "order": r["order"], "receipt": r["receipt"]}
    (HERE / "PREDICTED.json").write_text(json.dumps(out, indent=2))
    print("wrote PREDICTED.json, order status", r["order"].get("status"))


if __name__ == "__main__":
    main()
