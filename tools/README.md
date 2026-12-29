# How the data was made

These scripts joined, checked, corrected and cut the data of the atlas. They are kept so that the figures can be followed back to their sources, and so that the work can go on from here.

You do not need them to change the website. The finished data is in `data/`, `d/`, `r/`, `s/`, `n/` and `c/`.

## Running one

    pip install numpy scipy pandas shapely pyarrow pyshp rapidfuzz pillow
    npm install --prefix work/node mapshaper
    pip install fonttools brotli       # only for cut, which prepares the typefaces

    python3 tools/run.py               # lists all scripts
    python3 tools/run.py b5 . site     # runs seats/b5.py with its arguments

Everything happens in a folder called `work/` in the main folder. It is not part of the repository. The scripts write to `work/site/`, so the website stays as it is until the last step. That folder starts with the last complete set of large files:

    mkdir -p work/site
    git archive ee27f6b | tar -x -C work/site

The raw files are not here. [`raw-files.md`](raw-files.md) says where each came from and where to put it.

## Bringing a change to the website

    python3 tools/run.py chunk site .. d      # d villages, r streets, s borders, c census
    python3 tools/run.py verify site .. d     # compares every piece with the large files
    python3 tools/run.py recount              # after d or s: counts the councils of every district again
    python3 stamp.py

All other files of `work/site/data` belong into `data/` as they are. Starting from the set above, these steps give exactly the files of this website.

All district files carry the mark of their set, so a change in one district writes all of them again (73 MB). The street files are filled one after another, so a change in one writes all that follow (up to 132 MB). It is better to collect changes and cut once.

## Good to know

- This is a record of the work, not one program that runs from start to end. The scripts were run one after another, the results were looked at, and later scripts correct earlier ones. That is why some come in several passes, such as `link12`, `link13`, `link14` and `link15`.
- The borders in `site/data/seats.json` and `site/data/local.json` are packed to save space. `w10c`, `w10a`, `dnow`, `pin2`, `ldfix`, `tap1`, `dv9`, `dv7`, `fl1`, `dv10`, `dv6` and `w6` ran before that and need them plain. This unpacks them, and `pack` packs them again: `python3 tools/run.py unpack site/data/seats.json site/data/local.json`
- Some first versions, such as `w4`, expect the website as it was at that time, when only Uttar Pradesh and Bihar had village pages. That state is not kept, so they are here to be read, not to be run again.
- Corrections made by hand stand inside the scripts, next to the reason.
- Before a new pass, the older version of a file was copied by hand: `link12.pkl` to `link12_old.pkl`, `moves.pkl` to `moves_a.pkl`, `key13.pkl` to `key13_s1.pkl`, `cen.pkl` to `cen_bak.pkl`, `fix.geojson` to `fix_s1.geojson`, and `site/data` to `bak12/data`.
- The files `out12/raw_*.json` are the packed files of `site/data`, unpacked with `shared/pk.py`. `seats_dump.json` and `geo_dump.json` are the seats and districts as the page had loaded them.

## The scripts

They stand in the order in which they were run. The arrow points to the file that a script writes.

### Today's seats: `seats/`

Borders of the assembly and Lok Sabha seats, the people in them, and the search by PIN code. The borders were first taken from open maps. Later they were redrawn along village borders with the help of the Election Commission's list of polling stations (`ps1` to `rd5`).

