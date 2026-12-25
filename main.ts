// Entry for the make.fun bounty "Make a short post about 1 Prompt Art"
// (slug u-freigeist-make-a-short-post-about-1-prompt-art-a-93729104).
//
// The entry itself is a short native video posted on X about 1 Prompt Art:
// one shared painting that anyone can add to with a single prompt. The video
// (1promptart.mp4 in this repo) was made in the build session with ffmpeg:
// a blank canvas that gains a sun, hills, a tree, stars and a river one
// prompt at a time, which is exactly how the artwork itself grows.
// POST.json names the published post; the house reads that post's public
// counts and ranks entries by views.
//
// This program's only job, per the kit, is to copy POST.json from the
// repository root to /output/POST.json. It validates the URL shape first so
// a placeholder or malformed address fails loudly locally instead of
// silently scoring zero. Outside the grader, MAKEFUN_BOT_DIR and
// MAKEFUN_OUTPUT_DIR stand in for /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

const POST_URL =
  /^https:\/\/(www\.|mobile\.)?(x|twitter)\.com\/([A-Za-z0-9_]{1,15}\/status|i\/web\/status)\/\d+([?#].*)?$/;

const source = join(BOT_DIR, 'POST.json');
let parsed: { url?: unknown };
try {
  parsed = JSON.parse(readFileSync(source, 'utf8'));
} catch (err) {
  console.error(`POST.json could not be read from ${BOT_DIR}: ${(err as Error).message}`);
  process.exit(1);
}

if (typeof parsed.url !== 'string' || !POST_URL.test(parsed.url)) {
  console.error(
    'POST.json must hold {"url": "https://x.com/<handle>/status/<id>"} naming the published post; ' +
      'post 1promptart.mp4 with the text in POST_TEXT.md first, then fill in its address.',
  );
  process.exit(1);
}

mkdirSync(OUTPUT_DIR, { recursive: true });
copyFileSync(source, join(OUTPUT_DIR, 'POST.json'));
