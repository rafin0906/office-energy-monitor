#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../bot"
python -m app.main
