#!/bin/bash
set -euo pipefail
cd /visit
python=/work/.venv/bin/python
$python -m unittest discover -s tests -v
$python src/train_forecast.py --data data/development_v2 --out results/forecast_v1 --device cuda --seeds 101 202 303 --epochs 100
