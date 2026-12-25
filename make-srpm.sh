#!/usr/bin/env bash
# Erzeugt das Quellpaket (SRPM) fuer OpenChamber in out/.
# Die Version kommt aus openchamber.spec, das offizielle Release-RPM von GitHub.
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
OUT="$DIR/out"
mkdir -p "$OUT"

cp "$DIR/openchamber.spec" "$DIR/LICENSE" "$OUT/"
spectool -g -C "$OUT" "$OUT/openchamber.spec"
rpmbuild -bs \
	--define "_sourcedir $OUT" \
	--define "_srcrpmdir $OUT" \
	"$OUT/openchamber.spec"

ls -1 "$OUT"/*.src.rpm
