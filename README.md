# Oslo Simulator

A browser game set in a true-scale model of Oslo, seen from above. Walk, cycle, drive or take the tram through the real streets, hills and buildings.

- **Explore freely:** go wherever you like, by day or night, in summer or snow.
- **Race:** ten linked legs between landmarks, against the clock.
- **Bike courier:** a ten minute shift with orders between real shops and street addresses.
- **Paraglider:** take off from Holmenkollen, find rising air and land on a mark.

## Run it

The game is plain HTML, CSS and JavaScript with WebGL 2. There is no build step. From this folder:

```
python3 -m http.server 8000
```

Then open http://localhost:8000. Opening `index.html` directly from disk does not work, because the game loads its map files over HTTP.

To host it, serve this folder from any static web host. On GitHub Pages, choose *Deploy from a branch*, branch `main`, folder `/ (root)`.

## Shared records

Players type a name to begin. Each name's best results are saved in the player's own browser, and shared with everyone through a small server in `server/`, which runs on Cloudflare Workers with one Durable Object. The game itself is served by GitHub Pages.

- `wrangler.jsonc` describes the server. When the repository is connected to Cloudflare, every push to `main` deploys it. `PAGES` lists the web addresses that may use it.
- `online.js` holds the server's address. Without contact the game works as usual and sends the results later.
- There is no login. Each browser makes a random key, and others only see a hash of it.
- Every leg time is sent with the route that was travelled, and the server refuses times that do not fit (`server/src/check.js`).
- Flights are checked the same way, except landing points and courier pay, which only have a ceiling.
- To hide a name from the lists, add it to `server/src/hidden-names.json`.
- Tests: in `server/`, run `npm install`, then `npm run dev -- --var "PAGES:http://localhost:8126"`, and `npm test` in another terminal.

Live races still only work in the Claude version (`Net` in `race.js`).

## Files

| File | What it does |
|---|---|
| `main.js` | Loading, controls, on-screen display and map |
| `sim.js` | Player, vehicles, traffic and pedestrians |
| `transit.js` | Metro, tram and bus lines and timetable |
| `race.js`, `courier.js`, `flight.js` | The rules of each game, and the menu |
| `online.js`, `server/` | Shared records: the game's side, and the server |
| `gfx.js`, `worker.js` | Drawing, and building the 3D shapes |
| `extra.js`, `data/extra.json` | Buildings drawn by hand, and which mapped buildings they replace. `tools/` does not touch them |
| `common.js`, `earcut.js` | Data decoder, polygon triangulation |
| `data/cycle.json` | Bike lanes: side, width and colour for each street, made from OpenStreetMap by `tools/city/cycle.py` |
| `data/homes.json` | Houses measured in photos, as lists of simple parts. Made with `tools/city/homegen.py` (a private house), `unigen.py` (Universitetsplassen), `ntgen.py` (National Theatre), `stgen.py` (Stortinget), `dkgen.py` (Deichman Bjørvika) and `opgen.py` (the Opera House), run in that order. `stground.py` shapes the terrace in front of Stortinget in `data/h2_2.webp`, and `opground.py` the walkable roof of the Opera House in `data/h2_2.webp` and `data/s2_2.webp`. No photos are stored |
| `fonts/` | The Overpass typeface |
| `data/` | The city, in tiles of 1 x 1 km, plus streets, transit and addresses |
| `tools/extract/`, `tools/city/` | Scripts that made `data/` from the sources below |
| `tools/tests/` | Automated play tests |

The scripts in `tools/` are working scripts, kept as they were used. They expect folders under `/home/claude/` (`build`, `city`, `site3`) and the raw downloads, which are too large to keep here: the OpenStreetMap extract of Oslo from BBBike, and Kartverket's 1 m height models (DTM1 and DOM1) from hoydedata.no. To run the game you do not need them.

## Coordinates

Metres east (x) and north (y) of 59.91 N, 10.75 E. The model covers x -7000 to 12000 and y -8000 to 8000.

## Credits and licences

- Map data: © OpenStreetMap contributors, [Open Database License (ODbL)](https://www.openstreetmap.org/copyright). The map data in `data/` is derived from OpenStreetMap and is made available under the ODbL.
- Heights: ©Kartverket, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The height data has been processed for the game.
- `earcut.js`: Mapbox, ISC licence, see `THIRD_PARTY.md`.
- Typeface: Overpass, SIL Open Font License 1.1, see `fonts/OFL.txt`.

The credit line at the bottom of the game must stay visible.
