# The raw files

The raw files are not kept here. They are about 7 GB in size, and they belong to the people and offices that made them. This list says where each one came from and in which folder inside `work/` the scripts look for it. Everything was collected between 23 and 26 December 2026.

A folder called `owner__name` holds the GitHub project `https://github.com/owner/name`.

## Seats and election results

| Folder in `work/` | What it holds | From |
| --- | --- | --- |
| `dl/Marma-Fintech-Organization__india-electoral-boundaries` | outlines of today's assembly seats | GitHub |
| `dl/Divesh-Kumar-Chordia__india-delimitation-map` | census figures by seat, missing pieces of 19 seats | GitHub |
| `dl/skthewimp__india-constituency-maps`, `dl12/jk` | borders before 2008; Jammu and Kashmir before and after 2022 | GitHub |
| `dl/rel/assam.geojson`, `dl/rel/pc2024.geojson` | Assam's seats of 2023, Lok Sabha seats of 2024 | [india-geodata](https://github.com/yashveeeeeeer/india-geodata) |
| `dl/tcpd__tcpd-ld-data-archive`, `dl/tcpd__IndianElectionsDataset_1951-to-1962` | Election Commission results as tables (Lok Dhaba, Ashoka University) | GitHub |
| `dl/in-rolls__eci_results`, `dl/sameerumralkar__india-lok-sabha-results` | results since 2023; a second list of candidates | GitHub |
| `dl13/ps`, `dl13/psx/out.x` | polling stations of April 2017; `out.x` is `out.csv` from the project's `out.zip` | [IndianPollingStations](https://github.com/aaronrudkin/IndianPollingStations) |
| `dl11/pin/164538.x` | India Post's directory of post offices | [pincodes-india](https://github.com/dropdevrahul/pincodes-india), from data.gov.in |
| `dl12/pcs`, `dl12/pb` | places of the PIN codes; PIN areas of six cities | india-geodata and [PincodeBoundary](https://github.com/datameet/PincodeBoundary), both by DataMeet |

## Villages, councils and wards

| Folder in `work/` | What it holds | From |
| --- | --- | --- |
| `dl/rel/villages.parquet`, `dl/rel/shrugv.parquet`, `dl/rel/tv` | outlines and codes of villages and towns, census 2011 | india-geodata |
| `dl/in-rolls__lgd` | Local Government Directory: villages and their councils | GitHub |
| `dl/in-rolls__local_elections*`, `dl5/in-rolls_local_elections*` | results of the State Election Commissions, by state | GitHub, one project per state |
| `dl4/eg` | names from the ministry's eGramSwaraj portal | [egramswaraj](https://github.com/in-rolls/egramswaraj) |
| `dl4/ka.json` | council members of Karnataka | [Panchamitra portal](https://panchatantra.karnataka.gov.in/USER_MODULE/userLogin/loadPanchamitra) |
| `dl3/gz`, `dl3/xml` | gazettes of Punjab, Goa, Tripura and Himachal Pradesh | Internet Archive, collections `in.gazette.*` and `in.goa.egaz.*` |
| `dl2/kl`, `dl2/klw` | Kerala: results of 2025 and ward outlines | [KeralaLSGElection](https://github.com/gnoeee/KeralaLSGElection), [Kerala_Open_Maps](https://github.com/DonLillykuttyThomas/Kerala_Open_Maps) |
| `dl2/nkd98__West-Bengal-General-Panchayat-Election-2018` | West Bengal, council elections of 2018 | GitHub |
| `dl2/Praveen3214__india-village-explorer` | census record of every village (schools, clinics, roads) | GitHub |
| `dl/wards/w.parquet` | city wards | [indian_admin_boundaries](https://github.com/ramSeraph/indian_admin_boundaries), file `LivingAtlas_Wards.parquet` |
| `dl3/*.html` | town chairs of Uttar Pradesh, 2023 | Aaj Tak |
| `out/rd`, `out/dv/seg` | streets, roads and railways | [Overture Maps](https://overturemaps.org/), loaded by `ov2` and `dv4` |
| `words/english-words-2.0.1.tar.gz` | English word list, to find names that a converter had garbled | Python package `english-words` |

## Census

| Folder in `work/` | What it holds | From |
| --- | --- | --- |
| `shrug/`, `dl5/shr` | census 2001 and 2011 by place, Mission Antyodaya 2020, rural roads, night lights | [SHRUG 2.2](https://www.devdatalab.org/shrug_download/), Development Data Lab |
| `dl17/` | district totals of 2011 | GitHub, `nishusharma1608/India-Census-2011-Analysis` |
| `out/dist2011.csv` | census 2011 by district, `india-districts-census-2011.csv` of the project | [India-Census-Map-Explorer](https://github.com/cursed027/India-Census-Map-Explorer) |
| `dl5/DiagnoseYourDistrict_mapthegap` | National Family Health Survey by district | GitHub |
| `dl5/in-rolls_pai` | Panchayat Advancement Index | GitHub |
| `dl15/` | totals of the states | Wikipedia |

## Development, rivers, dams and tunnels

| Folder in `work/` | What it holds | From |
| --- | --- | --- |
| `dl6/` | tap water by district; bank accounts by state | [Jal Jeevan Mission](https://ejalshakti.gov.in/jjmreport/JJMIndia.aspx), [Jan Dhan](https://pmjdy.gov.in/statewise-statistics) |
| `dl8/` | expressways, airports, metro systems, solar parks | Wikipedia; press releases of the Press Information Bureau in `dl8/pib` |
| `dl9/airports.csv` | airports of the world | [OurAirports](https://github.com/davidmegginson/ourairports-data) |
| `dl9/re.txt`, `dl9/rv` | renewable power on 30 September 2026; handbook on states | Ministry of New and Renewable Energy; Reserve Bank of India |
| `rv/wris/` | rivers and the older list of dams | India-WRIS, through india-geodata |
| `dl20/dam.geojson` | register of large dams, December 2025 | [National Dam Safety Authority](https://nwdp.nwic.gov.in/dataset/dam) |
| `rv/nr/` | number of large dams by state, 2023 | Press Information Bureau |
| `rv/ovdam.parquet` | dams and barrages of the open map | Overture Maps, loaded by `dm1` |
| `rv/dem/` | heights of the land | [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/), loaded by `tn3` and `tn5` |
| `dl/ne/`, `dl10/wa/package` | rivers and coasts of the neighbours | [Natural Earth](https://www.naturalearthdata.com/); the second through the npm package `world-atlas` |

## Poverty, schooling, health and nature

| Folder in `work/more/` | What it holds | From |
| --- | --- | --- |
| `mpi/mpi.pdf` | poverty by district, 2015–16 and 2019–21 | [NITI Aayog, Progress Review 2023](https://www.niti.gov.in/sites/default/files/2023-08/India-National-Multidimentional-Poverty-Index-2023.pdf) |
| `nfhs6d/` | the health survey of 2023–24 and 2019–21 by district | [nfhs6-district-data-india](https://github.com/nabinpatra007/nfhs6-district-data-india) |
| `nfhs6/` | the states in the surveys since 2005 | [Pakhare and Joshi, 2026](https://doi.org/10.5281/zenodo.20460014) |
| `wd/` | text of the Wikipedia lists of institutes, tiger reserves and world heritage sites, and their places in Wikidata and OpenStreetMap | [Wikipedia](https://en.wikipedia.org/wiki/Institutes_of_National_Importance), December 2026 |
| `imd/` | rain of every day, one file a year | [India Meteorological Department](https://imdpune.gov.in/cmpg/Griddata/Rainfall_25_Bin.html) |
| `pw/` | monthly rain, for the check | [NASA POWER](https://power.larc.nasa.gov/) |
| `ib/ni.csv` | cyclones of the North Indian Ocean | [IBTrACS, NOAA](https://www.ncei.noaa.gov/products/international-best-track-archive) |
| `eq/eq.csv` | earthquakes of magnitude 5 or more since 1900 | [United States Geological Survey](https://earthquake.usgs.gov/earthquakes/search/) |
| `fsi/v2.pdf` | forest by district, 2023 | [Forest Survey of India, volume 2](https://fsi.nic.in/uploads/isfr2023/isfr_book_eng-vol-2_2023.pdf) |

## Voter rolls

Only totals by seat and district were ever collected, never the names of voters.

| Folder in `work/` | What it holds | From |
| --- | --- | --- |
| `eci/d` | voters by seat before and after the revision of 2025–26 | [ECI Project of S1d Labs](https://labs.s1d.me/the-eci-project) |
| `dl10/` | final rolls of Andhra Pradesh and Telangana by seat | district pages of Eenadu, Andhra Jyothy, Sakshi and Siasat |
| `pop/rep.txt` | official population projections, for the number of adults | [report of 2020](https://archive.org/details/PARI.population-projections-for-india-and-states-2011-2036), text of the scan |

The figures of the other states were read from the reports listed on the Sources page of the site; they stand in `development/src15.py` and `voters/rolls15.py`.

## Typefaces

| Folder in `work/` | What it holds | From |
| --- | --- | --- |
| `src/` | Anek Latin, Mukta and Yatra One, saved as `aneklatin-AnekLatin-VF.ttf`, `mukta-Mukta-Regular.ttf` (also `SemiBold` and `Bold`) and `yatraone-YatraOne-Regular.ttf` | [Google Fonts](https://github.com/google/fonts/tree/main/ofl) |

## For `research/`

- Election Commission of India, Lok Sabha election 2024, statistical reports 15 and 33.
- India State and District Evolution Database, Harvard Dataverse, https://doi.org/10.7910/DVN/D1AGUR (CC BY 4.0).
- DataMeet: outlines of the districts of 2001 and 2011, https://github.com/datameet/maps (CC BY 2.5 India); railway stations, https://github.com/datameet/railways (CC0).
- SHRUG, Development Data Lab, https://www.devdatalab.org/shrug: population censuses of 1991, 2001 and 2011, economic censuses of 1998, 2005 and 2013, consumption and poverty of 2012, PMGSY roads (CC BY-NC-SA 4.0).
