# Rebuilding the deck

Everything here writes only inside `presentation/`. Nothing runs `merge_data.py`, `analysis.py` or
`exploratory.py`; every number is read from the committed outputs at the `final-results` tag (and
`baseline-pre-rerun` for the before-vs-after comparison).

Run from the repository root, in this order:

```
python3 presentation/build/collect_numbers.py     # 1. every number -> build/numbers.json
python3 presentation/figures/make_figures.py      # 2. charts -> figures/*.png
NODE_PATH=<folder with node_modules/pptxgenjs> node presentation/build/build_deck.js
                                                  # 3. deck, speaker_notes.md, build/slide_keys.json
python3 presentation/build/write_sources.py       # 4. sources.md
python presentation/build/check_numbers.py        # 5. trace every number on every slide (needs python-pptx)
```

- Step 3 needs `pptxgenjs@3.12.0` (`npm install pptxgenjs@3.12.0` in any folder, then point
  `NODE_PATH` at its `node_modules`). Setting `PPTX_SKILL_DIR` to the pptx skill folder also writes the
  theme colors into the deck. Without it the slides look the same; only the theme palette PowerPoint
  offers for new shapes differs.
- Steps 1, 2 and 4 need pandas and matplotlib; step 5 needs `python-pptx`.
- Step 5 prints every numeric token on a slide, or in its notes, that does not match a registry value
  recorded for that slide or a definition in `definitions.py`. It should print `0 untraced tokens`.

To change a number's wording or rounding, change it in `collect_numbers.py`, never in the deck.

## Slide order and cross-references

- The order of every slide lives in two lists at the top of `build_deck.js`: `MAIN_IDS` (the main
  talk) and `GROUPS` (the backup sections, in order: question and hypotheses; data and data quality;
  methods and definitions; results and robustness; change log, reproducibility and limitations).
- Every "slide N" in the slides and notes is written as `REF('<id>')`, so moving a slide renumbers
  every reference to it, including the navigation slide. The build stops if a slide is built out of
  order or a backup is defined but not placed.
- `qa_prep.md` is written by hand; its "Show slides" lines were renumbered from
  `build/slide_keys.json` (slide id to number). Recheck them after any reorder.
- The build also stops if a main-slide script (slides 2 to 8) is outside 80 to 120 words.
- Charts are placed at their native size (220 pixels per inch), so the 24pt chart text set in
  `make_figures.py` is 24pt on the slide. Change a chart's size in `make_figures.py`, not in the deck.
