# Design guideline for the help files (proposal, 2026-12-13)

Waiting for the user's OK; nothing of it is built. Package copies only, the sources stay unchanged.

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

Larger text needs more room, so every file has to be rearranged. Start with jcom.ramp~, jcom.parameter and
jmod.degrade~, show the user pictures (`port-tools/patcher_design.py render`), the rest only after their OK.

Also open: the third ftm box in row L7 of the look test shows only a short bar (empty box or unreadable text?).
