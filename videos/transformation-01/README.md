# Transformation reel (26 Dec 2026)
Sources: Drive folder 1dR3j8b2olr7qqSopIz8kkqc2ObLc-OSe → old pics, 2025_before (PXL_20250501 mirror clips), posing v4 (20261226_140945, linked as renders/new_v4.mp4).
Plan in build/edit.json (photos 0.5 s on the beat → shirtless before → May 2025 → black gap → white-flash drop at 8.5 s into Dec 2026 poses). Before = desaturated/cool, after = vivid grade.
Build: node build/make_text.js && python3 -I build/make.py; music = tools/hype_bed.py (original, 120 bpm, drop at 8.5 s); master with oversampled limiter (see chat: master.sh overshoots on this peaky bed).
Trending audio: Instagram/YouTube are blocked here and the songs are licensed only inside Instagram, so renders/transformation-no-music.mp4 is delivered for adding the track in the app (align its drop with the white flash at 8.5 s).
Mass version: tools/mass_bed.py renders/mass.wav 24.85 8.5 150 (original hero-style drums + brass), muxed onto transformation-no-music.mp4 with the oversampled limiter chain. Suggested trending songs to add in Instagram on the no-music copy: Veezha Veera (O.M: Operation Mole), Raavana Mavandaa / Alaakaa Loova (Jana Nayagan) — drop on the white flash at 8.5 s.

## Versions from sample reels (Drive 'Sample reels' s1–s4)
Analysis: s1 172 bpm, drop+strobe 5.27–5.6 s; s2 117.5 bpm, cuts 2.77/4.8 (drop)/6.87/9.87/11.83; s3 no audio (style only); s4 161.5 bpm, fade to black ~5.9 s then gritty B&W.
Plans: build/versions.json; text: node build/make_versions_text.js; build: python3 -I build/make_versions.py → renders/out/<V>.mp4 (+ _silent.mp4). V4 (s3 style) uses s1 audio.
Drive upload to 'Transformation reels' (1bQ_p3Amqup8vImhGKltauqEyKNZStk0A) refused: connector can't add files to that folder.

## Clean versions (v3 of the brief)
No flashy transitions: full poses (hit → hold → release, spans from posing-01), straight cuts snapped forward to the next beat (never shortening a pose; 'hard' flag where the camera is covered right after), sample audio looped by whole bars after the drop (build/beatgrid.json). Mixed angles: shirtless mirror (v4), red gym (v3), gym back wall (v2), wide gym (v1).
Plan: build/clean.json → python3 -I build/make_clean.py plan; node build/make_versions_text.js; python3 -I build/make_clean.py render. Drive copies (_drive, <7.2 MB) are what's in the 'Transformation reels' folder.