| Script | What it does |
| --- | --- |
| `peek2 .` | The list of candidates since 1961 as one quick table → t.pkl |
| `b1 .` | Step 1: seats, numbers, names, district, census 2011, pre-2008 predecessor |
| `b2 .` | Step 2: census estimate for redrawn/unmatched seats, 2011 district, pre-2008 predecessor |
| `b3 .` | Step 3: plausibility check of census profile against electors c.2011; repair metro seats; reconcile to state totals |
| `b4 .` | Step 4: contests 1952-2026 → one tidy table, then link to current seats |
| `b5 . site` | Margin of the last contest, area and history of every seat; files of the assembly seats → data/&lt;state>.json |
| `cut1` | First cut of the seat outlines (mapshaper) |
| `c1 .` | Step 1 for the Lok Sabha: seats, numbers, names, union territories and the assembly seats in each → out/p1.pkl |
| `c3 . site` | Export Lok Sabha: data/ls/&lt;st>.json, properties for the pc layer, ac → pc numbers, union-territory polygons |
| `c4 .` | Step 4: contests 1952-2026 → one tidy table, then link to current seats |
| `cut2` | Assembly seats, Lok Sabha seats and states cut together, so that they share their borders |
| `vd` | One row for every village of the census directory (amenities 2011) → out/vd.pkl |
| `cen .` | One census row per 2011 village/town code → out/cen.pkl (frame, groups) |
| `bigcities .` | Big cities missing from the place-level census file: rebuilt as district total minus every other place in that district |
| `cenfix` | Towns that lie in several sub-districts: add up all their parts → out/cen.pkl (once) |
| `w10a . site` | Place → assembly seat shares: villages by their centre point, towns by overlap of their outline → out/pt.pkl |
| `w10b . site` | Census totals per assembly seat, Lok Sabha seat, district, state, India → site/data/census.json (packed text) |
| `w10c . site` | People of every seat into data/census.json and data/seats.json |
| `r10a . re12` | The same as w10a, for corrected outlines |
| `r10b . re13` | The same as w10b, for corrected outlines |
| `r10c . re13` | The same, after the outlines were corrected |
| `blk` | Villages with their people, seat and middle, for the checks of the outlines → out12/w1s.pkl |
| `doubt` | Seats whose village total does not fit the number of voters: hints at wrong outlines |
| `town1` | Is the town that gave a seat its name inside the outline of that seat? |
| `wneed` | Only the villages near the places that change → out12/more.pkl |
| `cases` | Towns that lie in the wrong seat: does moving them fit the voters better? |
| `fixseats` | Clear mistakes of the open boundary file put right → out12/fix.geojson (ac + areas without assembly); list of touched seats → out12/fix.pkl |
| `cut3` | The same cut for the corrected outlines |
| `fixtopo` | New shapes + old facts → re13/data/seats.json |
| `r13a . re13` | The same after the first corrections of the outlines |
| `setp` | Population of the seats whose outline changed, from the villages and towns inside the corrected outline → re13/data/seats.json, out12/pt_n.pkl |
| `setp2 go` | (1) population of the shifted city seats, only where the voters fit better; (2) mix of religions of changed seats; (3) Lok Sabha totals → re13/data/seats.json |
| `ps1 dl13/psx/out.x` | Polling stations (Election Commission, April 2017) → seat id and point; how many lie inside the outline we draw for their seat |
| `ps2` | How well our seat outlines hold the polling stations of their own seat |
| `ps5` | Coordinates written as degrees.minutes(seconds) and similar slips, tried against the present outline of the station's own seat |
| `ps6` | Choose the reading of every station's coordinates: near the seat, near the stations with the next numbers, and as most of the seat → out12/ps6.pkl (sid,hit,P2,w) |
| `ps8` | Stations heaped on places with hardly any people, although read as degrees and minutes they stand in a fitting town → out12/ps8.pkl |
| `ps7` | Trust in every station: no straight lines, no heaps, near enough to its seat → out12/ps7.pkl (sid, hit, P2, w) |
| `allow` | The 2011 districts each seat may reach into (seats of the 2008 order keep to the districts of February 2004) → out12/allow.pkl {st:(codes per row of U, {seat:set})} |
| `rd1 ap ts mn dl` | Per state, places + polling stations + present seat outlines → out12/rd/&lt;st>_u.pkl (tables only) |
| `rd2 one …` | Seat of every place and of every grid cell, from polling stations, council areas, tehsils, neighbours and the present outline |
| `rd4 up …` | Label grid → outlines that share their borders → out12/rd/&lt;st>_g.pkl {seat: polygon} |
| `rc1 up …` | Which seat every village and town belongs to in the redrawn outlines → out12/rd/&lt;st>_p.pkl {place: [(seat, weight)]} |
| `rc2` | People per seat from whole villages and shared towns → out12/pt13.pkl, out12/p13.pkl {seat:(people, townspeople, estimated)} |
| `weak2` | Places without stations of their own that left their old seat: back again when the voters of both seats say so → out12/put.pkl {(state, place code): seat} |
| `relab` | City areas that carry the code of a neighbouring village or cantonment: (state, code, x, y) → right code |
| `rd5` | Redrawn states + unchanged states → out12/fix.geojson |
| `setq` | The final outlines with the facts of the site; people, town share, religion mix and Lok Sabha sums from the villages inside them |
| `jkswap` | Sopore and Uri carried each other's outline: the villages are changed over (once) |
| `nabadwip` | Nabadwip and Krishnanagar Dakshin sat under each other's Lok Sabha seat: outlines and figures of the two Lok Sabha seats put right (once) |
| `r14b . re13` | The same as w10b, for the final outlines |
| `r10cn . re13` | The same, for the final outlines |
| `d11` | The 2011 district of every seat, by the name in use so far → out12/d11.pkl |
| `dnow` | District of every seat: today's (most of its people), and the one of 2011 where that was another → out12/dnow.pkl |
| `dset` | District of every seat as on the district map today, with its name in the 2011 census where that was another |
| `dnow2` | District of every seat: today's (most of its people), and the one of 2011 where that was another; only redrawn states change → re13/data/seats.json |
| `blob` | Take the round markers that a source map drew for Mahe, Yanam and the Sangha seat out of the land |
| `pkarc re13/data/seats.json …` | Arcs of a TopoJSON as one string: zigzag deltas, 1-4 characters each; an arc starts at the last point of the one before |
| `unpack site/data/seats.json …` | The way back: packed borders as plain TopoJSON again, for the scripts that ran before the packing |
| `pack` | Packed borders into the site |
| `land dl10/wa/package/land-50m.json …` | Neighbouring land in the map's own units, coasts only, kept clear of India's own coast |
| `pin2 dl11/pin/164538.x …` | Every post office → the seat, Lok Sabha seat, district and state its point lies in |
| `pin3` | Post offices whose point lies just outside their state, or in a wrong place → out12/pin2.pkl |
| `pin4` | Compare: PIN areas of six cities (polygons) with the seats found from post offices |
| `pin5 0 4` | Area of every PIN code (DataMeet shapes) → shares of the assembly seats in it. Run in parts: pin5.py &lt;part> &lt;parts> |
| `pin5b 0 4` | Polling stations of each seat inside every PIN area: pin5b.py &lt;part> &lt;parts> |
| `pin7` | The lookup file of the PIN search: place, district, middle, and the seats in it with their share |
| `pin8` | Packs the PIN list for the page → data/pins.json |

### Results since 1952: `results/`

Which contests belong to which seat of today. Seats were renumbered and redrawn several times, so every older result is matched by the old map, by the seat's name and by the politicians who stood there.

