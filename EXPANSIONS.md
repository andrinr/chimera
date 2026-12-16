# Adding to Chimera

## What stays compatible

Keep the interface dimensions in millimeters. The shared dial base, square key, force sockets, side shoe, rotor pin and 40 mm board pitch are the physical contract. The 0.10 tiles use opposing dovetails on all four diagonals and straight sides within each row. Reuse the perimeter from src/joints.py. Port cutters come from the STEP blanks. Changing a player’s starting stats only requires turning the dials.

Each game set in src/formats.json refers to permanent, one-based creature and equipment numbers. Zero represents a Hatchling or an empty selection. The compact maps are subsets of the 59 original board coordinates. Larger formats inherit earlier IDs and stat profiles. The main collection retains its original numbers and replay seeds.

## Building an expansion

1. Give a set a unique name and key from 400000 upward. Set its parent with `extends`. List only additional creatures and parts. For a new format using current pieces, change the row widths, landscape, draft count, health cap and any starting dial overrides. The generator checks connectivity through interlocking edges, symmetry, inventory, draft capacity, natural fits and ID collisions.
2. For new content, append new catalog numbers to src/roster.py and src/forces.py. Preserve the original order. Update the matching meshes, port arrangements, rail stations, Blender views, rules text, counts, layout controls and catalog filters. Render names include the numeric part ID. Current full-size guide and workshop layouts are curated for 16 creatures and 24 upgrades. Extend their ranges and picture indexing when releasing more content.
3. Run src/formats.py before native or WebAssembly builds. It generates Simulation/catalog.inc and formats.inc from the shared definitions. The current browser transport reserves up to 30 IDs in each group. IDs beyond the original roster default to unavailable in existing games. New mechanics need rules in Simulation/game.cpp and compatible browser choices, artwork and tests. New IDs do not invent an ability. For more than 30 IDs change the browser bit fields, the inventory serialization and the replay version together.
4. src/formats.py computes inventories as multisets of color and part. For a new pack use the child inventory minus its parent. Require that the parent is a subset and that parent plus pack equals child. The current two-pack build selects Mini and Medium in src/batches.py and src/packages.sh. Register another release there, in the guide, in the browser picker and in pack tests before shipping it. Keep package paths unique.
5. Compare fresh seeds with all ordered style pairs. Check draws, unresolved games, lead changes and draft outcomes, then run manual play and replay tests. Preserve earlier replays and old meshes. Any larger physical roster needs its own storage allocation. The current case holds the 59-tile collection.

## Reproduction notes

The reduced games share one engine with the full collection. Run src/benchmark.py with arguments 32768 100000 save from the project root for the validation series. Seeds 0 through 4095 were used for tuning. Visual checks in src/render.py use the production meshes. src/checkpacks.py writes Checks/packs.txt when run through rebuild.sh. It validates the two releases and their archive inventories.

When loading an existing game in the browser, the set key, both rosters and stat profile must agree. The current engine initializes one board per WebAssembly instance. Use separate instances for simultaneous matches.
