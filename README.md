# Pikachu's Hideaway (restored)

A restored copy of **Pikachu's Hideaway**, a Pokémon fan site I ran from 2004 to 2010.
This is version 6.0, "Forgotten Oasis" (layout by Pinkie Pichu, based on Butterfree's template).

## Viewing it locally

No server needed. Open `index.html` (random splash page, just like the old `index.php`)
or `home.html` (the main page with the news) in any browser.

## What changed from the 2010 original

- The PHP pages are now plain HTML. The shared header and footer are built into every page.
- Pages are sorted into folders (`games/`, `pokemon-101/`, `fan-submissions/`, `fun-stuff/`, `it-help/`)
  and every link was updated to match.
- Text was converted to UTF-8 so "Pokémon" shows up correctly.
- The 26 Fusion News posts (Dec 2008 to Apr 2009) and their comments are on `home.html`.
- Images that were hosted on Photobucket show an "Image lost to time" placeholder,
  except where a local copy existed.
- The affiliate sidebar keeps its hover buttons. Links to old sites that are gone now open
  their Wayback Machine copies.
- Removed: the Cbox chat, Google Analytics, online counter, topsite buttons and the contact form
  (it needed a PHP mail script).
- Ages on the About Me and FAQ pages are frozen at 20, as of the 2010 site.
- The layout now stacks into one column on phones.

Pages linked from the old site whose files didn't survive go to `missing-page.html`:
the Diamond/Pearl TM/HM list and the Latios/Latias page.

`tools/rebuild.py` is the script that produced this from the original PHP files.

`old-ph/2004/` holds the first version of the site (June 2004), recovered from the Wayback Machine
(built by `tools/build_2004.py` from the raw captures in `tools/wayback-2004/`). It is linked only from `sitehistory.html`, not from any menu.
