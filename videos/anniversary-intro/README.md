# Anniversary intro + end card

Intro for the anniversary edit set to "Avalum Naanum" (vocals start ≈ 9.2 s), so the intro runs 0–9.1 s.

- 0.85 s: "A cord of three strands is not quickly broken." — Ecclesiastes 4:12
- 3.35 s: "I have found the one whom my soul loves." — Song of Solomon 3:4
- 5.75 s / 6.75 s: "Thanks for sticking through my imperfections, love." / "Let us grow closer in His divine presence." (fades out by 9.1 s)
- End card (1.5 s, no fade-in): "Blessed 1st year of 'till death do us part'".
- End card, timed version: `make.py card W H 100` → 100 frames at 30 fps (0:56:20 → 1:00:00), appears at once, fades out over the last 0.8 s.

Style: warm candle-glow on near-black, slow seeded gold dust, Cormorant Garamond italic + Great Vibes accent (SIL OFL, `assets/fonts/`); fades with a slight blur-to-sharp only.

```sh
python3 -I build/make.py intro 1080 1920   # or: card 1080 1920 | intro 1920 1080 | card 1920 1080
npx hyperframes@0.8.183 render --quality delivery -o renders/anniversary-intro-9x16.mp4
```
