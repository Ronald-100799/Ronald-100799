# Follow card — @getfitwith_ron

3.5 s card: slides in, tap on Follow at 1.2 s with Ron's own mouse-click sound (`assets/sfx/mouse-click.wav`: press + release trimmed from Mouse_Click.mp3, -5.5 dB, press aligned to the tap), Follow → Following, slides out.
Avatar cropped from Ron's profile screenshot (Dec 2026). Renders (gitignored): green-screen MP4 (no shadow, keys cleanly), transparent MOV (ProRes 4444) and WebM, PNG stickers.

```sh
npx hyperframes@0.8.183 render --quality delivery -o renders/follow-getfitwith_ron-greenscreen.mp4
# transparent: set background #00FF00 → transparent in index.html, then --format mov / --format webm
```
