PYTHON = uv run python
ARG ?= setting.json

.PHONY: setup-uv install run debug clean lint lint-strict package

setup-uv:
	@command -v uv >/dev/null 2>&1 || (echo "uv not found, installing via official script..." && curl -LsSf https://astral.sh/uv/install.sh | sh)

install: setup-uv
	@if test -f mazegenerator-2.1.0-py3-none-any.whl; then \
		uv sync; \
		cp for-package/setting.json .; \
	else \
		echo "Not found 'mazegenerator-2.1.0-py3-none-any.whl'"; fi

run:
	$(PYTHON) pac-man.py $(ARG)

debug:
	$(PYTHON) -m pdb pac-man.py $(ARG)

clean:
	rm -rf .venv __pycache__ .mypy_cache .pytest_cache
	rm -rf build dist pacman-linux.spec
	rm -rf setting.json highscore.json
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +

lint:
	uv run flake8 .
	uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	uv run flake8 .
	uv run mypy . --strict

package:
	uv run pyinstaller --onefile --add-data "src:src" --collect-all pyxel --name=pacman-linux pac-man.py
	cp -r asset/ for-package/* LICENSE dist/