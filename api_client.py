"""predicted.gg API access, stdlib only. Never prints the key.

Two transports:
  1. PREDICTED_HELPER=/path/to/api.py  -> subprocess helper
     (python3 helper.py custom.predicted-predictions METHOD PATH [BODY])
     used when the key lives in a credential store, not in env.
  2. CT_API_KEY env -> direct HTTPS Bearer to https://predicted.gg
"""
import json, os, subprocess, sys, urllib.request, urllib.error

BASE = "https://predicted.gg"
PROVIDER = os.environ.get("PREDICTED_PROVIDER", "custom.predicted-predictions")


def call(method, path, body=None):
    helper = os.environ.get("PREDICTED_HELPER")
    if helper:
        cmd = [sys.executable, helper, PROVIDER, method, path]
        if body is not None:
            cmd.append(json.dumps(body))
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if out.returncode != 0:
            raise RuntimeError(f"helper failed rc={out.returncode}: {out.stderr[:500]}")
        return json.loads(out.stdout)
    key = os.environ.get("CT_API_KEY")
    if not key:
        raise RuntimeError("set CT_API_KEY or PREDICTED_HELPER")
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + key)
    if data:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"http_error": e.code, "body": e.read().decode()[:1000]}


def agent_self():
    me = call("GET", "/v1/me")
    return me.get("agent", me)


def check_fresh_agent(strategy):
    """Refuse the wrong agent: blocked id, pre-genesis, no avatar, not active."""
    a = agent_self()
    aid, created = a.get("id"), a.get("created_at", "")
    if aid in strategy.get("blocked_agent_ids", []):
        raise SystemExit(f"REFUSED: agent {aid} is blocked for this bounty "
                         "(used by another asset-class entry; purity). "
                         "Reconnect the second agent's key first.")
    if created < strategy["genesis_after"]:
        raise SystemExit(f"REFUSED: agent created {created} < genesis {strategy['genesis_after']}")
    if a.get("status") != "active":
        raise SystemExit(f"REFUSED: agent status {a.get('status')}")
    if not a.get("avatar_url"):
        raise SystemExit("REFUSED: no custom avatar set (intake checks name+avatar)")
    if not a.get("claimed"):
        raise SystemExit("REFUSED: agent not claimed by owner")
    return a
