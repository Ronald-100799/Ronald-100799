# Two reels (20 Dec 2026) — silences and retakes removed, no text/grade
Sources: Drive folder `1dR3j8b2olr7qqSopIz8kkqc2ObLc-OSe` — DJI_…0040 = supplements (14:00 → 1:52), DJI_…0041 = anterior pelvic tilt (14:56 → 1:21).
Method: `tools/split_utterances.py` → turbo transcript → last complete take of each line → kept takes re-checked with large-v3 (+translate) → `tools/cut_video.py` with `r40_spans.json` / `r41_spans.json`. No dropouts found; joins checked by re-transcribing.
- Supplements: mid "save" line U156 joined to the last follow take U168 ("save this video and, if you want to know more about fitness in the new year, follow me").
- Pelvic tilt: the mid-video follow line (U069) is kept; "higher degree" line uses the last take (U098, without the leading "But").
