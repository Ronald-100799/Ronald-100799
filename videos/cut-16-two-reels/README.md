# Two reels (Dec 2026) — silences and retakes removed

Sources: Drive folder `1dR3j8b2olr7qqSopIz8kkqc2ObLc-OSe` (DJI_…0036 = reel A, protein; DJI_…0038 = reel B, pre-tracking calories).
Method: utterances split at pauses, each transcribed (large-v3), last complete take of every line kept, straight cuts with 10 ms audio fades. Cut lists: `A_spans.json`, `B_spans.json` (source seconds); tool: `cut15.py` (`python3 -I cut15.py VIDEO WAV16 SPANS OUT`).

- Reel A (9:26 → 1:26): camera audio dropped out (digital silence) at 291.6–294.1, 298.2–300.9, 420.9–426.0 and 467.2–469.5 s. "Don't get me wrong," is taken from the previous take (285.9 s) because the final take's opening fell in a dropout; the fragment "…ungalal achieve panna mudiyadhu naturally" (426 s) lost its start to a dropout and is left out.
- Reel B (9:53 → 1:16): both end CTAs kept (share with a friend + follow; fitness/nutrition/exercise + follow).
