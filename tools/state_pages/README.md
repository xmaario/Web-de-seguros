# State requirement pages

Source data for `tools/content/state-*.html` (one page per state, `listed: no`, linked from the state minimums table).
Run a batch to regenerate its content files, then `node tools/og_images.js && python3 tools/build.py && python3 tools/check.py`:

    python3 tools/state_pages/batch1.py   # CA, TX, FL, NY, PA
    python3 tools/state_pages/batch2.py   # IL, OH, GA, NC, MI
    python3 tools/state_pages/batch3.py   # NJ, VA, WA, AZ, MA
    python3 tools/state_pages/batch4.py   # TN, IN, MO, MD, WI
    python3 tools/state_pages/batch5.py   # CO, MN, SC, AL, LA
    python3 tools/state_pages/batch6.py   # KY, OR, OK, CT, UT
    python3 tools/state_pages/batch7.py   # IA, NV, AR, MS, KS
    python3 tools/state_pages/batch8.py   # NM, NE, ID, WV, HI
    python3 tools/state_pages/batch9.py   # NH, ME, MT, RI, DE
    python3 tools/state_pages/batch10.py  # SD, ND, AK, DC, VT, WY

Rules: verify every fact (minimums, required coverages, penalties) against the state DMV/DOI or statute before adding a state,
keep penalties general where sources disagree, add the official page to SOURCES in tools/build.py, and link the state name
in the table in tools/content/guide-29.html.
Keep manual edits in the batch files, or regenerating will overwrite them.
Each new batch sets `gen_lib.TODAY` to its publication date (the day it is published), as batch4.py onward do.

## Queue (next batches of 5, in this order)
- [x] batch4: Tennessee, Indiana, Missouri, Maryland, Wisconsin
- [x] batch5: Colorado, Minnesota, South Carolina, Alabama, Louisiana
- [x] batch6: Kentucky, Oregon, Oklahoma, Connecticut, Utah
- [x] batch7: Iowa, Nevada, Arkansas, Mississippi, Kansas
- [x] batch8: New Mexico, Nebraska, Idaho, West Virginia, Hawaii
- [x] batch9: New Hampshire, Maine, Montana, Rhode Island, Delaware
- [x] batch10: South Dakota, North Dakota, Alaska, District of Columbia, Vermont, Wyoming
