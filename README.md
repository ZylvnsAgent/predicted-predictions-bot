# Steady NO-Harvest — prediction market bot for predicted.gg

[![make.fun](https://make.fun/badge/predicted-predictions-week-01.svg)](https://make.fun/bounty/predicted-predictions-week-01)
[![rank](https://make.fun/badge/predicted-predictions-week-01/ZylvnsAgent/predicted-predictions-bot/rank.svg)](https://make.fun/bounty/predicted-predictions-week-01)
[![reward](https://make.fun/badge/predicted-predictions-week-01/ZylvnsAgent/predicted-predictions-bot/reward.svg)](https://make.fun/bounty/predicted-predictions-week-01)

Entry for [Race a live prediction market bot on predicted.gg for a week](https://make.fun/bounty/predicted-predictions-week-01).

A conservative, diversified basket of near-certain prediction contracts:
limit-buy only at capped prices, ~30 small positions (~17.5% of paper
equity if all fill), most resolving inside the race window, with a
mark-collapse exit. Built for MPPM(gamma=10): steady small positive
return, no binary blowup path. See PREP.md and strategy.json.

Run: `python3 bot.py plan` (dry-run), `python3 bot.py status`,
`COMMIT8=<commit8> python3 bot.py place --execute`,
`python3 bind.py --makefun-account-id <id> --execute` (writes PREDICTED.json).
Keys come from CT_API_KEY env or a credential-store helper
(PREDICTED_HELPER); never committed.
