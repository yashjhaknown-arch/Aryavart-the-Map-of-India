# Aryavart-the-Map-of-India

**The atlas has moved to https://aryavartmaps.github.io/** and is kept up to date in https://github.com/Aryavartmaps/aryavartmaps.github.io

This page only forwards old links. The files below stay as they were on 30 December 2026.

An interactive atlas of India's assembly and Lok Sabha seats, districts, villages, wards and streets:
https://yashjhaknown-arch.github.io/Aryavart-the-Map-of-India/

## After changing any file

Run this in the main folder, then commit the changed `index.html` together with your change:

    python3 stamp.py

Readers' browsers keep every piece of the map, so that it opens at once next time. `stamp.py` gives a changed file a new version number. Without it, readers go on seeing the old file.

## What is where

| Folder or file | What it holds |
| --- | --- |
| `index.html`, `style.css`, `app.js` | the pages |
| `relief.js`, `mesh.js` | the 3D map; `mesh.js` builds it beside the page, so the page stays smooth |
| `sw.js` | keeps the page itself for the next visit, also without a connection |
| `data/` | light borders, election results and other tables every page needs |
| `s/`, `n/` | full borders of seats and districts, one file per state |
| `c/` | census figures, one file per state |
| `d/` | villages, one file per district |
| `r/` | streets, in packs of small squares; `data/cells.bin` says where each square lies |
| `b/`, `booth.js` | polling booths: one pack per state and election, their index, and the page that shows them |
| `research.js` | election trends, comparison of places, relations between figures, districts through time |
| `api/v1/` | the open data as plain tables (CSV); its [guide](api/v1/README.md) explains the columns |
| `fonts/` | the typefaces, with their licence |
| `tools/` | the scripts that made the data, with a [guide](tools/README.md); the website does not need them |

The sources of all figures and borders are on the Sources page of the site.
