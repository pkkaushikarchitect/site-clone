# Kalai Tekton Figma template: how to use it

## Files
- `kalai-tekton-desktop-1440.svg`: the full page at 1440 wide, laid out like santalarch.com (11 sections, top to bottom).
- `kalai-tekton-style-guide.svg`: colours, type scale, buttons and grid, as measured from the reference site.
- `preview-*.png`: pictures of both, for a quick look.

## Import into Figma
1. Install the free font **Inter Tight** (Figma lists it under Google Fonts, so in the browser version it just works).
   It stands in for the reference site's Helvetica.
2. Open a Figma design file and drag both SVG files onto the canvas (or File > Place image... and pick them).
3. Each one arrives as a frame. All text stays editable, and every section is a named group:
   `01 Hero`, `02 Philosophy`, ... `11 Footer`.
4. To put in a photo: select a layer called `Image-fill (replace with photo)`, open Fill, change it to Image,
   and pick your photo. Then delete the crossed lines and the `Elevation-sketch` group in that slot.
5. Tip: select a section group and press Ctrl/Cmd + Alt + G (Frame selection) to turn it into a frame, then add
   auto layout if you like.

## What each section is in the real site
| Section | On the live site it will... |
|---|---|
| 01 Hero | giant wordmark; the nav row sticks to the top and inverts colour over dark sections |
| 02 Philosophy | 3D flight through a grid of wireframe cubes; the words float in depth |
| 03 Statements | three statements (Crafted, Grounded, Lasting) swap in turn over a coffered wall |
| 04 Approach | the verb stack slides; the active word is solid |
| 05 Principles | the wall layers pull apart in 3D as you scroll; principles A to D light up in turn |
| 06 Works | three columns of projects drift at different speeds |
| 07 Services | tabs; the active service shows its text and photo |
| 08 Process | stages light up as you scroll |
| 09 Studio | the location network slowly turns |
| 10 Contact, 11 Footer | the enquiry form and the wordmark again |

All the text is Kalai Tekton placeholder copy. Locations, team, phone, email and projects are samples.
Colours are the reference's black and off-white. The `Accent (yours)` swatch is a slot for the Kalai Tekton colour.

When you're done, share the Figma file link (or export the frames) and I'll build the website from it.
