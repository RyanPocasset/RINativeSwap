# Native plant swaps for Rhode Island · AGIKS

A public-facing guide that pairs 38 invasive landscape plants found in Rhode Island with 58 native plants that do the same job, explains why each invasive is a problem and how to spot it, and lists 14 places to buy natives in and near Rhode Island, on a map that sorts by distance from any RI town.

A free public tool produced by AGIKS (Advanced Geospatial Initiative for Kincentric Stewardship) in partnership with the Pocasset Pokanoket Land Trust, December 2026. Contact: [ryan@agiks.org](mailto:ryan@agiks.org).

## Site

Live at https://agiks.org/RINativeSwap/, open to everyone (no login), and listed on the [AGIKS free tools page](https://agiks.org/tools). GitHub Pages serves `index.html` and `img/` straight from the `main` branch of `agiks-hq/RINativeSwap`, which holds the full source; agiks.org is the agiks-hq organization's Pages domain.

## What's in it

- **Swap finder.** Three steps: find your plant (search, or pick what it's used for: shade trees, hedges, fall color, groundcovers, wet spots, coastal and more), plant one of the two to four native swaps instead, and build your plant list. Each invasive shows its RI status and why it's a problem, with more reasons, how to spot it and other names it's sold under one tap away.
- **Your plant list.** Built into the swap finder: each plant on it notes which invasive it replaces, and the list copies as text for the nursery. It stays in the visitor's browser between visits.
- **Native picks.** All 58 natives, filtered by light, soil and type dropdowns plus salt tolerance and how easy they are to find. Each plant opens a profile and can go on the plant list.
- **Where to buy.** Nurseries, garden centers, plant sales and seed sources, on a map with town-level pins.
- **Photos.** Every plant has a photo from Wikimedia Commons: in the invasive list, the swap finder, the native plant cards, the plant profiles and the shopping list. Each large photo carries its credit, and the Sources section has the full photo credits list.
- **Why it matters.** How invasives escape, why natives matter to birds, the 2026 Invasive Plant Management Act, what to do about invasives already in a yard, and the RI Forestry Support Program workshop sign-up.

Links into the page: `#swap`, `#natives`, `#buy`, `#learn`, `#law`, `#sources`, or any invasive's ID (for example `#burning-bush`) to open it in the swap finder.

## Editing and rebuilding

`index.html` is generated; edit the files in `src/` and rebuild.

| File | What it holds |
|---|---|
| `src/data.py` | All content: invasives (status, why, how to spot, swaps), natives (size, light, soil, salt, bloom, why it's good, tips), sellers, map pins and town centers. Runs checks (every swap points to a native, every native is used) and writes `src/data.json`. |
| `src/template.html` | Page layout, styles and script, with placeholders for the data, map and emblem. AGIKS palette (ink, land green, copper on paper and stone) and type (Barlow, Barlow Semi Condensed), matching the other AGIKS tools. |
| `src/agiks-emblem.svg` | The AGIKS emblem in the header lockup (AGIKS, in partnership with the Pocasset Pokanoket Land Trust); the favicon is the plain two-triangle mark. |
| `img/agiks-trout.webp` | The AGIKS free tools emblem (brook trout) in the footer, cut down from the agiks.org original. |
| `src/build.py` | Fills the template and writes `index.html`. It also reads `src/photos.tsv` and checks that every plant has both photo files. |
| `src/photos.tsv` | One photo per plant: the Wikimedia Commons file, its license and the photographer as credited on Commons. The page builds its captions and credits list from this file. |
| `img/<id>.jpg`, `img/t/<id>.jpg` | The photos, cropped to 3:2 (up to 800 px wide) and to 160 px squares for the lists. |
| `src/fetch_photos.py`, `src/make_photos.py`, `src/photo_focus.json` | Download the originals from Commons and crop them; `photo_focus.json` sets the crop center for photos where the middle of the frame misses the plant. |
| `src/build_map.py`, `src/map.json` | The base map: Census 2010 1:500k counties for RI and neighbors, clipped, simplified and projected. Rerun only if the map changes (needs `gz_2010_us_050_00_500k.json` and shapely). |

```bash
python3 src/data.py          # check content, write src/data.json
python3 src/build.py         # write index.html
git add -A && git commit -m "..." && git push   # Pages republishes the site in a minute or two
```

To change a photo, put the new Commons file, license and photographer on the plant's line in `src/photos.tsv` (use the credit and license shown on the file's Commons page), then:

```bash
python3 src/fetch_photos.py src/photos.tsv /tmp/photos <id>   # download that one original
python3 src/make_photos.py /tmp/photos img src/photo_focus.json   # crop into img/ and img/t/
python3 src/build.py
```

Photos were chosen to show each plant's most recognizable feature (berries, flowers, leaves or fall color), favoring wild plants over cultivars. Licenses are CC BY, CC BY-SA, CC0 or public domain; GFDL-only and unclear-author files were skipped.

## Sources and status

- Invasive status (Widespread or Localized in RI) is from the Rhode Island Invasive Species Council's 2020 list, which is non-regulatory. Where its two tables disagree for autumn and Russian olive, the page uses Widespread.
- The Rhode Island Invasive Plant Management Act (2026-H 7071 Sub A) takes effect January 1, 2027, but its sales ban applies only once RIDEM's rules and prohibited-plant list take effect. When that list is out, update the status labels and the law text in `src/data.py` and `src/template.html`.
- Native status follows Go Botany (Native Plant Trust). Two swaps are flagged as regional rather than RI natives: trumpet honeysuckle (rare in RI) and American wisteria.
- "Easy to find" is a general guide to garden-center stock, not an inventory. Seller details come from each seller's materials, the Massachusetts native plant seller list, Native Plant Trust's nursery list and ecoRI News; they were checked in December 2026 and should be rechecked each spring.
- The full source list is in the page's Sources section.

© 2026 Pocasset Pokanoket Land Trust. All rights reserved, except the plant photos, which keep their own licenses; see `LICENSE`.
