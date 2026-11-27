"""Entry point for the action: runs spanlint on each matched file."""

from __future__ import annotations

import glob
import json
import os
import subprocess
import sys


def expand(patterns: str) -> list[str]:
    files: list[str] = []
    for pattern in patterns.split():
        matches = sorted(glob.glob(pattern, recursive=True))
        if not matches and os.path.exists(pattern):
            matches = [pattern]
        for path in matches:
            if os.path.isfile(path) and path not in files:
                files.append(path)
    return files


def escape(value: str) -> str:
    # Workflow command values need %, CR and LF escaped.
    return value.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")


def count(n: int, noun: str) -> str:
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def write(env_var: str, text: str) -> None:
    target = os.environ.get(env_var)
    if target:
        with open(target, "a", encoding="utf-8") as fh:
            fh.write(text)


def main() -> int:
    spanlint = os.environ.get("SPANLINT_BIN", "spanlint")
    fail_on_findings = os.environ.get("INPUT_FAIL_ON_FINDINGS", "true").lower() == "true"
    files = expand(os.environ.get("INPUT_FILES", ""))

    if not files:
        print("::error::spanlint: no files matched the `files` input")
        return 1

    total = 0
    errors = 0
    rows: list[str] = []

    for path in files:
        result = subprocess.run(
            [spanlint, "check", "--format", "json", path],
            capture_output=True,
            text=True,
        )
        try:
            findings = json.loads(result.stdout)["findings"]
        except (json.JSONDecodeError, KeyError):
            errors += 1
            detail = (result.stderr.strip().splitlines() or ["could not read the file"])[-1]
            print(f"::error file={escape(path)}::spanlint could not check this file: {escape(detail)}")
            rows.append(f"| `{path}` | error: {detail} |")
            continue

        total += len(findings)
        print(f"{path}: {count(len(findings), 'finding')}")
        for f in findings:
            line = f"{f['target']}: {f['message']} [{f['rule']}]"
            print(f"  {line}")
            print(f"::warning file={escape(path)},title={escape(f['rule'])}::{escape(line)}")
        rows.append(f"| `{path}` | {len(findings)} |")

    summary = [
        "## spanlint",
        "",
        f"Checked {count(len(files), 'file')}, {count(total, 'finding')}.",
        "",
        "| File | Findings |",
        "|---|---|",
        *rows,
        "",
    ]
    write("GITHUB_STEP_SUMMARY", "\n".join(summary) + "\n")
    write("GITHUB_OUTPUT", f"findings={total}\nfiles={len(files)}\n")

    print(f"{count(total, 'finding')} in {count(len(files), 'file')}")
    if errors:
        return 1
    if total and fail_on_findings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
