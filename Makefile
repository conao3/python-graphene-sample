PYTHON ?= python3

.PHONY: all docker check smoke
all: docker

docker:
	$(MAKE) -C docker/postgres

check:
	sh -n docker/postgres/restore_db.sh
	sh -n tests/smoke.sh
	shellcheck docker/postgres/restore_db.sh tests/smoke.sh
	$(PYTHON) -m compileall -q sample.py tests
	$(PYTHON) -m unittest discover -s tests -v

smoke:
	sh tests/smoke.sh
