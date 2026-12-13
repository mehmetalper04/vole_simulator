import difflib
import glob
import os
import subprocess
import sys

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
VOLE = os.path.join(os.path.dirname(TESTS_DIR), "vole.py")


def read_arguments(program_path):
    with open(program_path, "r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if text.lower().startswith("; args:"):
                return text.split(":", 1)[1].split()
    return []


def run_simulator(program_path):
    command = [sys.executable, VOLE, program_path] + read_arguments(program_path)
    result = subprocess.run(command, capture_output=True, text=True)
    return result.stdout


def main():
    programs = sorted(glob.glob(os.path.join(TESTS_DIR, "*.txt")))
    passed = 0
    for program_path in programs:
        name = os.path.splitext(os.path.basename(program_path))[0]
        expected_path = os.path.join(TESTS_DIR, name + ".expected")
        if not os.path.exists(expected_path):
            print("SKIP  %s (no .expected file)" % name)
            continue
        with open(expected_path, "r", encoding="utf-8") as handle:
            expected = handle.read().splitlines()
        actual = run_simulator(program_path).splitlines()
        if actual == expected:
            passed += 1
            print("PASS  %s" % name)
        else:
            print("FAIL  %s" % name)
            for line in difflib.unified_diff(expected, actual, "expected", "actual", lineterm=""):
                print("      " + line)
    print("%d/%d tests passed" % (passed, len(programs)))
    return 0 if passed == len(programs) else 1


if __name__ == "__main__":
    sys.exit(main())
