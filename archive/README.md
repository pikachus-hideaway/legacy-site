# archive/

Files kept for posterity that the live site does not use. Nothing here is linked from any page,
and `tools/check_site.py` does not scan this folder.

## 2008-redesign-drafts/

Drafts from a 2008 redesign that never went live.

## unused-6.0/ and unused-old-ph/

Parked in December 2026: unused by any page as of Dec 2026, kept for posterity.
`tools/check_site.py` listed each file as unreferenced, and a search of the pages found no link to it.
Each file keeps its old path under the folder it came from:
`unused-6.0/<path>` was `<path>` in the 6.0 site, and `unused-old-ph/<path>` was `old-ph/<path>`.

| Parked here | Files | What it is |
| --- | ---: | --- |
| `unused-6.0/artwork/pikap0w3r/` | 16 | Artwork from 6.0; no page shows these |
| `unused-6.0/artwork/rocket-meowth/` | 6 | Artwork from 6.0; no page shows these |
| `unused-6.0/pho/` | 26 | Old "pho" layout images, member images and three splash pages (`pho-layout2/phosplash1-3.html`); no page links into `pho/` |
| `unused-6.0/mood-icons/pikachu/` | 8 | Pikachu mood icons. `mood-icons/icon-music-note.gif` is still used by `fun-stuff/updatehumor.html`, so it stayed |
| `unused-6.0/images/techbite-images/` | 7 | TechBite images; no page uses them |
| `unused-6.0/images/` | 26 | Loose images in `images/` that no page uses |
| `unused-6.0/images/buttons/affiliates/` | 5 | Affiliate buttons not in the sidebar list |
| `unused-6.0/images/hgssimages/` | 1 | `42route.png` |
| `unused-6.0/images/sprites/` | 1 | `dpicon025.png` |
| `unused-6.0/splashes/` | 2 | `bg3.png`, and an unused copy of `xmas-splash1.css` (the splash page uses `layout/styles/xmas-splash1.css`) |
| `unused-old-ph/images/` | 4 | Old PH images no page uses |

To bring a file back, `git mv` it to its old path and link it from a page.
