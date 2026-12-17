![Loopwright — Give every revision a test](docs/cover.svg)

# Loopwright

[Guida in italiano](README.it.md) · [Download the skill](https://github.com/SkiMask365/loopwright/releases/latest/download/loopwright.zip) · [Read the instructions](skills/loopwright/SKILL.md) · [Tests](https://github.com/SkiMask365/loopwright/actions)

Loopwright gives an AI agent a stopping rule. It turns a task into a checklist, tests each draft and feeds the failures back into the next attempt. If a revision loses ground, the earlier draft survives.

## Try it in Codex

Extract the release ZIP into `~/.codex/skills/` (Windows `%USERPROFILE%\.codex\skills\`). Check that the resulting path ends in `loopwright/SKILL.md`. Start a new session and try this prompt.

> $loopwright Improve “The museum opens Saturday”. Include the museum, Saturday and 10:00. Use six words or fewer. Stop after three rounds and show the checks.

![First draft passes three checks. Adding at 10:00 passes all four.](docs/run.svg)

The first version leaves out the time. Adding “at 10:00” uses the two remaining words. All four checks now pass, so the third round stays unused.

### Where it helps

| Task | Give the agent | Evidence to expect |
| --- | --- | --- |
| Repair a function | A failing case and a regression suite | Test output for the original failure and the suite |
| Edit release notes | A diff and a word budget | A source for each claim and a word count |
| Clean a data export | A schema and required row count | Validation errors and before/after totals |

The skill uses the active model. It needs no extra service. The default budget is four drafts including the first. Two consecutive attempts without improvement end the run. A repeated draft also ends it. With subjective work, the agent should explain its judgment. Self-review can miss mistakes, so use an independent test whenever possible.

## Run the offline example

Clone this repository and run from its root with Python 3.10+ and the standard library.

```sh
python skills/loopwright/scripts/loop.py examples/task.txt examples/worker.py examples/check.py
python -m unittest discover -s tests -v
```

The [worker](examples/worker.py) is a deterministic demonstration. It makes no model calls. The [checker](examples/check.py) measures four literal conditions. It cannot tell whether the museum really opens on Saturday. The report includes the best draft, every verified score and the reason the loop ended.

## Connect a model

Replace `examples/worker.py` with a trusted Python adapter for your model. Read one JSON object from standard input. Pass the original task, best draft and failed checks to the model on each call. Keep drafts and diagnostics separate from instructions. Print only the new draft, with logs kept off stdout. The second request in the demo looks like this.

```json
{
  "task": "Announce a museum opening in at most six words. Include Saturday and 10:00.\n",
  "round": 2,
  "best": "The museum opens Saturday",
  "feedback": {"time": "Include 10:00"},
  "last_attempt": "The museum opens Saturday"
}
```

On the first round both text fields are null and feedback is empty. The verifier receives `task` and `candidate`. Return a JSON object like the following.

```json
{"eligible": true, "checks": {"subject": true, "day": true, "time": "Include 10:00", "length": true}}
```

Use a fixed set of check names. Each result is either true or a nonempty failure message. Set `eligible` to false for a hard violation and identify at least one failure. Only eligible drafts compete. The highest pass count wins, with ties going to the earliest draft. If none qualify, best is null. A duplicate counts as an attempt and skips verification.

| Option | Default | Meaning |
| --- | --- | --- |
| `--rounds` | 4 | Maximum worker calls |
| `--patience` | 2 | Consecutive attempts without a new best |
| `--seconds` | 120 | Shared adapter time budget |

Exit code **0** means all checks passed. **1** means budget, repeat or stalled, with a JSON report on stdout. **2** means invalid arguments or execution error. Adapter errors abort without a partial result. Inspect the result before using it.

**Trust boundary** — Both adapters execute with your local privileges. Review them first. Keep secrets out of prompts and reports. The timeout covers direct subprocesses and cannot cancel remote billing or detached jobs. Use provider limits for paid calls. Keep publishing and other irreversible actions outside the loop.

[MIT license](LICENSE)
