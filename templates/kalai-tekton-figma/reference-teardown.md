# santalarch.com teardown

Captured 2026-11-30 in the Claude desktop browser pane at 1440x900 (the cloud network blocks the site, so the
probe bundle could not be preloaded; post-hoc probes + scroll sweep only). Tags: CONFIRMED = read from the live
page, OBSERVED = seen in screenshots, INFERRED = our reading.

## Stack (one line)
Nuxt (Vue, scoped `data-v-*` CSS) + GSAP 3.15 (bundled, no global) + Lenis 1.3.17 + three.js r183 (two WebGL2 scenes)
+ Swiper. Single long scroll page, 41,642px tall at 1440. CONFIRMED.

## Design system (CONFIRMED from :root + computed styles)
| Token | Value |
|---|---|
| Dark | `#0f0f0f` (text + dark sections) |
| Light | `#f0f0f0` (page bg + text on dark) |
| Secondary text | 40% alpha of either |
| Hairlines | `#f2f0f0` at 5% (on dark), 20% highlight |
| Error | `#8f2424` |
| Font | "Helvetica" 400/500 (self-hosted woff2, commercial) |
| Type scale | 234/204 uppercase -0.1em (wordmark) · 98/86 -0.05em · 50/50 -0.03em · 33/36 -0.03em · 16/20.5 -0.02em (body) · 12/14.4 500 · 10/11.6 (labels) |
| Grid | 12 col, `--column-gap: 1rem`, `--padding: 1rem` |
| Spacing | 2, 4, 6, 8, 12, 16, 32, 72, 128, 172, 256 px |
| Easing | `cubic-bezier(.25,1,.5,1)`; .3s / .5s / .8s |
| Z | bg -1, common 1, header 10, preloader 20 |
| Radii, shadows | none: everything is square |

## Section topology (CONFIRMED offsets at 1440)
| # | Section | Top / height | Material | Track |
|---|---|---|---|---|
| - | `.preloader`, `.cookies` | fixed | DOM | dom |
| - | `header.difference` | sticky, mix-blend difference, nav with progress hairline | DOM | dom |
| - | `.lines` | sticky full-height vertical column rules | DOM | dom |
| 1 | `.hero` | 0 / 1820 | Giant wordmark, nav row, statement, "Scroll to discover" | dom |
| 2 | `.cubes-wrap` | 920 / 18630 | Pinned WebGL2 canvas 2137x1350: wireframe cube grid, camera flies through; DOM word cloud in depth ("Architecture Shapes Perception…"); then a coffered facade with sequenced statements (Bold, Confident…) | GPU (three.js) |
| 3 | `.approach` | 19550 / 1359 | "WE" + vertical word stack SEE/HEAR/TOUCH/FEEL | dom |
| 4 | `.door` | 20009 / 8865 | Pinned WebGL2 scene: line-drawn geometry, then exploded facade layers (screen, frame, structure, glazing) separating as you scroll; stepped principle text | GPU (three.js) |
| 5 | `.works` | 27749 / 3921 | Dark; 3-column photo grid, columns parallax at different speeds, "Load more" | dom |
| 6 | `.services` | 31670 / 5175 | "WE DO" + 5 service words, dim/active, description + image | dom |
| 7 | `.process` | 35045 / 1800 | Left intro, right stacked stage titles highlighting on scroll | dom |
| 8 | `.company` | 36035 / 4482 | "Working" + radial network of country labels from a centre; team list | dom (SVG/lines) |
| 9 | `.contact` | 39167 / 2475 | Light; "Let's Talk", contact emails, address, then wordmark again | dom |

## Effects
| Effect | Driver | Params |
|---|---|---|
| Smooth scroll | Lenis 1.3.17 | defaults (options not exposed) INFERRED |
| Pins + scrubs | GSAP ScrollTrigger (bundled) | `.cubes-wrap` and `.door` pinned for ~20x and ~9x viewport |
| Header | CSS `mix-blend-mode: difference` | always legible over light/dark |
| Cube flythrough | three.js WebGL2, edges-only boxes | camera z scrubbed by scroll OBSERVED |
| Exploded facade | three.js WebGL2 | layer z-offsets scrubbed OBSERVED |
| Video thumbs | 2D canvases (`.video-inner`, `.watch-thumb`) | frames drawn from video INFERRED |

## Assets
Project photography, team names, addresses, copy and the SANTAL wordmark belong to Santal. None are reused.
Helvetica is commercial: remix swaps to Inter Tight (open, close metrics).

## Build plan (as executed)
Pure static page (no framework needed): one HTML file, three.js r160 ES module, GSAP 3.12.5 + ScrollTrigger,
Lenis 1.1.13 from CDNs. The two GPU scenes are rebuilt from scratch (not replayed) because the remix replaces
their content anyway. Fidelity fast path skipped: the target's own HTML/CSS carries their brand, which the
remix would remove line by line.
