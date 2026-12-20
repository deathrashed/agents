#!/bin/sh
set -eu
exec python3 -I "$(dirname "$0")/../tests/test_profiles.py"
