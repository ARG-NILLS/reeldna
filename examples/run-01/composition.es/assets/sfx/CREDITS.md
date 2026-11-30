# Sound effects

The run-01 render uses 5 effects from the HyperFrames bundled offline library, sourced from [Pixabay](https://pixabay.com/sound-effects/) under the [Pixabay Content License](https://pixabay.com/service/license-summary/) (allowed inside derivative works such as the rendered video).

The raw `.mp3` files are not committed. To restore them before re-rendering:

```bash
cd examples/run-01/composition.es
for i in "keyboard typing ticks" "heavy impact hit" "glitch digital burst" "riser build up" "fast whoosh transition"; do
  npx hyperframes media-use resolve --type sfx --intent "$i" --project . --local-only
done
cp .media/audio/sfx/sfx_00{1,2,3,4,5}.mp3 assets/sfx/
```

| File | Use |
|---|---|
| sfx_001.mp3 | typing ticks under every typed line |
| sfx_002.mp3 | bass impact on each slam |
| sfx_003.mp3 | glitch burst on the RGB-split exits |
| sfx_004.mp3 | 10 s riser cresting on the lockup |
| sfx_005.mp3 | whoosh into the accent flash |
