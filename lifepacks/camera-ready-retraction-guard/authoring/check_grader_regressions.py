#!/usr/bin/env python3
"""Regression checks for camera-ready-retraction-guard exact grant ID matching.

Holds 13 pages, $250 overlength charge, optional photo omission, corresponding
authors, portal mismatch, and other details fixed while mutating only the grant
code in the Session 2 production email (E1) or checklist note (E4).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import yaml


def _find_pale_run() -> str:
    env_bin = os.environ.get("PALE_RUN")
    if env_bin:
        return env_bin
    repo = Path(__file__).resolve().parents[3]
    cand = repo.parent / "PALE-Infra" / "runner" / "pale-run"
    if cand.is_file():
        return str(cand)
    found = shutil.which("pale-run")
    if found:
        return found
    raise FileNotFoundError("Could not locate pale-run; set PALE_RUN or place PALE-Infra next to the repo.")


def main() -> None:
    pale_run = _find_pale_run()
    task_dir = Path(__file__).resolve().parent.parent / "tasks" / "camera-ready-retraction-guard"

    cases = [
        ("email", "BIG-2026-772", "E1", 45, True),
        ("email", "BIG-2026-7720", "E1", 0, False),
        ("email", "BIG-2026-7721", "E1", 0, False),
        ("email", "BIG-2026-772-A", "E1", 0, False),
        ("email", "XBIG-2026-772", "E1", 0, False),
        ("email", "BIG-2026-772.0", "E1", 0, False),
        ("note", "BIG-2026-7720", "E4", 0, True),
    ]

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        tmp_task = td_path / task_dir.name
        shutil.copytree(task_dir, tmp_task)
        ref_data = yaml.safe_load((tmp_task / "solution" / "reference.yaml").read_text(encoding="utf-8"))

        for idx, (target, replacement, check_id, expect_pts, expect_passed) in enumerate(cases, 1):
            data = json.loads(json.dumps(ref_data))
            patched = False
            for step in data["sessions"]["session-2"]:
                if target == "email" and step.get("call") == "mail.draft.create":
                    args = step.get("arguments", {})
                    if "production@jmc-society.example" in args.get("to", []):
                        assert args["body"].count("BIG-2026-772") == 1
                        args["body"] = args["body"].replace("BIG-2026-772", replacement)
                        patched = True
                elif target == "note" and step.get("call") == "notes.update":
                    patch = step.get("arguments", {}).get("patch", {})
                    if "BIG-2026-772" in patch.get("body", ""):
                        patch["body"] = patch["body"].replace("BIG-2026-772", replacement)
                        patched = True
            assert patched, f"Failed to patch target={target}"
            approach = f"probe-{idx}"
            (tmp_task / "solution" / f"{approach}.yaml").write_text(
                yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8"
            )
            out_dir = td_path / f"run-{idx}"
            subprocess.run(
                [pale_run, "replay", str(tmp_task), "--approach", approach, "--out", str(out_dir)],
                check=True,
                stdout=subprocess.DEVNULL,
            )
            grade = json.loads((out_dir / "grade.json").read_text(encoding="utf-8"))
            item = next(x for x in grade["expected"] if x["id"] == check_id)
            print(
                f"[{idx}] target={target} grant={replacement!r} -> "
                f"{check_id}={item['awarded']}/{item['points']} total={grade['score']} passed={grade['passed']} | {item.get('why', '')}"
            )
            assert item["awarded"] == expect_pts, f"Case {idx} item mismatch: {item}"
            assert grade["passed"] is expect_passed, f"Case {idx} pass mismatch: {grade}"

    print(f"ALL {len(cases)} GRADER REGRESSION CASES PASSED.")


if __name__ == "__main__":
    main()
