YouTube Short generator (1080x1920, 28.5 s, animations, music and sound effects).
Run from the repo root: python3 _src/video/make_short.py <spec.json>
Spec keys: out, hook_top, hook_lines [2], hook_sub, title1, title2, screenshot (repo path, e.g. img/p6.jpg), crop [x1,y1,x2,y2] optional (pixels of the screenshot; use for wide screenshots so the card is readable), chip, highlights (0-2 rectangles in screenshot pixels, optional), steps_title, steps [3 x [title, subtitle]], list_title1, list_title2, list [4], product, price.
Keep text short: hook lines under 13 characters each, step titles under 22, list items under 34.
Put finished videos in media/<slug>.mp4 so they are served at https://subsuwby.github.io/Kanakku-sheets/media/<slug>.mp4
Screenshots: img/p1.jpg (GST invoice) p2 (cash book) p3 (TDS register) p4 (budget) p5 (CA dashboard) p6 (stock summary) p7 (2B reconciliation) p8 (MSME bills). p2, p3, p6, p7, p8 are wide: crop them.

3D version (preferred): python3 _src/video/make_short3d.py <spec.json>   (add "preview" as a 2nd argument for still frames in <out>_parts/)
Same spec keys. Perspective 3D cards, extruded titles, moving grid floor, particles, rotating product box, composed music with drums and sound effects (different key and tempo per product). About 75 seconds per video. Delete the <out>_parts folder before committing.
Avoid ₹ in title1/title2/hook lines/product (the serif font has no ₹ glyph); ₹ is fine in price, steps and list.
Past specs: _src/video/specs/*.json
