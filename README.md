# pyjil — example Python package

Tiny example package showing a simple function and CLI.

Usage:

Run from repository root:

```powershell
python -m pyjil.main Alice
```

Or after installing, run the module or import `greet`:

```python
from pyjil import greet
print(greet("Alice"))
```

Developer setup
---------------

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

If you want developer tools (type checking, pre-commit hooks):

```powershell
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
```

2. (VS Code) Select the workspace interpreter:

- Open Command Palette (Ctrl+Shift+P) → `Python: Select Interpreter` → choose `.venv\Scripts\python.exe`.
- Reload the window (Developer: Reload Window) so Pylance reindexes installed packages.

3. Run tests:

```powershell
.\.venv\Scripts\python -m pytest -q
```

Notes
- The workspace includes `.vscode/settings.json` that points VS Code to `.venv` by default.

