PYTHON =uv run python3
MYPY = uv run mypy
FLAKE8 = uv run flake8
CONFIG_F = config.json

install:
	uv sync


run: install
	@clear
	@$(PYTHON) pacman.py config.json

debug: install
	@clear
	@$(PYTHON) -m pdb pacman.py config.json

clean:
	@find . \( -name "__pycache__" -o -name ".mypy_cache" -o -name "cache" \) -exec rm -rf {} +


lint:
	$(FLAKE8) . --exclude='cache .venv'
	$(MYPY) .  --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-def --exclude 'cache|.venv'



build_package:
	@uv run pyinstaller --add-data "assets:assets" --add-data  "instractions.txt:." pacman.py
