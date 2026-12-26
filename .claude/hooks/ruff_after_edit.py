"""Hook Claude Code: po każdej edycji pliku .py formatuje go i sprawdza Ruffem.

Claude Code przekazuje opis edycji jako JSON na stdin. Kod wyjścia 2 oznacza,
że Claude zobaczy treść ze stderr i będzie mógł poprawić błąd.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

project = Path(os.environ["CLAUDE_PROJECT_DIR"]).resolve()
edited = Path(json.load(sys.stdin)["tool_input"]["file_path"]).resolve()

if edited.suffix != ".py" or not edited.is_relative_to(project):
    sys.exit(0)

candidates = [project / ".venv/Scripts/ruff.exe", project / ".venv/bin/ruff"]
ruff = next((path for path in candidates if path.exists()), None)
if ruff is None:
    print("Brak Ruffa w .venv, zainstaluj zależności projektu.", file=sys.stderr)
    sys.exit(1)

subprocess.run([ruff, "format", "--quiet", edited], cwd=project)
check = subprocess.run(
    [ruff, "check", "--output-format=concise", edited],
    cwd=project,
    capture_output=True,
    text=True,
    encoding="utf-8",
)
if check.returncode != 0:
    print(check.stdout + check.stderr, file=sys.stderr)
    sys.exit(2)
