# Sound effects

The trailer uses 6 effects from the HyperFrames bundled library, sourced from [Pixabay](https://pixabay.com/sound-effects/) under the [Pixabay Content License](https://pixabay.com/service/license-summary/) (free commercial use inside derivative works such as this rendered video).

The raw `.mp3` files are **not** committed: the licence does not allow redistributing them on their own. To restore them before rendering:

```bash
cd demo/film-es
for i in "fast whoosh transition" "short whoosh swipe" "soft pop ui" "heavy impact hit" "riser build up" "keyboard typing ticks"; do
  npx hyperframes media-use resolve --type sfx --intent "$i" --project . --local-only
done
cp .media/audio/sfx/sfx_00{1,2,3,4,5,6}.mp3 assets/sfx/
```

| File | Library key | Use |
|---|---|---|
| sfx_001.mp3 | whoosh-short | whips, zoom-through |
| sfx_002.mp3 | whoosh-short | frames fly in, frame split |
| sfx_003.mp3 | pop | contact sheet lands, exit stamps |
| sfx_004.mp3 | impact-bass-1 | mark locks |
| sfx_005.mp3 | riser | build into the mark |
| sfx_006.mp3 | typing | JSON types itself |
