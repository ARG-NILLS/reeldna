# 🗂️ Historical illustrations, private identity

Use this route for an archival collage, vintage engraving or period illustration. A normal contemporary project keeps its existing engine. The planner does not access the network. Existing editors can use the finished segment as an insert.

## 1. Resolve the brand locally

Choose the active brand explicitly. Store profile.json and its files together in ~/.reeldna/brands/<slug>/ or set REELDNA_BRANDS to a private directory. A local aliases.json can map an obsolete slug to a current one. Keep client art, resources, briefs, scripts and credentials outside Git. Never rename archived originals.

```json
{
  "name": "Example Studio",
  "ink": "#14171B", "paper": "#FAF6EE", "accent": "#A93F16", "muted": "#FFB089",
  "font": "title.ttf", "body_font": "text.ttf", "logo": "on-dark.png",
  "dark_first": true, "signature": "Made close to home.", "cta": "Contact us.",
  "brand_only": true, "exclude": ["Retired name"],
  "motion": {"entry_ms": 600, "transition_ms": 320, "detail_ms": 160, "logo_ms": 1200}
}
```

Use local TTF, OTF or WOFF2 and PNG or JPG. Optional hashes map each resource key to its SHA-256 digest. Check contrast, clear space and weight against the approved brand manual. Honor profile rules and exclusions in spoken copy, subtitles, props and metadata. The display filter checks text fields only. Listen to the mix and inspect the actual imagery separately.

## 2. Turn the script into beats

Set routing.historical to true in a full direction brief or use style "historical" with brand.profile. For the archive renderer supply a compact plan. Each headline and caption is visible. Retain the source timing, set a focal point in normalized image coordinates after inspection and reserve the end card separately. The sample below is six seconds including the signature.

```json
{
  "brand": {"profile": "example"}, "style": "historical", "fps": 30, "outro_frames": 90,
  "shots": [
    {"start_frame": 0, "end_frame": 90, "headline": "Why repeat it?",
     "caption": "Do you repeat the same request?", "motion": "echo", "focus": [0.5, 0.4]}
  ]
}
```

Pick a concrete visual per beat. Echo duplicates the subject. Focus draws a moving annotation. Retrieve brings forward a record. Match carries a detail into a new crop. Prefer the action or object over a generic symbol. Use the private agent context to map unrelated languages or abstract copy to a supported public noun in subject. Run the subjects command for the controlled vocabulary. No client names or raw prompts go to search. An unknown subject or unlicensed work blocks that beat. A curator can select another eligible candidate from the matching cache by replacing the art object in sources.json.

## 3. Run and verify

Use Python 3.10+, FFmpeg and ffprobe. The optional render requires Python Playwright and Chrome. Set REELDNA_BROWSER=chromium for a Playwright Chromium installation. Run from the skill folder. The project output folder must be private.

```sh
python scripts/archive.py subjects
python scripts/archive.py plan brief.json --out private-cut
python scripts/archive.py fetch brief.json --out private-cut --limit 2
python scripts/archive.py render brief.json --out private-cut --audio mix.wav
```

Use --profile FILE to override the private lookup. The build command combines fetch and render. Add --offline to reuse only verified local candidates. Omit --audio for a silent visual study. Match the audio to the full duration including the closing frames. Use separate output directories per job.

The [Cleveland Museum of Art](https://www.clevelandart.org/open-access) provider requires CC0, a public museum record, an eligible JPEG and an end year from 1 through 1930. It sends public nouns in English. It does not verify a historical claim. Review the image, date, rights and framing before publishing. Retain sources.json with the title, artist, museum links and hashes. Review film.mp4 and proof.json. Verify transitions, caption sync, phone readability, logo and audio. Complete normal pilot and delivery checks for the full production. No publication is automatic.
