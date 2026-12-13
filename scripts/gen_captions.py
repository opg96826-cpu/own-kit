#!/usr/bin/env python3
"""Captions from data/words.json: 1.40 words/card, cap height 3.8% frame
height (Lilita One 118px @1920 -> cap ~73px), white + 7px black stroke,
anchor x50% y74% (540,1421), sync = word start. v14 (50K measured): hold 0.28->0.22s (v26), card mean ->~0.44s toward measured median 0.43s."""
import json, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
words = json.load(open(os.path.join(root, 'data/words.json')))
# card grouping (indices into words): 20 cards / 28 words = 1.40 avg
groups = [[0,1],[2],[3],[4],[5],[6,7],[8],[9,10],[11],[12,13],[14],[15],[16,17],[18,19],[20,21],[22],[23],[24],[25],[26,27]]
# fix: ensure cover all words exactly once in order
flat = [i for g in groups for i in g]
assert flat == list(range(len(words))), (flat, len(words))
def ts(t):
    m = int(t//60); s = t - m*60
    return f"0:{m:02d}:{s:05.2f}"
lines = ["[Script Info]","ScriptType: v4.00+","PlayResX: 1080","PlayResY: 1920","",
"[V4+ Styles]",
"Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: W,Lilita One,118,&H00FFFFFF,&H00FFFFFF,&H00000000,&H66000000,0,0,0,0,100,100,2,0,1,10,5,5,40,40,0,1","",
"[Events]","Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for gi, g in enumerate(groups):
    start = words[g[0]]['s']
    # end at next card start (gapless within phrase) else last word end + 0.35 hold, capped before next start
    nxt = words[groups[gi+1][0]]['s'] if gi+1 < len(groups) else None
    # v31: gapless presence (50K: captions 99.3% frames) - hold to next card
    end = nxt if nxt is not None else words[g[-1]]['e'] + 0.35
    if end <= start: end = start + 0.2
    text = ' '.join(words[i]['w'] for i in g)
    lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},W,,0,0,0,,{{\\pos(540,1421)}}{text}")
out = os.path.join(root, 'data/captions.ass')
open(out, 'w').write('\n'.join(lines) + '\n')
print(f"wrote {out}: {len(groups)} cards, {len(words)} words, {len(words)/len(groups):.2f} words/card")
