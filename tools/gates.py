from __future__ import annotations

import subprocess
import sys
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    commands = [
        [sys.executable, "-m", "tools.package_build", "--check"],
        [sys.executable, "-m", "pip", "check"],
        [sys.executable, "-m", "tools.schema_gate"],
        [sys.executable, "-m", "ruff", "check", "src", "tools", "tests", "typings"],
        [sys.executable, "-m", "ruff", "format", "--check", "src", "tools", "tests", "typings"],
        [sys.executable, "-m", "mypy", "src", "tools", "tests"],
        [sys.executable, "-m", "tools.testing"],
        ["git", "diff", "--check"],
    ]
    for command in commands:
        print("+ " + " ".join(command), flush=True)
        result = subprocess.run(command, cwd=root, check=False)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
