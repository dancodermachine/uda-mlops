# Poetry Cheat Sheet

| Command | Purpose |
|---|---|
| `poetry init` | Initialize a project |
| `poetry install` | Install dependencies |
| `poetry add numpy` | Add a package |
| `poetry add numpy==2.3.4` | Add a specific package version |
| `poetry remove numpy` | Remove a package |
| `poetry add --group dev pytest` | Install pytest as a development dependency |
| `poetry run pytest` | Run all tests |
| `poetry run pytest -v` | Run all tests with detailed output |
| `poetry run pytest path/to/test_file.py` | Run a specific test file |
| `poetry run python main.py` | Run Python |
| `poetry env info` | Check virtual environment |
| `poetry show` | List installed dependencies |