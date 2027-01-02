# Reel 11 — Pre-tracking (minimal, storytelling edit)
Brief: hook text that holds attention (not captions of the speech), very minimal edit (no b-roll/heavy motion), follow card CTA, subtle analytic bed.
- Source: Drive 1OCTUc32zBUdkoKNZ5GKAw8Pb9G6q9m2E (pre-cut, 66 s) → renders/in.mp4
- Hook lines: build/hooks.json → `node build/make_text.js` (transparent PNGs, top clear space y≈200)
- Bed: `python3 -I ../../tools/analytic_bed.py renders/bed.wav 68 100 7` at 0.22, sidechain-ducked under voice
- Follow card: copy of videos/follow-button-getfitwith with transparent bg + soft shadow, rendered `--format mov`; overlaid at y=-660 (card at top), starts 64.1 s so the tap lands on "follow" (65.3 s); last frame held 1.6 s for the card to finish
- Grade: recipe D. Compose: ffmpeg with build/filter_graph.txt (inputs: in.mp4, txt_00..09.png looped, card.mov, bed.wav), then ../reel-10/build/master.sh (−14 LUFS)
