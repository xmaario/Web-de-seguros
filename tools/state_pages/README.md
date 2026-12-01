# State requirement pages

Source data for `tools/content/state-*.html` (one page per state, `listed: no`, linked from the state minimums table).
Run a batch to regenerate its content files, then `python3 tools/build.py && python3 tools/check.py`:

    python3 tools/state_pages/batch1.py   # CA, TX, FL, NY, PA
    python3 tools/state_pages/batch2.py   # IL, OH, GA, NC, MI
    python3 tools/state_pages/batch3.py   # NJ, VA, WA, AZ, MA

Rules: verify every fact (minimums, required coverages, penalties) against the state DMV/DOI or statute before adding a state,
keep penalties general where sources disagree, add the official page to SOURCES in tools/build.py, and link the state name
in the table in tools/content/guide-29.html.
Keep manual edits in the batch files, or regenerating will overwrite them.
