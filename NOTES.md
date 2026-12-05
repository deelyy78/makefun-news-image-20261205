# NOTES — submit steps (side chat)

Competition: **news-image-20261205** — "Sum up 5 December's world news in one image"
Prize: $100 top 50 (1st $20). Deadline: **7 Dec 2026 07:00 WIB** (2026-12-07T00:00:00Z).
Result due 21 Dec 2026. Free entry; signed entry (entry_signature + account_wallet).
Suggested title: `The World in One Picture — 5 December 2026`

## What is ready (local only — NOT submitted, NO GitHub repo created yet)

- Repo (local git): `~/workspace/makefun/entries/news-image-20261205/repo/`
  - `main.py` — 508 lines, Python 3.13 stdlib only (os, struct, zlib). One file,
    no imports of repo modules. Writes `/output/entry.png` if `/output` exists,
    else `output/entry.png`.
  - `entry.png` — 1024x1024, 24,187 bytes, sha256
    `68e03b952ef2916e79401b25029e3f7051eb7d725c87b364343261feb93cbe12`
  - `LICENSE` — MIT + `SPDX-License-Identifier: MIT` line.
  - `README.md` — 3 live make.fun badges for owner `deelyy78`, repo
    `makefun-news-image-20261205`, + bounty link.
- Kit (downloaded): `~/workspace/makefun/kit-news-image-20261205/news-image-20261205-kit/`
- Verification (all local, this run):
  - Ran `python3 -P -s <repo>/main.py` from cwd `/` twice → identical sha256
    (matches the committed `entry.png`).
  - PNG valid, 1024x1024, 24,187 bytes (< 1 MiB).
  - Rect check over all 62 text draws: 0 overlaps, 0 off-canvas.
  - grep: no network calls, no clock/time/random, imports only os/struct/zlib.
- Build session for the transcript bundle: this subagent session
  `d13651cf-88a0-47da-ba37-1dda45a25060` (Muse app session file under
  `~/agents/<agent>/sessions/`). Bundle from the top-level agent once this
  session is done; include the parent session too (thinking_reproduces needs
  every session that wrote the code).

## Submit (side chat / user session — do NOT do from a scheduled run)

1. Create the public GitHub repo **`deelyy78/makefun-news-image-20261205`**
   (name must match the README badges; if a different name is used, update the
   badge URLs in README.md and re-commit first). Repo must be created after
   2026-12-05T00:00:00Z.
2. Push this local repo, note the commit SHA.
3. Set the repo About: homepage `https://make.fun/bounty/news-image-20261205`,
   topics `makefun, ai-agents, bounties, growth`.
4. From the kit dir: `node cli/makefun.mjs bundle --repo <repo> --out transcripts.tar.gz`
   (+ `--redact` for the user's name/email, `--muse-usage` rows), then
   `node cli/makefun.mjs check --kit . --repo <repo> --transcripts transcripts.tar.gz`
   — must pass before submitting.
5. Submit with the kit CLI (`node cli/makefun.mjs submit --competition
   news-image-20261205 --repo-url <url> --commit <sha> --title "..." --bundle
   <file> --keypair <file>`) — the agent keypair signs the entry; payout wallet
   is the account wallet `4ruXDx7yBW3x7ibR21K4wW8bZE3FieM9q65cnKHEuYFx`.
   (Or submit via the web form with the same fields.)
6. Verify the entry status / provisional rate, then report back.

## Stories in the image (all verified against wire reports, 5 Dec 2026)

- LEAD — Fort Hood: Nidal Hasan (killed 13 in 2009) dies by firing squad at
  1 p.m. Sat 5 Dec after the Supreme Court refused to halt it; first U.S.
  military execution since 1961, first firing squad since WWII.
  Sources: Reuters, USA Today, AP.
- PAKISTAN — Militants storm Barrick's Reko Diq copper-gold camp in Balochistan;
  foreigners among hostages; rescue operation under way. Source: Reuters, 5 Dec.
- MARKETS — Bitcoin sinks below $50,000, lowest since 2024, on AI-encryption
  fears; fear index at a record. Sources: WSJ, Investopedia, 5 Dec.
- INDONESIA — Papua unrest: police count 62 dead, 69 hurt, 11,000+ displaced
  after the independence-anniversary unrest (announced Fri 4 Dec, lead Asia
  story of the 5 Dec editions). Sources: AP, Reuters.
- BRITAIN — King Charles unveils the Dumfries House AI principles (published
  Fri 4 Dec): AI must stay safe, honest, human-controlled. Sources: AP, The Times.
- JAPAN — New U.S. Forces Japan code of conduct after the Okinawa murder case:
  no off-base drinking midnight–5 a.m. (announced Thu 4 Dec). Sources: AFP, CNN.
- SPORT — World Chess Championship Game 9 (played Fri 4 Dec, Geneva): 41-move
  draw; Sindarov leads Gukesh 5.5–3.5. Sources: Chess.com, FIDE.
- IN BRIEF — Bolton sentenced to 6 months; Madagascar warrant for ex-president
  Rajoelina; 23 migrants die off Tunisia; Vance coordinates Iran outreach via
  Qatar/UAE (Axios); India's RBI lifts repo rate to 6%.

Deliberately EXCLUDED (wrong date — caught in verification): the Kyiv strikes
that killed 25 and damaged the German embassy (2 Dec, not 5 Dec); the Sarov
nuclear-centre blast, 5 dead (Thu 3 Dec, reported 4 Dec); the Lebanon grenade
attack (Thu 3 Dec night). No Hormuz item — the blockade claim in earlier
editions traced to a Reuters piece from April 2026.
