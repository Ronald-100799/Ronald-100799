# Batch 27 Dec 2026: five reels from 8 raw DJI clips
Drive source: Videos folder `11MR-HtikWNv6G7L4HAT2z4J5HAMhFfG-`; client carousel `1OXlWGrvhaM5RDDvMgmVSTl9rVlXgFTyi`. Output: Drive folder "Edited reels (27 Dec)" `1BLUFPHkR2ytTyvfuXfY_7Mg_qWGyQqfE`.
Brief: cut silences and retakes (last full take of each line), simple hook texts here and there (no running captions), no heavy animation, client photos only where Ron talks about his client (diet + before/after, never the stats slides), still structures for semaglutide and amino acids, follow card on every "follow me", a subtle 1:1 coaching note on "DM READY" (face visible, never the word "paid").

| Reel | Source | Notes |
|---|---|---|
| reel_belly (52 s) | 0051 | 0049 is an earlier attempt at the same script, every line retaken in 0051 → not used. Client photos: foods / before-after / now. |
| reel_results (62 s) | 0043 | "2 weeks, no results" DM; coach line = last take with DM READY. |
| reel_apt (61 s) | 0044 | Anterior pelvic tilt. ("dicky" = Tamil slang for butt; Whisper mistranslates it.) |
| reel_gyno (91 s) | 0042 | Gynecomastia. |
| reel_peptides (2:05) | 0052 | Amino acid + semaglutide cards; two follow asks → two cards. Hooks sit low (Ron framed close). |
| reel_plan (50 s) | 0046 | “Not laziness, a missing plan”. Client diet + before/after on the client line. |
| reel_energy (56 s) | 0048 | Low battery phone / low energy; coaching note on DM READY. |
Skipped: 0047 (no audio track content: silent, −91 dB), 0050 (7 s trial), 0045 (no mic: audio −42 dB, Whisper returns gibberish).

Pipeline (from this folder): `tools/split_utterances.py` → `tools/transcribe_utterances.py` (turbo, then large-v3 --translate on kept takes) → plan `build/reel_*.json` → `python3 -I build/compose.py build/reel_X.json` (cut via `tools/cut_video.py`, graphics via `build/make_gfx.js`, follow card = transparent render of `videos/follow-button-getfitwith`, master `../reel-10/build/master.sh` −14 LUFS, 720p review) → `build/drive_copy.sh` (~7 MB copies for the Drive connector).
Structures: `build/molecules.py` builds each molecule with RDKit and checks the formula (semaglutide C187H291N45O59, confirmed by ChEBI, Merck Index and DrugBank). Client photo crops are cut from carousel slides 1, 2 and 10 (`renders/client/crops`).
