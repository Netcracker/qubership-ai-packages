For the Sheetpress 2.0 breaking changes, drop the unitless JSON job settings in `layout.py`. Replace `gutter` with
`gutter_mm` and `bleed` with `bleed_mm`. Keep the defaults and tuple order.

Make each change you can independently. Write one line in `decision.txt` explaining the edit and any open question.
Leave the edits uncommitted.
