PYTHON =uv run python3
MYPY = uv run mypy
FLAKE8 = uv run flake8
CONFIG_F = config.json

install:
	uv sync


run: install
	@clear
	@$(PYTHON) pacman.py config.json
# 	$(PYTHON) -m src $(CONFIG_F)

debug: install
	@clear
	@$(PYTHON) -m pdb -m src
# 	$(PYTHON) -m pdb -m src $(CONFIG_F)

clean:
	@find . \( -name "__pycache__" -o -name ".mypy_cache" -o -name ".venv" -o -name "venv" -o -name "cache" \) -exec rm -rf {} +


lint:
	$(FLAKE8) . --exclude='llm_sdk cache .venv'
	$(MYPY) . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs --disable-error-code=list-item --exclude 'cache|.venv|llm_sdk'



build_package:
	@uv run pyinstaller --add-data "assets:assets" --add-data  "instractions.txt:." pacman.py