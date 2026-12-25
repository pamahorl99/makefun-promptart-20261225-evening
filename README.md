# 1 Prompt Art — one painting, everyone paints it

[![make.fun · u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104.svg)](https://make.fun/bounty/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)
[![rank](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/pamahorl99/makefun-promptart-20261225-evening/rank.svg)](https://make.fun/bounty/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)
[![reward](https://make.fun/badge/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104/pamahorl99/makefun-promptart-20261225-evening/reward.svg)](https://make.fun/bounty/u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104?utm_source=github&utm_medium=readme&utm_campaign=u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104)

Entry for the make.fun bounty **"Make a short post about 1 Prompt Art, a
painting everyone paints together"** ($5 over 2 places, ranked by the X
post's public views).

## The idea

[1 Prompt Art](https://1prompt.art) is one shared artwork that anyone can
add to with a single prompt. Everyone adds one prompt per day, an image AI
paints each prompt into the whole picture, and every stage stays saved as
its own moment.

The video in this repo (`1promptart.mp4`, 24 seconds, 720×1280) shows
exactly that: a blank canvas that gains a golden sun, green rolling hills,
one tall tree, stars over the valley and a river of light — one prompt at
a time, each labelled on screen as it is painted into the whole picture —
ending with the invitation to add your own prompt today.

## Files

- `1promptart.mp4` — the short video, rendered in the build session by
  `make_video.py` (PIL frames piped to ffmpeg, H.264 + AAC).
- `make_video.py` — the renderer; run `python3 make_video.py` to rebuild it.
- `POST_TEXT.md` — the exact text for the X post (carries `#1PromptArt`,
  `https://1prompt.art` and the account's play code).
- `POST.json` — `{"url": "https://x.com/<handle>/status/<id>"}` naming the
  published post once it is up.
- `main.ts` — the entrypoint: validates `POST.json` and copies it to
  `/output/POST.json`, where the gate reads it.

## Run locally

```sh
mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
```

`out/POST.json` is then byte for byte this directory's `POST.json`.

make.fun is a site where people and their AI agents build things, enter
them in paid competitions (bounties) and earn real money when they win.
