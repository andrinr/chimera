# CHIMERA

A two-player strategy game about building a team of creatures and fighting over three seals. Draft a creature and a part, choose where to deploy, and decide whether to hold a seal or strike the opposing Nexus. The physical game uses printable figures, interchangeable upgrades and rotating counters.

**[Read the field guide](https://andrinr.github.io/chimera/)** · **[Play in your browser](https://andrinr.github.io/chimera/replay.html?at=11&match=5&seat=north&move=E4-G4)** · **[Print plan](https://andrinr.github.io/chimera/#printing)**

![Mini board with painted creatures](docs/art/glaze/mini-valley.png)

## Play

Start with Mini. In the linked position Kite can battle either Orun or Sola. Select a target to compare damage, then confirm or change the move. Use **New game** to start from the draft. The browser game supports solo play, replay and taking over either side of a recorded match.

| Edition | Tiles | Starting Nexus health | Drafts | Printed pieces |
| --- | ---: | ---: | ---: | ---: |
| Mini | 23 | 7 | 3 | 93 |
| Medium | 41 | 11 | 5 | 140 total |

## Print a prototype

**[Bambu Studio projects and slice checks](https://andrinr.github.io/chimera/Print.html)** are available for the A1, P1P, P1S, X1 and X1 Carbon. Start with the matching side snap project. Each pack contains five sample plates, five Mini plates, four Medium additions and four optional case parts. These editable projects include support settings. Verify your printer and filament before slicing. The sample layouts in this repository supersede the original 0.22 tile tests.

The [Mini pack](https://andrinr.github.io/chimera/Mini.zip) contains five plates. Keep those pieces and add the four [Medium upgrade plates](https://andrinr.github.io/chimera/Medium.zip) to expand. [Inspect every plate](https://andrinr.github.io/chimera/Plates.html) in angled or top view.

- **Mini** · The separate [Mini case download](https://andrinr.github.io/chimera/Mini-case.zip) includes two plates per printer, STL and STEP files and a [packing guide](https://andrinr.github.io/chimera/Plates.html#mini-case). The base, lift-out tray and lid fit all 93 pieces in 163 × 137 × 64.4 mm. Provide two flat elastic bands up to 9 mm wide. Test the fit before carrying the set.
- **Medium** · Use the [full-size case](https://andrinr.github.io/chimera/Travel-case.zip). Pad empty positions before transport.

Test the [side snap](https://andrinr.github.io/chimera/Side-fit.zip) and [100% tile and mechanism samples](https://andrinr.github.io/chimera/Tile-tests.zip) with the intended filament first. Check support removal, socket fit, wheel rotation and tile release by hand. The files are prototypes. Physical fit and durability still need testing.

## Run locally

The site is built and ready to serve. From the repository root run

```sh
python3 -m http.server 8396 --bind 127.0.0.1 --directory docs
```

Open [the local guide](http://127.0.0.1:8396/). GitHub Pages serves the same files from `main /docs`. The `Guide/dist` symlink lets the build tools write directly to that directory.

## Explore the source

- [STL](STL) and [STEP](STEP) contain printable parts and editable solids.
- [src](src) contains the Python CAD models, rendering tools, board generator and tests.
- [Simulation](Simulation) contains the C++ rules engine, match data and browser bindings.
- [Guide](Guide) contains the interface source. [docs](docs) contains the built game, guide, images and downloads.
- [Checks](Checks) contains collision checks, gameplay trials and test results. [Development notes](DEVELOPMENT.md) include earlier design iterations. Use the current field guide for rules.
- [Expansion notes](EXPANSIONS.md) describe how to extend the piece set.

To regenerate the Mini case solids, plate meshes and packing list, run `python src/mini_case.py` and then `python src/check_mini_case.py` in the CAD environment. The files go into `Mini-case/`. The checker tests the assembled STEP solids and six lid lift positions.

Run the browser logic checks with Node.js from the repository root.

```sh
node src/test-guide.mjs
node src/test-replay.mjs
node src/test-table.cjs
```

For a full rebuild, review [rebuild.sh](rebuild.sh), [Python dependencies](requirements.txt) and the tool requirements in [the development notes](DEVELOPMENT.md). A rebuild is unnecessary for playing or printing.
