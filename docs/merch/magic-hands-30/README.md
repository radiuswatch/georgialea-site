# Magic Hands Shoeshine & Repair: 30th anniversary merch


Founded 1996 (confirmed by Joseph, 2026-12-02).
Customer: Magic Hands Shoeshine & Repair, Memphis. Slogan: "You can't close a deal with a dirty heel".

## Party full-shirt prints (the main set)
- The scenes were made with Higgsfield GPT Image 2.6 at 4k high quality, using the logo as a reference (32.5 credits, approved 2026-12-02).
- The raw images are on Higgsfield. Job IDs, in order 1–10:
  0b657dba-eb27-4f32-a173-060665263394, f05d80bb-8bf9-4d60-945c-d177831efb62, bc48c1bc-9758-45a1-94f7-ed051dc943f9,
  9afa2b79-bba6-4db8-95aa-5f8e601c9b36, 2a677aa4-3481-4d6a-8fc9-e63f04419155, fe673a13-8446-4a47-af4c-f9f70780bf63,
  23a78bca-d453-478e-9c54-ca44675c1f60, 75f37be2-158a-4376-bc4a-074127ba0ec5, 0e27a87a-b13e-4e0d-888f-6e687df032f7,
  12d4f18a-6cdc-41f1-a0b8-0864f7388aa5
- To rebuild the print files: render `slogan.html` to `slogan.png` (one element `#s`, deviceScaleFactor 3, transparent), save the raw images as `raw-NN.png`, then run `python3 finish.py N`.
- Output: 4320×5400 px at 300 DPI (14.4×18 in). The edges are feathered to transparent, so the print blends into a black or navy shirt. Printful and Printify both accept this for DTG.
- For edge-to-edge coverage, use their all-over-print shirts. Each scene would need to be extended (outpainted) to that template's panels first.

## Vector designs
- `d.html`: designs 1–10.
- `d2.html`: designs 11–20, emblem style for left-chest prints and hats.
- To render: `node render.cjs d2.html 11 20`.
