#!/bin/sh
set -eu
python -m unittest feincms3_plandalf.tests
uv build --no-build-isolation --wheel
