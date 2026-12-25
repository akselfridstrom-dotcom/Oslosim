# Oslo Simulator

A browser game set in a true-scale model of Oslo, seen from above. Walk, cycle, drive or take the tram through the real streets, hills and buildings.

- **Explore freely:** go wherever you like, by day or night, in summer or snow.
- **Race:** ten linked legs between landmarks, against the clock.
- **Bike courier:** a ten minute shift with orders between real shops and street addresses.

## Run it

The game is plain HTML, CSS and JavaScript with WebGL 2. There is no build step and no server code. From this folder:

```
python3 -m http.server 8000
```

Then open http://localhost:8000. Opening `index.html` directly from disk does not work, because the game loads its map files over HTTP.

To host it, serve this folder from any static web host. On GitHub Pages, choose *Deploy from a branch*, branch `main`, folder `/ (root)`.

## What needs a backend

Players type a name to begin. Each name's best results are saved in the player's own browser. Shared records, ghosts of other players, player names and live races were built for Claude artifacts (`self.claude.use(...)` in `race.js`). Outside Claude they switch themselves off. To bring them back, replace that part, the `Net` object, with a database and a login of your own.

## Files

| File | What it does |
|---|---|
| `main.js` | Loading, controls, on-screen display and map |
| `sim.js` | Player, vehicles, traffic and pedestrians |
| `transit.js` | Metro, tram and bus lines and timetable |
| `race.js`, `courier.js` | The rules of each game, and the menu |
| `gfx.js`, `worker.js` | Drawing, and building the 3D shapes |
| `common.js`, `earcut.js` | Data decoder, polygon triangulation |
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
