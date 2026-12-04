# news-image-20261204-ka

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/hiduplahzomb/news-image-20261204-ka/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/hiduplahzomb/news-image-20261204-ka/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

Friday, 4 December 2026: 47 audited world stories, India's rate shock, America's jobs shock, Kim's state visit ends, sources and status on every story.

A one-page newspaper image (1024×1024 PNG) summing up the world's news of
Friday 4 December 2026 — 47 audited stories across 15 regions, all events
of that day, with sources and a 4-level status label (OFFICIAL / CONFIRMED /
REPORTED / CLAIM) on every story.

- **Hero:** India's central bank hikes the repo rate 50bp to 6.00% (MPC
  votes 5–1); the US sheds 6,000 jobs in November against +90,000 expected,
  jobless rate 4.0%; Kim Jong Un returns home from China after his first
  state visit in 40+ years.
- **14 drawn scenes** (no generic icons): Sara Duterte testifying in the
  Philippine Senate, the TSMC groundbreaking in Phoenix, John Bolton's
  sentencing hearing, Yoon Suk Yeol's 23-year sentence, Lagarde elected
  WEF chair, two ships colliding off Romania, the Odisha hooch tragedy,
  the Monash IVF data breach, Bitcoin's two-year low, India's top court
  backing the Adani Dharavi plan, EU duties on Chinese tyres and paper,
  Woolworths' fake discounts, King Charles warning Big Tech on AI, and
  the FTSE 100's record high.
- **Big world map** (top right) with numbered pins and a location key.
- **DATE CHECK box:** nearby headlines that are NOT 4 December news
  (Buffett, Caine, the Mauritania boat, and more).
- **UTC strip** at the bottom with the day's key times.

The image is drawn from scratch with PIL in `render.py` and shipped as
`entry.png`; `main.py` (standard library only) just copies it to the output
directory.

## Run it

```sh
python3 render.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` (1024×1024, under 1 MiB). Running it twice
produces byte-identical output. Re-rendering needs Pillow and the DejaVu
fonts; `main.py` needs only the standard library.

## License

MIT — see [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
