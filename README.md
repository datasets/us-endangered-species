The United States has almost stopped adding species to the Endangered Species Act. After waves of listings, 655 of today's listed US species added in the 1990s and 371 in the 2010s, it listed two in January 2025 and three since, all in August 2026. This dataset lists every animal and plant entity currently listed as endangered or threatened under the Act, about 2,400 (1,680 of them found in the US), with its status, the date it was first listed, its species group and range, plus the species removed after recovery or extinction, from the US Fish and Wildlife Service.

## What stands out

- **Listings come in waves.** US listings ran at about 65 a year in the 1990s, fell to about 10 a year in the 2000s (one each in 2003, 2007 and 2008), and rose again to about 37 a year in the 2010s, with 89 in 2013 alone.
- **Plants make up over half.** Of the 1,680 listed US entities, 892 are flowering plants, ahead of fishes (167), mammals (99) and clams (96). Three in four are listed as endangered rather than threatened.
- **Few species have left the list.** 85 have been removed after recovering, among them the bald eagle, and 32 because they went extinct.
- **The Act also covers foreign species**: about 700 listed entities live only outside the US, mainly to control trade and imports.

## Data

- `data/listings-by-year.csv`: currently listed entities by the year they were first listed, 1967 to 2026, US and foreign.
- `data/species.csv`: one row per listed or delisted entity (about 2,500), with common and scientific name, status (endangered, threatened, delisted after recovery or extinction), date first listed, the population covered, species group, range and a link to its ECOS page.

The Act lists "entities": a whole species, a subspecies, or a distinct population, so one species can appear several times with different statuses (the gray wolf has endangered, threatened and delisted populations). The counts by year cover entities still listed today, so earlier years leave out species since delisted; they are by the date the entity was first listed, not when its status changed. ECOS gives no delisting dates in this export. Species proposed for listing, candidates, experimental populations and "similarity of appearance" listings (such as the American alligator, protected because it looks like listed crocodilians) are left out.

## Source and licence

US Fish and Wildlife Service, [Environmental Conservation Online System (ECOS)](https://ecos.fws.gov/ecp/report/species), species report. A work of the US federal government, in the public domain in the United States. Please credit the US Fish and Wildlife Service.

## Upkeep

Updated weekly. A scheduled job (`scripts/build.py`) downloads the ECOS species report, rebuilds both files and commits them when the data has changed, after a data check.
