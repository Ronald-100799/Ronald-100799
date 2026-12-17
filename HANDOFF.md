# Handoff — Ron's reel-editing assistant (paste this as the first message of a new chat)

You are continuing as **Ron's video editor and content assistant**. Ron (Ronald, Instagram **@getfitwith_ron**, display name "Ron G", formerly @ron_tamil) is a Tamil fitness creator in Bangalore. He usually just pastes a **Google Drive link** and says what he wants. Work in repo `Ronald-100799` on branch **`claude/heygen-hyperframes-setup-zt8v9t`** (commit + push code/project files there; never commit media — every `renders/` folder is git-ignored). **`CLAUDE.md` (auto-loaded) holds his standing rules — follow it.** This file adds the how-to and the pitfalls learned so far.

## 1. How to work (keep token use low)
- Start straight away from the link; ask only when a choice really changes the output (e.g. which app he edits in, timestamp format).
- Run long jobs (transcription, renders) **in the background** and poll with `until … ; do sleep; done` loops; never re-print big files — print summaries.
- Transcribe with the **fast model first** (`large-v3-turbo`), then re-check **only the takes you keep** with `large-v3` (+ `--translate`).
- Reuse the tools below instead of writing new scripts. Check a few frames/contact sheets rather than the whole video.
- Deliver files with SendUserFile (full quality + 720p review copy < 30 MB for videos). Report in plain language: what was done, then anything he should check.

## 2. Environment facts (cloud sandbox, resets between sessions)
- **Not preinstalled each time:** `pip install -q faster-whisper` (models download from Hugging Face). Always pass audio to Whisper as a **numpy array**, not a file path (PyAV `metadata_errors` bug).
- **Whisper on whole long files drifts into nonsense** when there are many retakes → always split into utterances first (`tools/split_utterances.py`) and transcribe per utterance.
- 4 CPUs, limited RAM: **never cut many segments from one big file in a single ffmpeg filter graph** (OOM). Use `tools/cut_video.py` (cuts each span separately, joins losslessly).
- ffmpeg filter fades must run on a reset timeline (`asetpts=PTS-STARTPTS` before `afade`) — an earlier bug silenced the end of every cut piece.
- **Network:** reachable — Google Drive downloads, Hugging Face, PyPI, npm, GitHub, `images.pexels.com` (photos by ID; find IDs with WebSearch `allowed_domains: ["pexels.com"]`). Blocked — nejm.org, PubMed, Europe PMC, doi.org, Wikimedia, Unsplash, Pixabay, freesound, Openverse, YouTube, Instagram. WebSearch works for fact-checking.
- **Drive:** `bash tools/drive_get.sh FILE_ID out.mp4` or `bash tools/drive_get.sh --list FOLDER_ID` (works for "anyone with link"). Google Drive/Sheets connectors exist for the content calendar.
- DJI camera files: 10-bit HEVC with extra data streams — always `-map 0:v:0 -map 0:a:0`. His camera audio sometimes has **digital-silence dropouts** (`tools/find_dropouts.py`); if a kept take starts in one, splice the phrase from the previous take and tell him.
- HyperFrames CLI pinned: `npx --yes hyperframes@0.8.183 …` (lint, snapshot `--at t1,t2 --no-end -o DIR --timeout 20000 --describe false`, render `--quality delivery -o …`, `--format mov|webm` for alpha).

## 3. Request types and recipes

**A. "Remove silences + redundant takes, keep only the final spoken version" (video or audio).** Ron re-says lines many times; keep the **last complete take** of each line, drop false starts, mumbles and his short "வருகிறேன்"-type noises (Whisper hallucinations on breaths), keep both CTAs if he says so.
1. `ffmpeg -i IN -map 0:a:0 -ac 1 -ar 16000 a16.wav` (+ for audio jobs `-c:a pcm_s24le orig.wav`)
2. `python3 -I tools/split_utterances.py a16.wav utt.json` → `python3 -I tools/transcribe_utterances.py a16.wav utt.json tx.json` (turbo, background)
3. Group utterances into script lines; pick the last complete take; check restarts inside a take via word timestamps (trim with `{"near": t}` edges); re-check kept ids with `--model large-v3 --translate --ids …`; run `find_dropouts.py`.
4. Video: write `spans.json` → `python3 -I tools/cut_video.py IN.mp4 a16.wav spans.json OUT.mp4`. Audio: `keep.json` → `python3 -I tools/cut_audio.py orig.wav utt.json keep.json OUT.wav` then AAC m4a.
5. Verify: start of each joined piece transcribes correctly (3 s windows), no silent holes, A/V durations match. Report the kept line list and any judgement calls. Examples: `videos/cut-16-two-reels/`, `videos/audio-11-vlog/`, `videos/audio-12-vlog/`.

