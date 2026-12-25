import argparse
import json
import pathlib
import sys
import unittest

from pipeline import format_report, run_pipeline


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="CAIPLC Phase 1 compiler front-end"
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--file", help="Path to a .caiplc source file")
    source.add_argument("--code", help="Inline CAIPLC source")
    parser.add_argument("--json", action="store_true",
                        help="Emit structured JSON instead of the human-readable report")
    parser.add_argument("--all-tests", action="store_true",
                        help="Run all source files in examples as a batch")
    args = parser.parse_args()

    if args.all_tests:
        root = pathlib.Path(__file__).resolve().parent.parent
        tests_directory = root / "tests"
        suite = unittest.defaultTestLoader.discover(
            str(tests_directory),
            pattern="test*.py",
            top_level_dir=str(root),
        )
        print("Running CAIPLC unittest suite...")
        result = unittest.TextTestRunner(stream=sys.stdout, verbosity=1).run(suite)
        print(
            "CAIPLC test summary: "
            f"{result.testsRun} run, "
            f"{len(result.failures)} failed, "
            f"{len(result.errors)} errors, "
            f"{len(result.skipped)} skipped"
        )
        return 1 if not result.wasSuccessful() else 0

    if args.file is None and args.code is None:
        parser.error("one of --file or --code is required")

    text = args.code if args.code is not None else \
        pathlib.Path(args.file).read_text(encoding="utf-8")
    if args.json:
        print(json.dumps(run_pipeline(text), indent=2))
    else:
        print(format_report(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
