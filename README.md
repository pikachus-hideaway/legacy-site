# Pikachu's Hideaway (restored)

A restored copy of **Pikachu's Hideaway**, a Pokémon fan site I ran from 2004 to 2010.
This is version 6.0, "Forgotten Oasis" (layout by Pinkie Pichu, based on Butterfree's template).

## Viewing it locally

No server needed. Open `index.html` (random splash page, just like the old `index.php`)
or `home.html` (the main page with the news) in any browser.

## What changed from the 2010 original

- The PHP pages are now plain HTML. The shared menu, sidebar and footer are copied into every page
  (see "Changing the menu, sidebar or footer" below).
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
(built by `tools/build_2004.py` from the raw captures in `tools/wayback-2004/`). It is linked from the Archives heading in the 6.0 left menu.

## Changing the menu, sidebar or footer

The left menu, the affiliates sidebar, the footer and the scrolling marquee each live in one file
in `layout/shared/` (`menu.html`, `sidebar.html`, `footer.html`, `marquee.html`).
Every 6.0 page has a copy of them between `<!-- BEGIN shared/... -->` and `<!-- END shared/... -->` markers.

1. Edit the file in `layout/shared/`. Write links as if the page were in the top folder
   (for example `games/natures.html`); the script adds `../` for pages in subfolders.
2. From the repo root, run:

   ```
   py -I tools/update_nav.py
   ```

   It rewrites the marked sections in every page and says how many pages it updated.
   Don't edit inside the markers on a page itself: the next run overwrites it.

A new page gets the menu by adding the two marker lines (nothing between them) and running the script.
`tools/check_site.py` warns if any page is out of date.

## Old Pikachu's Hideaway (2005-2007)

`old-ph/` holds the 2005-2007 version of the site. It is now edited by hand.
It was first generated in 2026 by `tools/archive/build_oldph.py`, with lost images swapped in by the
`tools/archive/apply_*.py` scripts. Those scripts are archived as a record only: **do not run them**.
`build_oldph.py` deletes and rebuilds the whole `old-ph/` folder, and its input paths no longer exist.

## Checking links

From the repo root, run:

```
py -I tools/check_site.py
```

It lists broken links, case mismatches (fine on Windows, broken on a web server),
unused images, duplicate files and awkward file names. It exits with an error if any link is broken.
