# Design guideline for the help files (2026-12-13)

The user's OK for all files: 2026-12-13. Built by `port-tools/help_design.py` (method there) in the package copies; the
sources stay unchanged. Not yet seen in Max. The suite has the same file in scripts/.

Measured (visible comment, message, object, number and menu boxes; overlaps of more than 3 px in the top patcher):

| | Jamoma057 help (307 files) | Cycling '74 help in Max 9 (976 files) |
|---|---|---|
| Usual font and size | Verdana 10 (81-93 % of the boxes) | Arial 13 (53-81 %), then 12 |
| Overlapping text boxes | 125 | 428 |

1. Font: Arial everywhere in the help files.
2. Sizes: 13 for text and objects, 16 section headings, 24 title; never below 12.
3. No overlapping text, at least 6 px between rows.
4. Order: title and short description, then the example, explanations beside or below it.
5. Object boxes a slightly darker grey or a thin outline: the user found the light grey boxes too close to the page
   (T8-02, T8-03).
6. Module panels (jmod.* in presentation) stay as they are: too tightly laid out for larger text.

Result: 307 + 8 help files, 0 overlaps; order of all boxes, cords, inlets and outlets unchanged (checked per file).
Object boxes 0.80 on the 0.95 page (before 0.87), panels under them 0.91 (`check_light_style.py`). Not laid out: the
module panels, examples, tutorials and the overview patcher.

Also open: the third ftm box in row L7 of the look test shows only a short bar (empty box or unreadable text?).
