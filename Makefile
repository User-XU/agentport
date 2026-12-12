PYTHON ?= $(if $(wildcard /opt/anaconda3/bin/python),/opt/anaconda3/bin/python,python3)
PYTHON_ENV = PYTHONDONTWRITEBYTECODE=1

.PHONY: test audit audit-machine verify clean

test:
	$(PYTHON_ENV) $(PYTHON) -m unittest discover -s tests

audit:
	$(PYTHON_ENV) $(PYTHON) scripts/agentport.py audit --target . --json

audit-machine:
	$(PYTHON_ENV) $(PYTHON) scripts/agentport.py audit --target . --mode machine --json

verify: test audit audit-machine

clean:
	find . -name '__pycache__' -prune -exec rm -rf {} +
	find . -name '*.pyc' -delete
	find . -name '.DS_Store' -delete
