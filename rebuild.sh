#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
py=${PYTHON:-python3}
export ZIG=${ZIG:-zig}
export ZIG_GLOBAL_CACHE_DIR=${ZIG_GLOBAL_CACHE_DIR:-"${TMPDIR:-/tmp}/chimera-zig-cache"}
export ZIG_LOCAL_CACHE_DIR=${ZIG_LOCAL_CACHE_DIR:-"${TMPDIR:-/tmp}/chimera-zig-local"}
mkdir -p Checks Guide/dist/art
"$py" src/formats.py
"$py" src/style.py
"$py" src/insignia.py
"$py" src/mark_test.py
"$py" src/test-insignia.py > Checks/insignia.txt
"$py" src/test-symbols.py > Checks/symbols.txt
"$py" src/terrain.py
"$py" src/counters.py > Checks/counters.txt
"$py" src/keeper.py > Checks/keeper.txt
"$py" src/inlays.py > Checks/inlays.txt
"$py" src/checklinks.py > Checks/links.txt
"$py" src/seating.py > Checks/seating.txt
"$py" src/studies.py
"$py" src/mechanical.py > Checks/mounts.txt
"$py" src/snap_profile.py > Checks/profile.txt
"$py" src/clear_rail.py > Checks/rail-test.txt
"$py" src/landscapes.py
"$py" src/study.py
"$py" src/benchmark.py 32768 100000 save
"$py" src/board_sweep.py
bash src/wasm.sh
"$py" src/paint_mesh.py
"$py" src/replay.py > Checks/replay.txt
node src/pair-games.cjs > Checks/combos.txt
"$py" src/viewer.py
node src/slice.mjs STL/*/*.stl > Checks/slices.csv
"$py" src/batches.py > Checks/plates.txt
node src/estimate.mjs > Checks/time.csv
"$py" src/schedule.py
PYTHON="$py" bash src/packages.sh
tmp=$(mktemp -d)
CASE_ENGINE="$tmp/cases.js" bash src/wasm.sh
CASE_ENGINE="$tmp/cases.js" node src/test-cases.cjs > Checks/cases.txt
for pct in 90 80 75; do
 STUDY_DIR="$tmp/$pct" STUDY_PERCENT="$pct" "$py" src/batches.py
 STUDY_DIR="$tmp/$pct" node src/estimate.mjs > "Checks/scale-$pct.csv"
done
"${BLENDER:-blender}" -b --factory-startup -t 6 --python-exit-code 1 -P src/render.py --
"${BLENDER:-blender}" -b --factory-startup -t 6 --python-exit-code 1 -P src/porcelain.py --
"${BLENDER:-blender}" -b --factory-startup -t 6 --python-exit-code 1 -P src/teams.py --
"${BLENDER:-blender}" -b --factory-startup -t 6 --python-exit-code 1 -P src/lineup.py
"${BLENDER:-blender}" -b --factory-startup -t 6 --python-exit-code 1 -P src/mark_photo.py
"${BLENDER:-blender}" -b --factory-startup -t 6 --python-exit-code 1 -P src/unpack.py
"$py" src/support.py
STUDY_ENGINE="$tmp/study.js" bash src/wasm.sh
STUDY_ENGINE="$tmp/study.js" node src/depth.cjs
node src/test-support.cjs > Checks/support-tests.txt
"$py" src/check_portraits.py > Checks/portraits.txt
"$py" src/test-palette.py > Checks/palette.txt
node src/league.cjs mini 1024
node src/league.cjs medium 1024
"$py" src/league_stats.py
node src/agent_games.cjs
"$py" src/opening_scan.py
node src/draft_duels.cjs mini
node src/draft_duels.cjs medium
node src/draft_examples.cjs
node src/test-decisions.cjs > Checks/decisions.txt
node src/trial/referee.cjs mini 256
node src/trial/referee.cjs medium 256
node src/trial/examples.cjs > Checks/trial-replay.txt
node src/trial/audit.cjs > Checks/trial-audit.txt
node src/trial/rematch.cjs mini
node src/trial/rematch.cjs medium
node src/trial/audit20.cjs mini
node src/trial/audit20.cjs medium
node src/trial/control.cjs mini
node src/trial/control.cjs medium
node src/trial/branches.cjs > Checks/branches.txt
node src/test-reactions.cjs > Checks/reactions.txt
"$py" src/feedback.py
node src/spark-study.cjs mini
node src/spark-study.cjs medium
bash src/rare-study.sh
"$py" src/guide.py
"$py" src/checkpacks.py > Checks/packs.txt
node src/test-boards.mjs > Checks/layouts.txt
node src/test-match.mjs > Checks/solo.txt
node src/test-table.cjs > Checks/table.txt
node src/test-guide.mjs > Checks/guide.txt
node src/test-replay.mjs > Checks/viewer.txt
node src/test-valley.mjs > Checks/valley.txt
node src/test-pairs.mjs > Checks/pairs.txt
