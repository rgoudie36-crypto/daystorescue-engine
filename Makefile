.PHONY: setup test proof

setup:
	pip install -e ".[voice,dev]"
	bash scripts/get_models.sh

test:
	python -m pytest -q

proof:
	python -m daystorescue render episodes/chile-mine-proof.yaml --stills
