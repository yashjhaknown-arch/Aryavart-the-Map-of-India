# Aryavart open data, version 1

Plain tables (CSV, UTF-8) at fixed addresses. No key, no sign-in, readable from any website.
Start with [`index.json`](https://yashjhaknown-arch.github.io/Aryavart-the-Map-of-India/api/v1/index.json): it lists every table with its columns, rows, size, licence and label.

## Labels
| label | meaning |
|---|---|
| a | Official record: taken from the office that counted or measured it |
| b | Official figures, through tables made by others: typed or read by researchers, slips are possible |
| c | Open map, press or Wikipedia: good for orientation |
| d | Partly an estimate: something was worked out for this atlas; the text says how |

## Tables

### Elections

**All 4,666 seats of today** (`constituencies.csv`, 4,666 rows, label b, free to use, name the source)  
Number, name, reservation, district, middle point, area, voters of 2024, latest winner and the check of the outline.  
Columns: `seat_id`, `site_id`, `level`, `state_code`, `state`, `seat_no`, `seat_name`, `reserved_for`, `lok_sabha_seat_id`, `district`, `people_2011`, `longitude`, `latitude`, `area_km2`, `registered_voters_2024`, `latest_election`, `winner`, `winner_party`, `polling_places_within_500m_pct`, `outline_confidence`, `page`

**Seats of every period since 1952** (`constituencies-historical.csv`, 25,504 rows, label d, free for non-commercial use, name TCPD and the Election Commission)  
Each seat of each set of borders with its lasting number and the seats of today it lives on in.  
Columns: `seat_id`, `level`, `state_code`, `state`, `first_election`, `last_election`, `seat_no`, `seat_name`, `other_spellings`, `reserved_for`, `elections`, `seats_today`, `link`

**Lok Sabha results, 1952 to 2026** (`lok-sabha-results.csv`, 9,648 rows, label b, free for non-commercial use, name TCPD and the Election Commission)  
One row for each contest, by-elections too: voters, votes, turnout, the first three candidates and the margin.  
Columns: `seat_id`, `state_code`, `state`, `year`, `month`, `by_election`, `seat_no`, `seat_name`, `reserved_for`, `seats_in_constituency`, `registered_voters`, `valid_votes`, `turnout_pct`, `candidates`, `winner`, `winner_party`, `winner_votes`, `second`, `second_party`, `second_votes`, `third`, `third_party`, `third_votes`, `margin_votes`, `margin_pct`, `source`, `confidence`

**Every election added up** (`elections.csv`, 983 rows, label b, free for non-commercial use, name TCPD and the Election Commission)  
Turnout, middle margin, close seats, candidates and women elected, by state and year.  
Columns: `level`, `state_code`, `state`, `year`, `month`, `seats`, `turnout_pct`, `median_margin_pct`, `seats_won_by_under_5_pct`, `candidates`, `women_candidates`, `women_elected`, `registered_voters`

**Party results** (`party-results.csv`, 6,995 rows, label b, free for non-commercial use, name TCPD and the Election Commission)  
Seats, share of votes and seats fought of each party in each election.  
Columns: `level`, `state_code`, `state`, `year`, `month`, `party`, `seats_won`, `vote_pct`, `seats_fought`, `seats_in_all`

**Voters by seat, 2024** (`voters-2024.csv`, 4,651 rows, label a, Election Commission of India)  
Men, women, third gender and votes on the machines, for assembly seats and Lok Sabha seats.  
Columns: `site_id`, `seat_name`, `men`, `women`, `third_gender`, `service_voters_included`, `registered_voters`, `votes_on_machines`, `source`, `confidence`

### People and places

**1991, 2001 and 2011 on today’s borders** (`census-1991-2011.csv`, 5,446 rows, label d, CC BY-NC-SA 4.0 (SHRUG))  
Reading, women at work, farming, jobs and more for India, states, districts and seats.  
Columns: `level`, `site_id`, `name`, `people_1991`, `people_2001`, `people_2011`, `literacy_pct_1991`, `literacy_pct_2001`, `literacy_pct_2011`, `women_literacy_pct_1991`, `women_literacy_pct_2001`, `women_literacy_pct_2011`, `girls_per_1000_boys_0_to_6_1991`, `girls_per_1000_boys_0_to_6_2001`, `girls_per_1000_boys_0_to_6_2011`, `scheduled_castes_pct_1991`, `scheduled_castes_pct_2001`, `scheduled_castes_pct_2011`, `scheduled_tribes_pct_1991`, `scheduled_tribes_pct_2001`, `scheduled_tribes_pct_2011`, `women_who_work_pct_1991`, `women_who_work_pct_2001`, `women_who_work_pct_2011`, `main_workers_in_farming_pct_1991`, `main_workers_in_farming_pct_2001`, `main_workers_in_farming_pct_2011`, `jobs_outside_farming_per_1000_people_1998`, `jobs_outside_farming_per_1000_people_2005`, `jobs_outside_farming_per_1000_people_2013`, `village_spending_per_head_rs_a_year_2012`, `village_poverty_pct_2012`

**All figures of the districts** (`indicators-districts.csv`, 789 rows, label b, CC BY-NC-SA 4.0 (SHRUG))  
Every measure the atlas shows, for 752 districts, the states and India.  
Columns: 116 columns, named in the first two rows

**All figures of the Lok Sabha seats** (`indicators-lok-sabha.csv`, 543 rows, label d, CC BY-NC-SA 4.0 (SHRUG))  
The same measures for the 543 seats.  
Columns: 116 columns, named in the first two rows

**What the columns of the two tables above mean** (`indicators-columns.csv`, 112 rows, label b, free to use)  
Full name, unit, subject and time of every measure.  
Columns: `column`, `what`, `unit`, `subject`, `time`

**Districts since 1951** (`district-history.csv`, 752 rows, label b, CC BY 4.0, Jolad, Singh and Kalra)  
For each district of today, the districts it was part of at each census.  
Columns: `site_id`, `district_today`, `state_code`, `part_of_1951`, `part_of_1961`, `part_of_1971`, `part_of_1981`, `part_of_1991`, `part_of_2001`, `part_of_2011`, `source`, `confidence`

### Assembly results

One table for each state in `assembly-results/`, 64,781 contests in all, the same columns as the Lok Sabha results.

## What the columns mean

- `seat_id`: lasting number: level, state, first general election of this set of seats, number
- `site_id`: address of the place on the site, after the #
- `margin_pct`: first minus second, in % of valid votes
- `turnout_pct`: % of registered voters who voted
- `confidence`: how sure the row is
- `link`: how the seats of today were found: same seat, by area, by name, none found
- `polling_places_within_500m_pct`: % of the Commission’s polling places of April 2017 inside the outline or within 500 m of it

## Lasting numbers of seats
`AC-UP-1974-123` is assembly seat (AC; PC is Lok Sabha) 123 of Uttar Pradesh in the set of seats first used in the general election of 1974.
A new set begins when the borders were redrawn or the seats renumbered. Codes in capitals such as MD (Madras) belong to former states.
Links to seats of today: *same seat*; *by area*, measured by overlaying the maps of 1976 and today; *by name* for older seats without a map, which is less certain.

## Corrections made before publishing
- Election results: 16 impossible numbers of voters were set to unknown, 9 votes of "-1" to 0, 11 by-election rows with unnamed candidates were left out, and two results stored under the wrong seat were moved (Banka 2010, Rejinagar 2013).
- All 542 contested Lok Sabha seats of 2024 agree to the vote with report 33 of the Election Commission. Surat was not contested.

## Repeat it
```python
import pandas as pd
base = "https://yashjhaknown-arch.github.io/Aryavart-the-Map-of-India/api/v1/"
# middle winning margin of every assembly election in Uttar Pradesh
up = pd.read_csv(base + "assembly-results/up.csv")
print(up[up.by_election == 0].groupby("year").margin_pct.median())
# does reading go together with women at work? (districts, 2011)
c = pd.read_csv(base + "census-1991-2011.csv")
d = c[c.level == "district"]
print(d[["women_literacy_pct_2011", "women_who_work_pct_2011"]].corr())
```
The programs that made the tables are in the folder `tools/research` of the repository.

## Not included
Voters by booth, gender and age are not published as open data. Names of voters are never part of this data.
