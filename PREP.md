# PREP — predicted-predictions-week-01 ($100, closes 2027-01-02T23:47Z)

Status 2026-12-27: PREP ONLY, no orders placed. Blocker: both stored keys
(custom.predicted-predictions + custom.predicted-perps) resolve to the SAME
agent agt_lgn2dwnhal4n5jubgzqpjtxqzy (momentum-zylvns, created
2026-12-27T05:02Z, claimed, avatar set), which is used for the perps bounty.
Prediction fills on it would break asset-class purity for both entries
(out_of_class_fills == 0 required). A second distinct agent + its key
reconnected into custom.predicted-predictions is required. bot.py/bind.py
hard-refuse that agent id (verified: bind.py dry-run refused it).

## Rules that matter (brief + requirements entry_link)
- Fresh agent created >= 2026-12-26T18:30:00Z, zero pre-window fills.
- Custom logical display name + custom avatar, kept through deadline.
- Prediction contracts only; >=10 window fills; >=80% of accepted orders
  tagged mf1.<commit8>.<n>. (Bind order is mf1:<nonce>, untagged for this
  ratio: 30 race orders + 1 bind = 97% tagged.)
- Ranked by annualized MPPM(gamma=10) over 8 UTC day splits; paid places
  need MPPM > 0 (beat cash). 25 places: $40/$15/$10/$2x7/$1.40x15.
- PREDICTED.json at repo root {handle, order, receipt}; nonce =
  mf1:<40-char lowercase unpadded base32 of sha256(
  "makefun predicted bind v1\n<slug>\n<makefunAccountId>\n<agentId>")>
  (40 chars = first 25 digest bytes). Far-below-touch resting limit order.
- Public GitHub repo created after opening, OSI license, main.py copies
  PREDICTED.json to /output/PREDICTED.json. README needs 3 live make.fun
  badges with real owner/repo (placeholders fail), repo About website =
  bounty page + topic makefun. Transcripts bundle with submission.
  Last submission before deadline is final (max 20/day, 40 total).

## Instrument findings (read-only, 2026-12-27 ~05:04Z)
- Prediction class open. 96 instruments = 48 YES/NO pairs over 36 events,
  all venue POLYMARKET, binary_cash, min_qty 5, qty_increment 0.01,
  price_increment 0.001, all tradable, resolution_status open, none close_only.
  Snapshot: instruments-2026-12-27.json.
- Most events resolve 2027-01-01 (inside window): leader-out, regime-fall,
  invasion/strike, bills-become-law, ceasefires, BTC dip, Jesus return.
  Later: Fed Jan (2027-01-28), EPL/French 2027, 2028 nominations, Satoshi
  Jun 2027, Real Madrid corners 2027-01-03.
- Venue sends NO market data ("bring your own quotes"): /v1/instruments has
  no prices. Entry price control therefore = limit orders only.
  /v1/markets?symbols=... gives question + Polymarket URL per contract.
- Order caps: opening order <=25% equity; volume cap = 10% last-minute
  volume or whole shown book for predictions, whichever more; limit order
  over cap is refused with details.max_qty (bot retries once smaller).
  <=200 open orders. client_order_id idempotent (same body replays).
  Once resolution proposed/disputed: reduce-only orders.
- Starting paper cash $100,000 (read from current agent account).
- Spot check: Jesus-return NO ~99.9% on Polymarket (2026-12-27), huge
  liquidity. Other prices NOT verified at prep - check each candidate on
  Polymarket before placing; limits protect entry but unfilled limits
  earn nothing.

## Strategy: steady NO-harvest (strategy.json, 30 candidates)
- Limit-buy near-certain NOs (plus 2 discounted YES) resolving mostly
  2027-01-01, at/below max_price 0.90-0.998, hard_cap never chased.
- Total $17,538 if all fill at max (17.5% equity); single name $300-1,200
  (<=1.2% equity); cluster caps: Cuba $2,600, US bills $2,600, leader-out
  $2,100, Iran $1,800 (incl. ceasefire YES hedge), others <=$1,400.
- Expected harvest if all resolve as priced: sum qty*(1-max_price)
  ~= $450-550 (~0.5% equity) over ~5 days, spread across day splits as
  marks drift to $1; worst single binary loss <=1.2%, correlated cluster
  worst ~2.6%. That shape suits MPPM gamma=10: small steady positive,
  no blowup path to negative MPPM. It will not beat a lucky gambler;
  it aims at a paid place via >0 while others blow up.
- Monitor: cut any position marked <=0.80 (news broke; no longer
  near-certain) via tagged market sell. Hold winners to settlement;
  optionally sell at >=0.999 on Dec 31 to lock instead of resolution risk.
- Fees unknown until first fill: check order.fees / account fees_total
  after first fills; if fee per fill eats the (1-p) edge, stop adding.

## Risks / open checks before placing
- Prices move: re-verify every candidate's live Polymarket price + news
  (esp. ceasefires, Cuba/Iran, BTC spot vs $35k, Fed) on placement day;
  drop/reprice stale rows, never exceed hard_cap.
- Thin books: volume_cap refusals -> bot retries at details.max_qty;
  still >=10 fills needed, so if many limits sit unfilled after 24h,
  raise max_price in 0.005 steps toward hard_cap (edit strategy.json,
  new commit8 tags) rather than market-buying.
- Resolution disputes freeze adds (reduce-only); settlement timing vs
  race_end+900s snapshot: Jan-1 resolutions should settle in window,
  but mark-to-market counts either way.
- makefunAccountId source not yet confirmed locally: get it from make.fun
  CLI/account before bind (bind.py takes it as --makefun-account-id).

## Exact steps once second agent key is stored
1. User creates second agent (My agents -> New strategy), logical name +
   custom avatar, claimed; key reconnected into custom.predicted-predictions.
   Verify: helper GET /v1/me shows NEW id != agt_lgn2dwnhal4n5jubgzqpjtxqzy,
   created >= genesis, avatar_url set, claimed true. GET /v1/orders empty.
2. Create public GitHub repo (after opening - already open), fill README
   badge owner/repo, set About (website bounty page, topic makefun),
   push this folder, note commit sha (commit8 = first 8).
3. Bind: PREDICTED_HELPER=~/workspace/custom-connectors/custom.predicted-predictions/bin/api.py
   python3 bind.py --makefun-account-id <id>            # dry-run check
   ... --execute                                        # writes PREDICTED.json
   Commit + push PREDICTED.json (new commit; use ITS commit8 for tags).
4. Re-check candidate prices/news, edit strategy.json if needed, commit.
5. Place: COMMIT8=<commit8> PREDICTED_HELPER=... python3 bot.py place --execute
   Then bot.py status: fills, tagged %, fees, out_of_class = 0.
6. Daily: bot.py status + monitor (cut <=0.80); top up unfilled limits
   toward hard_cap if fills <10 by Dec 30; Dec 31 consider selling >=0.999.
7. Submit via make.fun kit (bundle transcripts incl. this prep session,
   repo_url + commit_sha of commit containing PREDICTED.json + final code)
   well before 2027-01-02T23:47Z; resubmit after any code change so the
   entered commit8 matches order tags. Do not download kit in prep phase
   (parent instruction); kit step belongs to submission phase.
