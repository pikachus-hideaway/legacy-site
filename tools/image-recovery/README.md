# tools/image-recovery/

Records from the 2026 image recovery for the Old Pikachu's Hideaway (`old-ph/`) and the 6.0 site.

**These files use the pre-cleanup file names.** In December 2026 the images and pages were
renamed and sorted into folders (for example `old-ph/images/recovered/29b2750c-pikaavy.bmp`
became `old-ph/images/recovered/pikaavy.bmp`). Every old -> new name is recorded in
`tools/cleanup/*.csv`; look a name up there to find the file today.

- `lost-images.tsv`, `standins.tsv`: which images were lost and what replaced them
- `oldph-order.txt`, `oldph-placeholder-order.json`: placeholder positions per Old PH page
- `recover_images.py`, `recover_round2.py`: the search scripts (they write to `out/`, which is not tracked)

The scripts that applied the results are archived in `tools/archive/` and must not be run.
