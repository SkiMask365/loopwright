"""Bounded text refinement with a separate, trusted verifier."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path


def refine(task, worker, checker, rounds=4, patience=2):
    if not task.strip() or rounds < 1 or patience < 1:
        raise ValueError("Provide a task and positive limits")
    best = last = names = None
    feedback = {}
    seen = set()
    history = []
    stale = 0
    reason = "budget"
    for number in range(1, rounds + 1):
        draft = worker(dict(task=task, round=number, best=best and best["text"],
                            feedback=feedback, last_attempt=last))
        if not isinstance(draft, str) or not draft.strip():
            raise ValueError("Empty or invalid candidate")
        if draft in seen:
            reason = "repeat"
            break
        seen.add(draft)
        last = draft
        verdict = checker(dict(task=task, candidate=draft))
        if not isinstance(verdict, dict) or type(verdict.get("eligible")) is not bool:
            raise ValueError("Expected boolean eligible")
        checks = verdict.get("checks")
        if not isinstance(checks, dict) or not checks or not all(
            isinstance(k, str) and k.strip() and
            (v is True or isinstance(v, str) and v.strip()) for k, v in checks.items()
        ):
            raise ValueError("Invalid checks")
        if names is not None and names != set(checks):
            raise ValueError("Checklist changed")
        names = set(checks)
        failed = {k: v for k, v in checks.items() if v is not True}
        score = len(names) - len(failed)
        eligible = verdict["eligible"]
        if not eligible and not failed:
            raise ValueError("Rejection needs evidence")
        history.append(dict(round=number, eligible=eligible, passed=score, failed=failed))
        if eligible and (best is None or score > best["passed"]):
            best = dict(text=draft, round=number, passed=score, failed=failed)
            stale = 0
        else:
            stale += 1
        feedback = best["failed"] if best else failed
        if not failed:
            reason = "passed"
            break
        if stale >= patience:
            reason = "stalled"
            break
    return dict(stop=reason, attempts=number, best=best, history=history)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", help="UTF-8 task file")
    parser.add_argument("worker", help="Trusted Python candidate generator")
    parser.add_argument("checker", help="Trusted Python verifier")
    parser.add_argument("--rounds", default=4, type=int)
    parser.add_argument("--patience", default=2, type=int)
    parser.add_argument("--seconds", default=120, type=int, help="Total adapter deadline")
    args = parser.parse_args()
    deadline = time.monotonic() + args.seconds

    def call(path, payload):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Deadline exceeded")
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "--", path],
            input=json.dumps(payload).encode(), capture_output=True,
            check=True, timeout=remaining,
        )
        return result.stdout.decode("utf-8")

    try:
        report = refine(Path(args.task).read_text(encoding="utf-8-sig"),
                        lambda p: call(args.worker, p),
                        lambda p: json.loads(call(args.checker, p)),
                        args.rounds, args.patience)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(json.dumps(dict(stop="error", error=str(error))), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0 if report["stop"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