| Script | What it does |
| --- | --- |
| `ae1` | The candidates of the second open source, first three of every contest → out12/ae.pkl |
| `nm` | One way of writing a seat's name, and how far two names are apart |
| `reg` | The open map of the seats before 2008: outlines, numbers and names → out12/oldmap.pkl |
| `fitlib` | Moves an old outline until its border lies on today's border |
| `fixcon` | Corrections to the source: Tripura's old seats carry today's names; Andhra Pradesh 2004 lost first letters |
| `same12` | Are two candidates the same person? compares names in their different spellings |
| `ali` | Old map number → number in each election's own list. Same numbers where they agree, else the two lists are walked in order by name |
| `over` | Which old seat covers today's seat? old maps moved onto today's outline first |
| `cand12` | Second opinion: politicians who stood in the last elections on the old borders and the first on the new ones |
| `link12` | Every seat's earlier results again: 1974-2008 by official seat number on the lined-up old map, before that by name; then the corrections found by hand |
| `ls13` | Old Lok Sabha seats put together from their old assembly seats (lined-up map), against the drawn Lok Sabha map |
| `ls14` | Lok Sabha history again: earlier seat by area (drawn map, names put right), by name where the drawing fails |
| `w12` | Write the corrected election history (assembly + Lok Sabha) and put the Sopore / Uri outlines right. Always starts from bak12/data |
| `over13` | Which old seat covers today's seat? old maps moved onto today's outline first |
| `link13` | Every seat's earlier results again: 1974-2008 by official seat number on the lined-up old map, before that by name; then the corrections found by hand |
| `link13keep` | Links of the new pass where they are better, else the older ones → out12/link13.pkl |
| `link13c` | Every seat's earlier results again: 1974-2008 by official seat number on the lined-up old map, before that by name; then the corrections found by hand |
| `w13` | Write the corrected election history (assembly + Lok Sabha) and put the Sopore / Uri outlines right. Always starts from bak12/data |
| `over14` | Which old seat covers today's seat? old maps moved onto today's outline first |
| `link14` | Every seat's earlier results again: 1974-2008 by official seat number on the lined-up old map, before that by name; then the corrections found by hand |
| `w14h` | Write the corrected election history (assembly + Lok Sabha) and put the Sopore / Uri outlines right. Always starts from bak12/data |
| `put14` | The earlier seat on every seat's page: how many of today's people lived there (by people, no longer by area). From re13/h → site/data |
| `pre15` | Like pre14.pkl, but by people and on the corrected old borders (out12/old/&lt;st>_z.pkl) → out12/x14/pre15.pkl |
| `cand15` | Second opinion: politicians who stood in the last elections on the old borders and the first on the new ones |
| `link15` | Every seat's earlier results again: 1974-2008 by official seat number on the lined-up old map, before that by name; then the corrections found by hand |
| `w15h` | Write the corrected election history (assembly + Lok Sabha) and put the Sopore / Uri outlines right. Always starts from bak12/data |
| `ls15` | Lok Sabha history once more: the earlier seat is the one most of today's people lived in (corrected old borders), unless the seat kept its name; starts from re13/h/ls.json, writes re13/h15/ls.json |
| `put15` | The earlier seat on every seat's page: how many of today's people lived there (by people, no longer by area). From re13/h → site/data |
| `held` | Small file for the years ruler: who won each of today's seats, election by election since 1972, and the real make-up of every Lok Sabha |
| `fam` | One party, several codes in the source |
| `houses` | The make-up of every House as elected, by party: Lok Sabha since 1952, each state's assembly since 1967 |

### Seats before 2008: `old-borders/`

The open map of the old seats draws some of them beside their true place. These scripts find those seats, put them right and share out the people between old and new seats.

| Script | What it does |
| --- | --- |
| `old1 up …` | The seats before the last redrawing on the grid of today's seats → out12/old/&lt;st>_o.pkl |
| `oldpc` | Which old Lok Sabha seat every old assembly seat belonged to → out12/old/pc.pkl {code: ({ac: pc}, {pc: name})} |
| `oldpc3` | Lok Sabha seat of every old assembly seat from three clues: place, the source's own number, and seats numbered in a row → out12/old/pc3.pkl |
| `oldpc4` | Corrections by hand (seats numbered in a row, equal number of seats in every Lok Sabha seat) → out12/old/pc4.pkl |
| `oldls` | Who won the old Lok Sabha seats, by the numbers of the old map → out12/old/ls_h.pkl {st: {no: [[year, party]]}} |
| `oldanc` | Polling places, towns and today's seats that carry its name → out12/old/anc.pkl |
| `oldchk` | Do the people counted inside every old seat fit its registered voters at the last election on those borders? |
| `oldname` | Does the town a seat is named after lie inside its old shape? lists seats whose town lies in another seat's shape |
| `oldperm` | Are some old shapes stored under each other's names? names go to the shapes whose people and towns fit them, only where that helps clearly |
| `oldsh` | Which old seats does the open map draw beside the place they are named after, and how far must they move? → out12/old/shift.pkl |
| `oldbal sk` | The open map of the old seats draws many cities too small or a little beside their place. Every seat whose people of 2011 |
| `oldbal3 tr` | Like oldbal.py, and the seats that the open map draws beside the place they are named after (oldsh.py) are first moved there |
| `mix up` | Where names and politicians fit the open old map clearly better than the corrected one, and the voters allow it, the open map stays as it is |
| `dis15 ml mp ka br tn tr as uk up` | The seats before 2008 kept to the districts of their time. today's district → district(s) of 1976; an old seat belongs to one of them (numbers run district by district) |
| `old2 sk ga` | Grid of the old seats → outlines → out12/old/&lt;st>.topo.json |
| `old3 sk ga` | The seats before the last redrawing, with their winners and with the people they gave to today's seats → site/data/old/&lt;st>.json |
| `old4` | Puts the old Lok Sabha seats (numbers, names, winners) into the files of the old seats and copies them to the site |
| `old5` | The old seats as the site needs them: people shared between old and new seats (assembly and Lok Sabha), old Lok Sabha winners, |
| `run-all` | The last steps for the seats before 2008, in their order |

### Villages, councils, wards and streets: `villages/`

The largest part: one file for every district, with outlines, council results and census figures. `w0` to `w9` made the first version for all of India, `rb13` to `upd13` corrected the districts, `nm1` and `nm4` corrected people's names.

