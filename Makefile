.PHONY: setup test proof maps

setup:
	pip install -e ".[voice,dev]"
	bash scripts/get_models.sh
	python -m daystorescue.maps fetch

test:
	python -m pytest -q

proof:
	python -m daystorescue render episodes/chile-mine-proof.yaml --stills

maps:  # Natural Earth GeoJSON (public domain) into cache/maps/, once; no API key
	python -m daystorescue.maps fetch
