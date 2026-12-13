# Goa Assembly election atlas

An interactive public website on Goa Legislative Assembly elections from 1963 to 2022, plus a modelled 60-seat delimitation map based on Census 2011.

Created by **Ajay Manerkar**.

## What's in the site
- **60-seat model**: a boundary map of 60 projected seats (6 ST, 1 SC) drawn from Census 2011 village boundaries. This is a model, not an official map.
- **Today's 40 seats**: a clickable map of the 2008 constituencies with demographics and recent results.
- **Results 1963–2022**: party tallies, vote shares and seat-by-seat winners for all 14 elections.
- **Seat lookup** and **taluka demographics** (Census 2011).

## Deploy
`index.html` is a single self-contained static page. On Vercel, import this repository with framework preset "Other". No build command is needed and the output directory is the root.

## Data and sources
- `data/results.txt`: seat results 1963–2022, from Wikipedia election pages based on ECI reports.
- `data/data.json`: built site data (elections, talukas, 60-seat model).
- `data/geo.json`: constituency and taluka shapes, from [DataMeet maps](https://github.com/datameet/maps) and [DataMeet village boundaries](https://github.com/datameet/indian_village_boundaries) (CC BY).
- Census 2011 taluka figures: DPSE Goa, *Goa at a Glance 2024*.
- `scripts/`: Python scripts that build the model and the shapes.

Village populations were estimated rather than taken from the Census, and seat demographics are taluka averages. See the Method tab on the site.
