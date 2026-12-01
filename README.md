# DisasterSense Chennai

Static website: Chennai flood map, affected-area data table and response plan. No build step.

## Run locally
Open `index.html`, or run `python -m http.server` and visit http://localhost:8000. The map tiles need internet.

## Upload to GitHub
Upload the contents of this folder so that `index.html` is at the repository root. Then use Settings > Pages (deploy from branch `main`, folder `/root`), or import the repo into Vercel.

## Data
All numbers are simulated demonstration data for well-known flood-prone Chennai areas. Edit the table at the top of `build.py` and run `python build.py` to regenerate `data/` and `assets/chennai-map.svg`, or replace `data/chennai_affected_areas.geojson` and `data/data.js` with real output from your detection and georeferencing pipeline.

Map library: Leaflet 1.9.4 (bundled in `lib/`). Map tiles: OpenStreetMap contributors.
