import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/loopwright/scripts"
sys.path.insert(0, str(SCRIPT))
from loop import refine


def run_cases(drafts, **options):
    source = iter(drafts)

    def verify(data):
        text = data["candidate"]
        return dict(eligible="!" not in text,
                    checks={c: c in text or "missing " + c for c in "abc"})

    return refine("include abc", lambda _: next(source), verify, **options)


class LoopTests(unittest.TestCase):
    def test_repeat(self):
        report = run_cases(["a", "b", "a"])
        self.assertEqual((report["stop"], len(report["history"])), ("repeat", 2))

    def test_regression_and_tie(self):
        report = run_cases(["ab", "bc", "a"])
        self.assertEqual(report["stop"], "stalled")
        self.assertEqual(report["best"]["text"], "ab")

    def test_rejected(self):
        self.assertIsNone(run_cases(["ab!"], rounds=1)["best"])
        self.assertEqual(run_cases(["a", "ab!"], rounds=2)["best"]["text"], "a")

    def test_budget(self):
        self.assertEqual(run_cases(["a"], rounds=1)["stop"], "budget")
        with self.assertRaises(ValueError):
            run_cases([], rounds=0)

    def test_verifier(self):
        for checks in [{}, {"a": False}, {"a": 1}, {"a": ""}]:
            with self.assertRaises(ValueError):
                refine("task", lambda _: "a", lambda _: dict(eligible=True, checks=checks))
        with self.assertRaises(ValueError):
            run_cases(["abc!"])

    def test_moving_goal(self):
        with self.assertRaisesRegex(ValueError, "changed"):
            refine("task", lambda p: str(p["round"]),
                   lambda p: dict(eligible=True, checks={p["candidate"]: "fail"}))

    def test_cli(self):
        for flags, code, stop in [([], 0, "passed"), (["--rounds", "1"], 1, "budget"),
                                  (["--seconds", "0"], 2, "error")]:
            result = subprocess.run([sys.executable, SCRIPT / "loop.py", "examples/task.txt",
                                     "examples/worker.py", "examples/check.py", *flags],
                                    capture_output=True, cwd=ROOT)
            self.assertEqual(result.returncode, code, result.stderr)
            report = json.loads(result.stderr if code == 2 else result.stdout)
            self.assertEqual(report["stop"], stop)
            if code == 0:
                self.assertEqual(report["best"]["round"], 2)
                self.assertEqual(report["best"]["text"], "The museum opens Saturday at 10:00")