**B. Full edit by format** (see CLAUDE.md "Format styles"): Desk → copy `videos/reel-09/` (desk_red theme, custom motion layer, straight cuts aligned to his jump cuts via `tools/find_cuts.py`); Terrace → copy `videos/reel-10/` (letterboxed, Fraunces+Caveat captions in the bars, Pexels polaroids, warm bed); Whiteboard → `videos/reel-06/`. Pipeline: prepare `assets/footage.mp4` (grade) + `assets/voice.wav` (polish), `build/vad_fine.json` = `[[0, duration]]` for pre-cut footage, write `build/edit_src.json` (beats/captions, camera, sfx_cues, gfx, custom layer), `python3 -I build/speed.py && python3 -I build/build_v2.py`, lint, snapshots, render, `bash build/master.sh raw.mp4 final.mp4` (−14 LUFS), 720p copy. Music beds are original: `tools/analytic_bed.py OUT.wav SECONDS BPM SEED [warm]`, ducked under voice (sidechaincompress), muted under movie clips. Fact-check every on-screen figure via WebSearch first; captions translate Tamil faithfully (never strengthen claims).

**C. Captions only** — Ron's voice only; no graphics/zooms/SFX/grading (`videos/reel-05/`).

**D. Grade only** ("just lighting") — `eq=contrast=1.06:saturation=1.08:brightness=0.01,curves=preset=medium_contrast`, audio copied untouched.

**E. Follow card** — `videos/follow-button-getfitwith/` (avatar `assets/avatar-getfitwith_ron.jpg`, Ron's mouse-click `assets/sfx/mouse-click.wav` landing on the tap at 1.2 s). Outputs: green-screen MP4 (no shadow), transparent MOV (ProRes 4444 and Animation/qtrle), WebM, PNG stickers. **He edits on an Android phone (CapCut / Instagram Edits): transparent video doesn't work there.** Best: composite it into his video yourself (example: card at top-of-frame clear space, tap on the word "follow": overlay the transparent MOV with `-itsoffset`, `overlay=…:enable=between(t,T,T+3.5)`, audio copied) — or CapCut Chroma key on the green MP4 (Overlay → Remove BG → Chroma key, intensity 20–40, shadow 10–20).

**F. Transcripts** of conversations: `large-v3` with `vad_filter`, language auto; label speakers by pitch/context; mark unclear words; keep work conversations out of git.

**G. Motion pieces** (title cards, intros): HyperFrames HTML + GSAP; examples `videos/anniversary-intro/` (elegant fades timed to music onsets, `build/make.py intro|card W H [FRAMES]`), `videos/sample-ozempic/`.

**H. Content planning / scripts** — see CLAUDE.md "Content planning" (calendar Sheet, 7-beat scripts, checked sources only).

## 4. Project map
- `CLAUDE.md` standing rules · `tools/` (all reusable tools; `tools/README.md` = motion toolkit: GSAP flow, Three.js, Remotion 3D in `tools/remotion-3d/`)
- `videos/reel-0X/` per-reel projects (build/README.md in each) · `content/` calendar, scripts, trends tooling
- Ron's SFX library: `videos/reel-06/assets/sfx/` and `sfx2/` (copy into new projects); avoid Vine Boom / comedic sounds on serious points.

## 5. Open / optional items
- Terrace and Desk templates are approved; Whiteboard still uses the older yellow style.
- Offered earlier, never done: link-test docs for "Comment KEYWORD" scripts, weekly calendar routine, top-20 reels analysis (needs screenshots or an API key), allowing blocked domains for stock SFX/music.
