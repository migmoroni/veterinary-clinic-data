from __future__ import annotations

import argparse
import unittest
from pathlib import Path


def run(directory: str, pattern: str) -> int:
    suite = unittest.TestLoader().discover(directory, pattern=pattern)
    if suite.countTestCases() == 0:
        print("FAIL: nenhuma prova de teste encontrada")
        return 1
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.skipped or result.expectedFailures:
        print("FAIL: casos ignorados ou falhas esperadas não aprovam o gate")
        return 1
    return 0 if result.wasSuccessful() else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pattern", default="test_*.py")
    parser.add_argument("--directory", default=str(Path(__file__).resolve().parents[1] / "tests"))
    args = parser.parse_args()
    return run(args.directory, args.pattern)


if __name__ == "__main__":
    raise SystemExit(main())