| Script | What it does |
| --- | --- |
| `v0 .` | Prep: polygons + GP membership for UP, Bihar |
| `v1 .` | Link gram panchayat winners to village-layer GPs, per district (UP 2021/2015, Bihar 2021/2016) |
| `v2 .` | The same for Bihar: council heads of 2016 and 2021 to the villages → out/v2.pkl |
| `v3 . site` | First edition for Uttar Pradesh and Bihar: village outlines with council, ward and town results |
| `v4 . site` | First district map: outlines from the villages → data/local.json |
| `w0 .` | All-India polygons + membership → out/all.pkl |
| `w1 .` | District labels (all states), centroids → out/w1.pkl |
| `ro` | Romaniser: learned word pairs first, then rules |
| `w2 .` | Council results for states outside UP/Bihar, keyed by council code → out/w2.pkl; romaniser → out/ro.pkl |
| `w3 .` | City ward shapes + ward winners → out/w3.pkl {tv: dict(n,L=[[no,name,geom]],win={no:[name,party,votes]},wy)} |
| `val4 .` | Does the council placed on each UP/Bihar village agree with the independent code bridge? |
| `ov1` | Which parts of the open street map (Overture) lie over India → out/ov_groups.pkl |
| `ov2 .` | The streets inside India, part by part → out/rd/*.parquet |
| `w5c . bin` | Streets: 1/8-degree cells, varint-coded, gzipped, packed along a Hilbert curve → site/r/N.bin + out/roads.json |
| `w4 . …` | District files, all India: out/w/&lt;slug>.json.gz + out/didx2.json + out/vall2.geojsonl |
| `w6 . site` | National district layer + village packs + manifest |
| `w6b . site pack` | National district layer + village packs + manifest |
| `w7 . site` | Repack as JSON arrays of base64 strings: roads.json {cell:[pack,ix]}, local.json f=[pack,ix] |
| `link` | Generic council linker: rows (district, block, council) → council code, by exact then close spelling inside the matched districts |
| `w8 .` | Kerala 2025 and West Bengal 2018 council members → out/w8.pkl {code:{st,w:[[no,name,votes,ward,party]],wy}} |
| `w9a .` | Village code + council code for every map area of every district file → out/key.pkl {slug:(tv[],gpcode[])} |
| `ml` | Malayalam to English letters |
| `klw .` | Kerala ward polygons + 2025 members → out/klw.pkl {'g':{code:[name,wards]},'t':[(district,name,wards)],'x':unplaced}; wards=[no,name,winner,party,votes,geom] |
| `pbp .` | Punjab 2024 sarpanches from gazette text: a page counts only when its council, name and office columns line up |
| `xr` | Words and their places on a page, from the text layer of a scanned gazette |
| `pbx .` | Punjab 2024: sarpanch and panches from word positions → out/pb24.pkl [(district,block,council,name,res,[[ward,name]])] |
| `pbm .` | Merge the two printings of each Punjab district, link councils → out/n_pb.pkl |
| `hpx .` | Himachal 2026: council, head (names only; addresses and phone numbers are never kept) → out/hp26.pkl |
| `gtx .` | Goa 2022 (sarpanches, members) and Tripura 2024 (pradhans) → out/n_ga.pkl, out/n_tr.pkl |
| `upt .` | Uttar Pradesh towns 2023: chairs of the municipal boards and town panchayats, joined to the towns of the map → out/upt.pkl |
| `newcouncils` | All newer council results in one list (Punjab, Goa, Tripura) → out/new.pkl |
| `eg` | Ministry list (eGramSwaraj, Oct 2026) + Karnataka portal → out/eg.pkl {lgd code: (head, woman?, [[ward,name]..], src)} |
| `w9 .` | Final district files: compact binary geometry + census columns + newest council data → out/w9/&lt;slug>.gz, out/didx9.pkl |
| `towns .` | Earlier town elections → out/towns.pkl {slug:[{n,k,t or None,y,w:[[ward,name,party,votes,wardname]],p:[year,name,party,votes]}]} |
| `since1 .` | Village facts after 2011 from SHRUG 2.2: Mission Antyodaya 2020, PMGSY roads, VIIRS lights → out/since.pkl (one row per shrid) |
| `since2 . site` | Post-2011 facts per census place (out/s11.pkl) and totals per seat, Lok Sabha seat, district, state, India (out/s11agg.pkl) |
| `since3 . site` | Later facts per district → out/x/&lt;slug>.gz; header JSON + byte columns |
| `since4 . site` | Totals of the later facts for every seat, Lok Sabha seat, district, state and India → data/since.json; packs → e/N.json; index in local.json; squeeze plain tables |
| `r4n . re13` | Totals of the later facts for every seat, Lok Sabha seat, district, state and India → data/since.json; packs → e/N.json; index in local.json; squeeze plain tables |
| `dplan2` | Right district for every place: the government's list first, else the 2011 sub-district → out12/dplan.pkl |
| `dplan3` | Which places go to another district: the list of moves → out12/moves.pkl |
| `mvchk` | Which moves are certain (2011 district), which need a second look |
| `dplan4` | Last selection of the moves: leave out what belongs to Andhra Pradesh's new borders of January 2026 (our map has the borders before) and what the household list contradicts; put places of newer districts back into the right parent |
| `rb14` | New keys, town elections with new places → out/key13.pkl, out/towns13.pkl; checks that no place is lost or doubled |
| `rb13 mh-thane …` | Rebuild every district file that gives or gets places → out/w13/&lt;slug>.gz, out/key13/&lt;slug>.pkl |
| `dun13 fin` | Outlines of all districts from the corrected files → out/dun13.pkl → out/local13.json |
| `w9n . mh-thane mh-palghar` | Final district files: compact binary geometry + census columns + newest council data → out/w9/&lt;slug>.gz, out/didx9.pkl |
| `since3n . site mh-thane mh-palghar` | Later facts per district → out/x/&lt;slug>.gz; header JSON + byte columns |
| `fixpk` | District files: city areas that carried a small neighbour's name join their city; Delhi's city is cut along the districts of its seats |
| `upd13 geo` | Put the corrected district files into the packs at the same places, and the new counts into the district layer |
| `ldfix` | Lakshadweep: islands too small to see keep a little mark |
| `cbfix` | Cooch Behar's village file: the unsurveyed enclaves that lie in Bangladesh since 2015 go, those inside India stay |
| `bhad` | Bhadrachalam town (place 579086, 50,087 people) goes from Andhra Pradesh to Telangana in the seat map, the district map and both village files |
| `d11n` | The 2011 census district (or districts) that each district of the map comes from: number and name of the official table |
| `vf` | Read and write a district's village file (d/&lt;n>.json[i]) |
| `nmq` | English dictionary words inside persons' names of the village files |
| `nmq2` | The same list by hand: English words that stand for a Hindi name, and what the name should be |
| `cv2 0` | Councils on the site → au/cvx.pkl {state: [(district, council, latest, earlier, members, year of members, office)]} |
| `nm1` | Every Hindi name in the sources with the spelling it got → per state: old full spelling → {Hindi names} |
| `nm4 0` | Corrected names: name(state, old, votes); clean(state, name) for entries that are no names |

### Census figures: `census/`

The figures of the places are added up and checked against the official totals. Growth from 2001 to 2011 is shown only where it can be proved.

| Script | What it does |
| --- | --- |
| `cj` | Census rows joined to the places of the map → out/cj.pkl |
| `wg` | The growth 2001-2011 that the encyclopedia states for every district, with its wording → au/wg.pkl |
| `ct2` | The census's own list of villages and towns: which places it counted as towns → au/twdir.pkl |
| `p01` | People of 2001 and 2011 in the same places, by district → au/p01.pkl |
| `dist` | People counted in the atlas, grouped by the district of 2011, against the census's own district totals |
| `gcheck` | Growth 2001-2011 of the places, summed by the districts of 2011, against the growth stated for the district |
| `hist` | Older census totals of the districts, from the same pages → au/hist.pkl |
| `g3` | Growth 2001-2011: three readings of every unchanged district (district table of 2001, growth stated in print, sum of its villages and towns) |
| `wg2` | The same for the districts that could not be read the first time → au/wg2.pkl |
| `g4` | Growth 2001-2011 of the split districts, from what the unchanged ones leave → au/g4.pkl |
| `g5` | Match the growth stated for a district with the 2011 people it speaks of |
| `g6` | Compare the sum of the places of every district of 2011 with the growth stated for it |
| `ac2ls` | The Lok Sabha seat of every assembly seat → au/ac2ls.pkl |
| `cen2` | Census.json, first step: (1) places without a village record were counted as towns by the census, (2) Bhadrachalam town belongs to Telangana |
| `since5` | Since.json: the yes-or-no answers of 2011 and 2020 compared in the same villages; places the census counted as towns (no village record) are left out |
| `fixcen` | Census.json: the census's own totals for India, the states and the unchanged districts; growth 2001-2011 only where it can be proved |
| `rel` | Religion: the seat figures on the site against the census's district counts |
| `relout` | Data/rel.json: religion by the census's districts (exact counts), and the districts in which the people of each seat live |

### Development: `development/`

Roads, railways, airports, ports, power, mines, industry, tap water and bank accounts. `src15` is the list of sources used by the site.

| Script | What it does |
| --- | --- |
| `topo` | Reads a TopoJSON file: properties and outline of every shape |
| `pmjdy` | Bank accounts by state from the scheme's own page (Jan Dhan) → out/pmjdy.json |
| `now1` | Bank accounts by state (Jan Dhan, 2026) and people of 2011 |
| `tap1` | Tap water by district (Jal Jeevan Mission): the ministry's districts joined to those of the map → out/tap.pkl |
| `tap2` | The districts that could not be joined by name, by hand; result into data/now.json |
| `jjm` | Independent check: rural households by district (Jal Jeevan Mission, December 2026) against the villages we count to it |
| `dv1` | Which parts of the open map (Overture) hold power plants, mines, airports, ports → out/dv/*.pkl |
| `dv2 lu` | Loads those parts → out/dv/*.parquet |
| `dv4 0` | Loads roads and railways → out/dv/seg/*.parquet |
| `dv6` | Motorways, national highways, railways and metro lines by district → out/dv/lines.pkl |
| `dv7` | Power plants, mines, airports and ports as points with district → out/dv/pts.pkl |
| `dv8` | Clean single lines for display: dual carriageways and double tracks collapsed to one |
| `rbip 23587 …` | Reads tables of the Reserve Bank's handbook |
| `wt3 dl8/Urban_rail_transit_in_India.txt …` | Reads the tables of an encyclopedia page |
| `dv9` | Everything of the Development map into one file: roads, railways, airports, ports, power, mines, chips, industry → data/dev.json |
| `dv10` | The lines for the map, simplified and packed → data/devl.json |
| `fl1` | Long unbroken routes for the moving pictures: highways, railways, metro, rivers |
| `dev15` | Corrections to the development data, each with its source |
| `src15` | One list of sources for the whole site: key → (name, what and when, link, kind) |
| `met` | Metro stations of the open map: duplicates joined, open or being built, compared with the published lists; the newest Jan Dhan figures by state → `data/metro.json`, `data/now.json` |

### Rivers, dams and tunnels: `rivers/`

The dams follow the government's register of December 2025. The tunnels are the known ones, together with those of the open map that have a hill above them.

| Script | What it does |
| --- | --- |
| `riverlines` | Rivers of India-WRIS: lines simplified → rv/rivers.pkl |
| `rv1` | Main stem of every river, ordered; both ends described so that the direction can be decided |
| `rv2` | Which way each river runs: a bigger river or the sea at one end, and the angle at which its side rivers come in |
| `rv3` | Names, order of size, dams on each river, and pieces by district |
| `rv4` | Everything into one small file: rivers by district, dams, tunnels |
| `dm1` | Dams, weirs and barrages of the open map over India |
| `dm2` | Dams of the open map with name, river and district → rv/od.pkl |
| `dm3` | Large dams by state as the government counted them in 2023 → rv/off23.pkl |
| `dm4` | Dams of the older list matched with those of the open map → rv/mapdam0.pkl |
| `tn1` | Tunnel pieces of roads and railways on the open map → rv/tseg.pkl |
| `tn2` | Tunnels in India from the mapped roads and railways: pieces joined into whole tunnels |
| `tn3` | Is there a hill above each mapped tunnel? heights: AWS Terrain Tiles (SRTM and others), zoom 12 |
| `tn4` | The names of the tunnel pieces, with the stretch each name covers |
| `tn5` | All real tunnels of the open map: pieces with their own names → whole tunnels → hill above → twin tubes paired → matched with the known ones |
| `tn6` | Join the mapped tunnels with the 68 known ones |
| `places` | Villages and towns with 150 people and more, as points → rv/vp.pkl |
| `tn7` | The full tunnel list: known ones (official lengths and years) + every mapped tunnel with a hill above it |
| `dams` | The dam list: names tidied, wrong heights left out, and what has been built or begun since |
| `tun` | Tunnels: name, kind (0 road 1 rail 2 metro 3 water), lon, lat, km, status, year, share bored, text, source key |
| `more5` | Dams and tunnels that the lists leave out, read from the open map |
| `rv5` | Everything into one small file: rivers by district, dams, tunnels |
| `nd4` | The government's register of large dams (December 2025) read and tidied → rv/nd.pkl |
| `nd5` | The register paired with the older list, by name, state, height and year → rv/ndm.pkl |
| `nd12` | Pair the register with the older list again: code, name, place, district, height and year are weighed together |
| `dams2` | The dam list from the government's own register (National Dam Safety Authority, December 2025), |
| `rv6` | Everything into one small file: rivers by district, dams, tunnels |

### Voter rolls: `voters/`

Totals by seat and district before and after the revision of 2025–26.

| Script | What it does |
| --- | --- |
| `vr1` | Voter rolls before and after the revision of 2025-26, by seat |
| `sd` | District of every assembly seat → seat_district.json |
| `pp` | Adults by state, from the official population projections (pop/rep.txt is the text of the report) |
| `vr3` | Voter rolls by seat and district into data/rolls.json |
| `rollm ts` | Reads voter totals by seat from Telugu newspaper pages: letters and spellings |
| `p_roll` | Final rolls by seat for Andhra Pradesh and Telangana, seat by seat where known (from fin.py) → site/data/rolls.json; bak10/rolls.json is the file as vr3 left it |
| `rolls15` | Official totals of the final rolls by state, from the reports named in src15 → rolls15.json |

### States since 1950: `states/`

Which state every seat of today belonged to at each redrawing of the map.

| Script | What it does |
| --- | --- |
| `stt50` | Today's assembly seat → its state on 26 January 1950 |
| `states` | Every assembly seat (and the Lok Sabha seats without an assembly) → its state at each stop, 1950 to today |
| `states2` | Colours, names, label places → data/states.json |
| `states3` | data/states.json from out13.json + out13b.json, with the words for each stop |

### Cutting the data for the website: `pages/`

The last step. These are the only scripts that read or change the website itself.

| Script | What it does |
| --- | --- |
| `chunk site .. d` | Cuts the big data files into small pieces: one per district, per street square and per state |
| `verify site .. d` | Compares every village, street and border of the pieces with the files they were cut from |
| `recount` | Counts the councils with a named head in the finished district files → data/local.json |
| `cut` | The three typefaces, cut down to the characters of the site → out/*.woff2 (fonts/ of the website) |

### The map of the first page: `cubes/`

| Script | What it does |
| --- | --- |
| `base`, `base4` | Which squares lie in India, with their seat and district (squares of about 23 km for phones, about 12 km for computers) |
| `grid`, `grid4` | People (census of 2011) and night light (2023), added up from villages and towns to the squares |
| `turbines1`, `turbines2`, `turbines3` | Wind turbines and metro stations from Overture Maps (December 2026): find the parts of the files over India, read them, keep what is needed |
| `dist` | The district borders as the page draws them |
| `elevation` | Heights of the land from [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/), zoom 7 → work/heights/ |
| `cube` | Everything together → data/cube.bin (phones), data/cubef.bin (computers), data/lines.bin (borders, rivers, roads, railways, lakes) and data/relief.webp (the shaded land) |
| `heights` | How high each river runs from its spring to its mouth, written into data/rivers.json, and data/height.webp for the relief in the stories |

### Poverty, schooling, health and colleges: `people/`

Run from the main folder, in this order, e.g. `python3 tools/people/mpi1.py`. `work/local.json` is `data/local.json`, unpacked with `shared/pk.py`. The last script writes `data/life.json`, exactly as it is on the site.

| Script | What it does |
| --- | --- |
| `dm` | Finds the district of the atlas for a name in the survey. The other scripts use it |
| `mpi1` | Poverty by district, read out of the report of NITI Aayog |
| `people` | The health survey of 2023–24 and 2019–21 and the poverty figures, put on the districts of the atlas. Newer districts take the figure of the district they were cut from |
| `people2` | Adds the states in four surveys since 2005 → data/life.json |
| `inst`, `inst4` | The institutes of national importance with their places, and four places moved after a look at the open map → data/life.json |
| `more` | The school test of December 2024 by district, the people killed on the road, electric vehicles and air passengers → data/life.json. Reads `pk24.csv` (PARAKH), `acc.csv` and `accm.csv` (road deaths by state and by vehicle), `fuel.csv` (VAHAN) and `air.csv` (passengers) of the [India Data Portal](https://ckandev.indiadataportal.com/), saved in `work/lang/` |
| `lf1` | A look at the ranges of the figures, to find misread ones |

### Rain, storms, earthquakes, forests, fields, tigers and heritage: `nature/`

Run from the main folder, in this order. The last two write `data/nature.json`, `data/rain.json`, `data/rain.webp` and `data/monsoon.webp`, exactly as they are on the site.

| Script | What it does |
| --- | --- |
| `imd` | Loads the rain of every day on a grid of 0.25°, 1991 to 2025 (890 MB) |
| `rain` | Adds the days up to months → work/more/rain.npz |
| `power` | Loads the monthly rain of NASA POWER, for the check |
| `qc`, `qc2` | Compares every point of the rain grid with its surroundings and with NASA’s record → work/more/qc.npz |
| `storm`, `lists`, `fsi1` | A first look at the cyclones, the lists of tiger reserves and heritage sites, and the forest tables read out of the report |
| `nature`, `nature2` | Cyclones, earthquakes, forests, tiger reserves and heritage sites, put on the map |
| `nature3` | The rain without the points that fitted neither their surroundings nor NASA’s record: averages, districts, states and the two pictures |
| `land` | Where each cyclone crossed the coast, and on which day |
| `villages` | Every village of 2011 with its place, its district of today and its sown land |
| `fields` | Crops by district and season, fruit and spices by state, sown and watered land → `data/fields.bin` (one dot for 5,000 hectares) and `data/fields.json`. The tables of the India Data Portal lie in work/lang: `upag.csv`, `apy.csv`, `irr.csv`, `cls.csv`, `hort.csv` |
| `wells` | Depth to water in 17,118 observation wells, four seasons a year from 2013 to 2020 → `data/wells.bin`, `data/wells.json` and one file of names and readings for each state in `data/w/` |

### Polling booths: `booths/`

Run from the main folder, e.g. `python3 -I tools/booths/a2.py 2024 up,ga`. The two tables of [SAGE](https://doi.org/10.7910/DVN/YGJR1L) (India 2019 and 2024) go to `work/sage/`; the official votes of every candidate of 2019 and 2024 ([India Data Portal](https://ckandev.indiadataportal.com/dataset/loksabha-general-election-results), from the Commission's statistical reports) go to `work/more/ls24c/j2019.json` and `j2024.json`; `site.json` (official results), `acpoly.json` (seat outlines) and the Election Commission's station list of 2017 are taken from the site and the earlier steps.

| Script | What it does |
| --- | --- |
| `a2` | One file for each state and year: every booth with the votes of every candidate |
| `m2` | Which assembly seat and Lok Sabha seat a part of the table belongs to, by name, place and candidates |
| `l1` | Where each booth stands: official place, place found by name, or estimated |
| `pk` | Leaves out rows that cannot be right and writes the packs `b/<state><year>.bin` |
| `ix` | The index `b/i<year>.json` and the picture of the whole country |
| `ck` | Reads the packs as the page does and compares them with the table |
| `tr`, `sc` | Booth names written in Indian scripts, spelled in English; the states' short names |

The years before 2019 and the Vidhan Sabha elections came later and from many places, so they have their own chain (folders `work/booth/` and `work/b14/`):

| Script | What it does |
| --- | --- |
| `ccget`, `orgx` | Fetch copies of Form 20 sheets: from the public web archive Common Crawl, and out of the archives of Orgpedia |
| `f20`, `f20b`, `f20c` | Read the numbers off a sheet by the place of the words on the page, also from pages scanned sideways |
| `hdr`, `kd` | The names printed over the columns; Hindi typed in the old Kruti Dev font |
| `tn9` | The sheets of Tamil Nadu of 2009, counted round by round, in five layouts |
| `segs`, `split`, `mend` | Files that hold several assembly seats; numbers broken in two |
| `off` | The official results of Lok Dhaba (Trivedi Centre for Political Data) for the check |
| `mt` | Which column is which candidate: by name and by the official sums |
| `cv`, `vs` | The same for tables others have already typed or read (DataMeet, Raphael Susewind, india-boothresults, SAGE) |
| `samebooth 2019v od` | Where both houses were elected on one day, the booths of the state election take name and place from the Lok Sabha set, if the number of votes agrees |
| `l2`, `pk2`, `ix2` | Place, pack and index, as `l1`, `pk` and `ix`, with a line for every election: `2014`, `2010v` and so on |
| `seqpl`, `all` | Booths of which only the number is known: the lists of two elections of a seat are laid side by side, booths known in both show how the numbers moved. Tested on hidden booths: half of them come out within 1 km of the right place, three quarters within 3 km; `all 2024 2019 v` places and packs whole years |
| `hist` | Every election of a seat side by side: how many booths each party led → `b/h/<state>.json`. Run it after `ix2` |
| `sets`, `cohere` | Booths without a name are placed by their number or their order in a list. Which list suits an election: the one after which neighbours on the map vote most alike |
| `acc`, `strays` | How far off an estimated place is; places that fall outside their state |
| `pair`, `mz09` | Typed sheets whose rows stand on two lines or run over two pages; the first four seats of Mizoram, 2009 |
| `names`, `allpk` | Party codes and their full names; packs every election again |
| `cmp`, `weak` | One seat page by page beside its official result; the seats that fall short of it |
| `ds`, `el`, `openpages`, `offices`, `ls`, `fetch`, `bulk` | Look for Form 20 sheets on the sites of the districts and the election offices, and fetch them one after the other |
| `chain`, `up` | Some offices leave out a certificate in the middle of the chain: it is fetched from its issuer, and the whole chain is checked |
| `split_kind`, `pyheads`, `py09`, `fixpy`, `ut2` | Typed and scanned sheets apart; one file for a whole small state cut into its seats; Puducherry 2009; Daman and Diu |
| `mhset`, `mhtyped`, `mhid`, `mhjoin` | Maharashtra 2024, from the sites of eleven districts: which seat a sheet belongs to follows from its sums |
| `orgap`, `orgap2` | Andhra Pradesh 2014: seats taken from the tables of [Orgpedia](https://github.com/orgpedia/ap-form20) |

Many sheets are scans. A small reader of printed digits, trained on scans whose numbers are known from a typed copy, reads them. A row is kept only when its votes add up to the total printed on the sheet, with at most one cell worked out from that total; everything else is left out and counted as not readable (folder `work/ocr/`):

| Script | What it does |
| --- | --- |
| `grid` | Straightens a page, finds the lines or the rows and columns of the table, cuts out the cells |
| `collect`, `collect2`, `train`, `export` | Digits with a known value from scans and printed fonts; training; the reader as an ONNX file |
| `net`, `pp` | Reads the cells; a ready-made reader (RapidOCR) used as a teacher at the start |
| `sheets KEY` | Reads all sheets of one election: turn, layout, sums, sub-totals, postal votes, pages scanned twice |
| `rounds`, `tmpl` | Sheets written round by round; pages with broken lines, read with the columns of the best page |
| `addpar KEY n,n` | Sheets that arrived later, four at a time, added to the ones already read |
| `addscan`, `again`, `renum` | Single sheets once more; the weak seats once more; the numbers of the booths |
| `heads`, `perseat` | Which seat each page of a district's file belongs to, and one file for each seat |
| `wanted`, `drift`, `drift2` | Sheets of which few rows could be proven, read again with the number of candidates in hand; sheets without lines whose columns stand higher or lower than their neighbours |
| `big KEY width n…` | Very small print, read at almost the full size of the scan |
| `twopage` | Scans whose candidates stand on two pages: the left half and the right half, which has the total, are put together row by row |
| `frontnum`, `seqnum`, `fillps`, `numchk` | The numbers of the booths: the narrow columns in front, read on their own; which column counts up best; lines whose number is hidden; a check against the printed ones |
| `postal`, `dropend`, `twice`, `twiceraw` | Lines that are no booths go out: postal votes, counting rounds, rows read twice |
| `two`, `near`, `gapcol`, `wide`, `again1` | Digits that run into the lines; rows on uneven lines; a column that was not printed; sheets over several pages side by side; single sheets once more |
| `halves`, `joinrows`, `miss`, `merge` | Typed sheets whose columns go on over a second run of pages or whose rows are broken in two; what is still missing; putting the parts together |
| `skew`, `skall`, `skmerge`, `jw`, `wb22` | Word lists of tilted pages and of tables on their side (Andhra Pradesh, 2014); one table for all seven segments of a Lok Sabha seat (West Bengal, 2014) |

A sheet can be read without a mistake and still be shown in the wrong place. These checks look for that:

| Script | What it does |
| --- | --- |
| `dupe`, `soft`, `size` | Two seats of one election with the same booths, also when the copy was read badly; seats of which only the totals had been read |
| `whose`, `dup5` | Is every sheet filed under the right seat? Order, size and party shares of the booths beside another election of the same state |
| `wrong` | What was found that way: sheets taken out or moved to the seat they belong to |
| `swapraw`, `reorder` | More votes in the booths than in the final result cannot be: seats whose columns fit the official votes better in another order, and the exchange. Found the first three of Balrampur (Bihar, 2025) and the first two of Rapar (Gujarat, 2022) in each other's place |
| `closeraw`, `closeballot`, `wideclose` | Candidates so close to each other that the sums cannot tell their columns apart; what the order on the ballot paper says about them |
| `txtnames`, `txtfix`, `swapnames` | The names printed over the columns of sheets with real text against the candidates the columns were given to, and the exchange. Put right, among others, the two leaders of Tirunelveli (Tamil Nadu, 2016) |
| `pagenum`, `pagenum2` | The last line of a page stands under the words "Page 2 of 9": rows in which the page number had been taken for the first candidate's votes |
| `roundraw`, `dropraw` | Rows that are the sum of the rows before them (counting rounds, page totals) go out of the finished files |
| `over` | Named candidates with more votes in the booths than in the final result |
| `ballot` | Do the columns follow the ballot paper (recognised parties first, by the alphabet of the state)? In a seat of which only a part is there, two candidates of like strength can be taken for each other |
| `colnames`, `nmfix` | Reads the names printed over the columns of a scan and puts the columns right |
| `undecided`, `order`, `recol` | Seats in which two candidates could change places without any sum rising above the official one; the columns in the order of the ballot paper, for sheets in Hindi; the correction in the finished tables |
| `sameday`, `sums` | Lok Sabha and state election of one day side by side; the sum of all booths beside the official result |
| `cand`, `candv`, `cand2` | Every candidate of a seat beside the official votes: Lok Sabha 2019 and 2024 (votes of the machines and postal votes apart), all other elections; what stands above the official votes |
| `pre`, `twice`, `serial`, `const`, `up17fix` | First pass over the finished tables: counting rounds, booths that stand twice, columns with running numbers instead of votes; Uttar Pradesh 2017, where the source gives the turnout of every booth |
| `slip`, `fixls`, `fixraw`, `numfix` | Rows whose numbers slipped into a neighbouring column, printed totals inside a row, wrong names over a column. A change is made only if it takes away votes that stand above the official result. `fixraw` writes the corrections, `numfix` after it takes apart booth numbers that were glued to a serial number |

### Background colours: `look/`

`python3 tools/look/grounds.py` works out the flat grounds of the site (cream, peach, orange, pink, teal, two blues, purple and navy, each with a dark partner) with the text, card and map colours that go with them, checks that every text stands out enough from what lies behind it, and puts them into `style.css`. Nothing is written if one contrast is too weak. Which part of the site has which ground stands in `app.js` (`GDV`, `SCN`) and at the top of `index.html`.

### Shared helpers: `shared/`

Used by the scripts above, not run by themselves.

| Script | What it does |
| --- | --- |
| `pk` | Reads and writes the site's packed files |
| `spl` | Few control points whose soft curve (the way the site draws a border) stays within tol of the true line |
| `val7u` | Letters and numbers of the packed files |
| `rbdeco` | Reads the outlines of a packed district file |
| `tl` | Hindi / Marathi word → English spelling: is a given spelling possible, and what should it be? |
| `tl2` | Final reading of a Hindi name: keeps the spelling in use when it fits the Hindi letters, otherwise writes it by rule |
| `ml2` | Malayalam names in the usual English spelling (rules of ml.py, with the letters and the common names put right) |
| `geo` | Outlines of the states and districts, and distances |
| `nd6x` | Other spellings of district names in the register |
| `nd10x` | How far a dam lies from the place its name speaks of |
| `fin` | Final voter rolls (22 December 2026) by assembly seat, Andhra Pradesh and Telangana, read from district pages of the press |

### Research, open data and search: `research/`

Lasting numbers of seats, election trends, the look back to 1991, older districts, the open tables in `api/v1/`, the search over villages and booths, and the figures behind the page of a booth.

| Script | What it does |
| --- | --- |
| `api1.py` | election results since 1952 as open tables, with a lasting number for each seat of each period |
| `api2.py` | open tables of the seats of today, voters of 2024, party results, elections added up, 1991 to 2011, district history |
| `api2b.py` | fills reservation where a source table had none |
| `api3.py` | list of the open tables (index.json) and the data guide |
| `ind.js` | every measure the atlas shows, as the page works it out, as tables |
| `trend.py` | adds up every election by state and party |
| `trend2.py` | second part of the script above |
| `trend3.py` | second part of the script above |
| `trendfix.py` | women candidates of years whose tables do not name the sex are unknown, not zero |
| `fixres.py` | corrects 28 impossible or misplaced result rows |
| `hist.py` | censuses of 1991 to 2011, economic censuses and estimates on the borders of today |
| `hist2.py` | second part of the script above |
| `dold.py` | outlines of the districts of 2001 and 2011 |
| `dtree.py` | which district came from which since 1951 |
| `find.py` | search files: villages, towns, former seats and the words in booth names |
| `seatpl.py` | villages and towns of each assembly seat with people and homes |
| `infra.py` | railway stations and village roads |
| `seg15.py` | voters of 2024 by assembly seat from report 15 |
| `seg15b.py` | second part of the script above |
| `v33.py` | checks the Lok Sabha results of 2024 against report 33 |
| `inside.py` | tests seat outlines against the polling places of 2017 |
| `inside2.py` | second part of the script above |
| `dupb.py` | looks for booths that appear twice |
