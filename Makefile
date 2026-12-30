# make install | test | check | audit | profile | preflight
export PYTHONPATH := src

install:
	python -m pip install -e ".[dev]"
test:
	python -m pytest -q
check:
	python -m preflight check --config configs/default.json
audit:
	python -m preflight audit --config configs/default.json --out runs/latest
profile:
	python benchmarks/profile_preflight.py --config configs/default.json --repeat 3
preflight:
	bash scripts/run_preflight.sh

.PHONY: install test check audit profile preflight
