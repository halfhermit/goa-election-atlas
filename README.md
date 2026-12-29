# Goa Assembly election atlas

An interactive public website on the 2027 Goa Assembly election and every Assembly election since 1963.

Created by **Ajay Manerkar**.

## What's in the site
- **Home**: countdown, a clickable map of the 40 seats, upcoming dates, latest news, the closest seats, alliances, survey issues and turnout. Built from `data/tracker.json`, so the daily update refreshes it.
- **Today's 40 seats**: a clickable map of the 2008 constituencies with demographics and recent results.
- **Results 1963–2022**: party tallies, vote shares and seat-by-seat winners for all 14 elections.
- **Seat lookup** and **taluka demographics** (Census 2011).

- **2027 tracker**: sitting MLAs, alliances, key dates, candidate news with sources, and moderated reader tips.
- **2027 projection** (unofficial model): 2022 seat results regrouped into 2027 alliances, party-switching MLAs, a blend with the 2024 Lok Sabha segment results, and 2,000 random-swing simulations. Sliders let readers change the assumptions.
- **Booth results**: polling-station results from the Form 20 sheets (CEO Goa), read by OCR and checked row by row. Seats are added as they pass the checks.
- **60-seat model**: a boundary map of 60 projected seats (6 ST, 1 SC) drawn from Census 2011 village boundaries. This is a model, not an official map.

## Deploy
`index.html` is a single self-contained static page. On Vercel, import this repository with framework preset "Other". No build command is needed and the output directory is the root.

## Data and sources
- `data/results.txt`: seat results 1963–2022, from Wikipedia election pages based on ECI reports.
- `data/data.json`: built site data (elections, talukas, 60-seat model).
- `data/geo.json`: constituency and taluka shapes, from [DataMeet maps](https://github.com/datameet/maps) and [DataMeet village boundaries](https://github.com/datameet/indian_village_boundaries) (CC BY).
- Census 2011 taluka figures: DPSE Goa, *Goa at a Glance 2024*.
- `scripts/`: Python scripts that build the model and the shapes.
- `data/sources/ac2022_src.json`: 2022 votes for every candidate in every seat (Wikipedia constituency pages, citing ECI). `data/sources/ls2024_segments.csv`: 2024 Lok Sabha results by Assembly segment (Wikipedia, citing ECI).
- `data/proj27.json`: projection inputs, built by `scripts/build_proj.py` from the two files above and `data/tracker.json`.
- `data/booths/<year>/NN.json`: booth results per seat; `data/booths/index.json` lists the seats that are published. Built by `scripts/booths/` from the Form 20 PDFs at ceo.goa.gov.in/form-20 (`extract2.py` OCRs a PDF, `build_booths.py` checks rows and matches columns to candidates).
- `data/mospi.json`: Goa jobs, income and spending figures from the MoSPI eSankhyiki API (PLFS, HCES, National Accounts, Sixth Economic Census by district). `scripts/add_mospi.py` adds them to the Demographics tab and seat profiles in the template; `scripts/build_site.py` builds `index.html` from the template.
- The projection and booth tabs are added to the page by `scripts/patch_site.py` (sources in `scripts/site/`); run it on the template before building, or on `index.html`.

Village populations were estimated rather than taken from the Census, and seat demographics are taluka averages. See the Method tab on the site.

## Reader tips (moderated)
Readers send tips from the 2027 tracker tab. Tips are stored in Supabase as `pending` and appear on the site only after approval at `/admin.html`.

One-time setup:
1. Create a free project at supabase.com. In **SQL Editor**, run `supabase/schema.sql`.
2. In Supabase **Project Settings → API**, copy the Project URL and the `service_role` key.
3. In Vercel **Project → Settings → Environment Variables**, add:
   - `SUPABASE_URL`: the Project URL
   - `SUPABASE_SERVICE_KEY`: the service_role key (keep it secret; it is only used on the server)
   - `ADMIN_TOKEN`: a long password of your choice (16+ characters) for `/admin.html`
   - `TIP_SALT`: any random text (used to hash IP addresses for rate limiting; raw IPs are never stored)
   - Optional instead of the service_role key: put the anon key in `SUPABASE_SERVICE_KEY`, run the commented policy block at the end of `supabase/schema.sql` with your own secret, and set that secret as `SUPABASE_DB_SECRET`.
4. Redeploy. Open `https://<your-site>/admin.html` and sign in with `ADMIN_TOKEN`.

Run the whole `supabase/schema.sql` (it creates both the `tips` table and the `pulse` reader-poll table). The Goa Pulse poll uses the same environment variables. When the Election Commission announces polling dates, add them to `pollDays` in `data/tracker.json` and rebuild: survey and poll results then hide automatically in the 48 hours before polling.

The tracker data itself lives in `data/tracker.json` (built by `scripts/build_tracker.py`).
