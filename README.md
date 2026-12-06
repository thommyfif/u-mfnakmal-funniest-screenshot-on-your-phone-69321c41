# Funniest Screenshot On Your Phone

[![make.fun](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![rank](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/thommyfif/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/rank.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![reward](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/thommyfif/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/reward.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)

Entry for the [Funniest Screenshot On Your Phone](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41) bounty on make.fun — one picture that reads as a genuine, unstaged phone screen.

## The shot

A lock screen at 23:47 with the battery at 3%, and a notification stack
that tells the whole story in one glance: a text meant for someone else
reached Mum ("Sweetie, who is Big Dave and why has he just texted me
'thanks for last night'?"), the sender back-pedalling ("wrong number
sorry"), and a job interview starting in 12 minutes. The joke is the
situation, not a caption laid on top.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png` when set) — 768×1024 PNG, ~206 KB, under the 1 MiB / 1024×1024 gate. The program asserts both gates before exiting. It is deterministic (same bytes every run), draws everything fresh with Pillow and the machine's DejaVu fonts, fetches nothing, and chmods only the file it wrote (0644), never any directory.
