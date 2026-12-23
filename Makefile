# Car damage assessment: common commands. `make` lists them.
.DEFAULT_GOAL := help
GCLOUD_CONFIG ?= $(HOME)/.config/gcloud-sasha
SERVICE_ACCOUNT ?= apt-estimator-api@sasha-ops.iam.gserviceaccount.com

.PHONY: help install test lint login check assess score

help:  ## List the commands
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-10s %s\n", $$1, $$2}'

install:  ## Install the libraries
	cd engine && uv sync

test:  ## Run all tests (no network, no model calls)
	cd engine && uv run pytest -q

lint:  ## Check the code for undefined names and unused imports
	uvx ruff check --select F821,F811,F401 engine/src engine/tests

login:  ## Google login for Gemini, shared with apartment-estimator (opens the browser)
	CLOUDSDK_CONFIG=$(GCLOUD_CONFIG) gcloud auth application-default login --impersonate-service-account $(SERVICE_ACCOUNT)

check:  ## Check the Gemini connection
	cd engine && uv run python -m damage_estimator.model

assess:  ## Assess a car: make assess CAR=my_car (a folder in engine/data/cars)
	@test -n "$(CAR)" || { echo "Which car? make assess CAR=my_car"; exit 1; }
	cd engine && uv run python -m damage_estimator.assess "data/cars/$(CAR)"

score:  ## Compare the learning cars in engine/data/assessments with their real damage (free)
	cd engine && uv run python -m damage_estimator.score
