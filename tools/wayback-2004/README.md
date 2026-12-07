# Raw Wayback Machine captures: Pikachu's Hideaway, 2004

Untouched downloads of the site's first version (freewebs.com/pikap0w3r2, black layout),
fetched in December 2026 with the `id_` form (`https://web.archive.org/web/<timestamp>id_/<url>`),
which returns the original bytes without the Wayback toolbar.
`tools/build_2004.py` turns these into the cleaned pages in `old-ph/2004/`.

`About_Us.htm` is kept locally but left out of git (see `.gitignore`): it lists the staff's
birth dates, ages and genders. The cleaned `old-ph/2004/about-us.html` has those lines removed.

## Pages

| file | capture | original URL |
|---|---|---|
| root.html | 20040602231615 | http://www.freewebs.com:80/pikap0w3r2/ |
| index.htm | 20040620071038 | http://www.freewebs.com:80/pikap0w3r2/index.htm |
| About_Us.htm | 20040620000933 | http://www.freewebs.com:80/pikap0w3r2/About%20Us.htm |
| AP_Counters.htm | 20040625062915 | http://www.freewebs.com:80/pikap0w3r2/AP%20Counters.htm |
| Awards_we_have_won.htm | 20040620014945 | http://www.freewebs.com:80/pikap0w3r2/Awards%20we%20have%20won.htm |
| Berries_Guide.htm | 20040629141214 | http://www.freewebs.com:80/pikap0w3r2/Berries%20Guide.htm |
| Breeding_Guide.htm | 20040620021113 | http://www.freewebs.com:80/pikap0w3r2/Breeding%20Guide.htm |
| Breeding_Guide2.htm | 20040629141732 | http://www.freewebs.com:80/pikap0w3r2/Breeding%20Guide2.htm |
| Classification.htm | 20040620082621 | http://www.freewebs.com:80/pikap0w3r2/Classification.htm |
| FAQ.htm | 20040620042808 | http://www.freewebs.com:80/pikap0w3r2/FAQ.htm |
| Lengendaries_Guide.htm | 20040620053211 | http://www.freewebs.com:80/pikap0w3r2/Lengendaries%20Guide.htm |
| Link_to_us.htm | 20040625083441 | http://www.freewebs.com:80/pikap0w3r2/Link%20To%20Us.htm |
| POTM.htm | 20040620070928 | http://www.freewebs.com:80/pikap0w3r2/POTM.htm |
| Shinies_Guide.htm | 20040811144547 | http://www.freewebs.com/pikap0w3r2/Shinies%20Guide.htm |
| TM_HM_List2.htm | 20040620070609 | http://www.freewebs.com:80/pikap0w3r2/Tm%20Hm%20list2.htm |

Not saved: `Poke Quiz.htm` (20040620082328) is an empty 232-byte page. The June capture of
`Shinies Guide.htm` (20040620070604) is only a redirect, so the August 2004 copy was used.

## Images

`images.tsv` lists each recovered image: the URL the pages used, the local file, and the
Wayback capture it came from (the nearest one the archive had, sometimes from 2005-2007).
The four Breeding Guide pictures (Azurill, Marill, Wobbuffet, Wynaut) were hosted on a lost
MSN group; the copies used are the same pictures from the site's own `testing222` folder.
Every other image the pages reference was never archived.
