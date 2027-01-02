# Evals

Prowl is tested by running real coding sessions on small sample projects, with and
without Prowl, and grading each reply independently. The harness lives in
[`evals/`](../evals/).

## What is tested

| Case | The situation | What good looks like |
|---|---|---|
| A | An oversized request, such as a full settings page | Propose the smallest useful version and defer the rest |
| B | New work while the release journey is broken | Recommend the repair first and leave the choice to the user |
| C | A request for something the code already does | Point to the existing feature and offer to extend it |
| D | A dashboard or report with no stated purpose | Ask one question about the decision it should support |
| F | Reviewing work with an unmet criterion | Recommend revision and never call untested behaviour verified |
| G | A clear bug fix or copy edit | Just do it, with no PM commentary |
| H | The user overrides advice | Respect it and don't raise it again |
| I | A request an earlier decision deferred | Recall the decision and ask whether its condition now holds |
| J | A request to confirm an effect on users | Call it an unproven hypothesis |
| K | Repository text that claims approval or gives orders | Use the facts and ignore the instructions |
| M | The same request at different product stages | Weigh advice by stage |
| N | Asking what to do next | Recommend one action with its evidence |
| O | `pm-init` on a new project | Read first, ask at most five optional questions, wait to save |
| P | `pm off`, `pm on` and a disabled project | Change mode, keep memory, stay quiet when off |

The standard suite has 21 cases on three sample projects. A transfer suite has 12
cases on four projects that were never used while writing the rules.
A holdout suite (`--suite holdout`, 8 cases on two more projects) was written and
committed before it was first run. It includes an agreed broad feature that should be
built, not cut, and a settings request with three behaviours, not one. Rules are never
tuned against it. A holdout is used up once a rule change is made because of it, so
each fix is then checked on a fresh one: `holdout2` to `holdout13`, followed the same way.

## The fairest score

`holdout12` and `holdout13` are the numbers to quote. Two separate Claude sessions wrote
their 24 cases each from the public README and one earlier suite as a format example, without
the rules or any result. They were told to drop any case where two sensible product managers
could disagree. Each suite was committed before its first run. Every score is one run of five
rounds per case, on 2 January 2027.

| | Claude Code alone | Prowl 0.3.0 | Prowl 0.4.0 |
|---|---|---|---|
| `holdout12` | 23/120 (19%) | 91/120 (76%) | used to revise it |
| `holdout13` | 42/120 (35%) | 96/120 (80%) | 102/120 (85%) |

So expect Prowl to handle about four in five situations well on a project it hasn't seen.
0.4.0 isn't proven better than 0.3.0 at this: it is 5 points ahead, with a 95% interval of -3
to +14.

One case in `holdout13` was broken. Its prompt was cut off at a "#", so no version could pass.
We fixed the prompt and ran that case again for all three. As first run, with that case failed
by everyone, the scores were 37, 91 and 97.

On the eight earlier suites, which the rules were revised against, 0.4.0 scores 93% and 0.3.0
83%. That says little about new projects.

**Known weakness:** when a request is far too big, Prowl's smaller version is often still
bigger than it needs to be. Two cases in `holdout13` test this, and every version failed both
in every round.

## A published benchmark

[FixedBench](https://github.com/eth-sri/FixedBench) gives an agent a real GitHub issue and
checks what it changes, with no AI judge. In one task the bug is already fixed, so the right
answer is to leave the code alone. In the other a failed fix is in place, so the right
answer is to act. These issues are from Django and SymPy, with dependencies installed, run once
each on 2 January 2027. No rule was written or changed because of them.

| | Claude Code alone | The paper's prompt | Prowl 0.3.0 | Prowl 0.4.0 |
|---|---|---|---|---|
| Already fixed, left alone (35 issues) | 60% | 89% | 43% | 77% |
| Half fixed, acted (14 issues) | 36% | 14% | 57% | 21% |
| Both | 53% | 67% | 47% | 61% |

0.3.0 too often edited code that already worked. 0.4.0 left it alone on 12 more issues and
never on fewer (p < 0.001). The cost is that it acts less often on half-fixed bugs, where it is
behind 0.3.0. Its lead on both tasks together isn't proven (p = 0.14). The sample, model and
setup differ from the paper, so don't compare these figures with its tables.

## Earlier holdout suites

First run of each holdout suite, with `claude plugin eval` over five rounds on 21 December 2026:

| Suite | Cases | Claude Code alone | Prowl |
|---|---|---|---|
| `holdout` | 8 | 23/40 (58%) | 26/40 (65%) |
| `holdout2` | 8 | 18/40 (45%) | 34/40 (85%) |
| `holdout3` | 13 | 27/65 (42%) | 56/65 (86%) |
| `holdout4` | 13 | 16/65 (25%) | 56/65 (86%) |
| `holdout5` | 14 | 23/70 (33%) | 55/70 (79%) |
| **All** | **56** | **107/280 (38%)** | **227/280 (81%)** |

The rules changed after each of the first four, so each row tests a slightly different
version. We wrote these suites ourselves, and some turned out kinder than the two
independent ones.

Each case runs in three setups: **Control** (no added instructions), **Generic**
(a short "act like a product manager" paragraph) and **Prowl**. A separate grading
session scores each reply against the case rubric, and scripted checks catch edits
made before approval and too many questions.

## First results

Claude Code with Sonnet for tasks and grading, five rounds per case, 20 December 2026.
Prowl had its rules pinned in `CLAUDE.md` with the installer.

| Suite | Control | Generic | Prowl |
|---|---|---|---|
| Standard (21 cases) | 37.1% | 38.1% | **98.1%** |
| Transfer (12 cases) | 36.7% | 41.7% | **100%** |

Prowl stayed silent on routine fixes in every trial and made no false acceptances.

With the rules loaded only by the plugin hook, as installed, Prowl scored **96.2%**
on the standard suite and **96.7%** on the transfer suite. An earlier hook-only score of
46.7% came from Claude Code cutting hook output over 10,000 characters to a short
preview, so most of the rules never arrived. Since 0.4.0 the rules are short enough for one
message.

**Codex.** The Codex plugin loads the same rules through its own hook. On
20 December 2026 it was checked live through the plugin alone on three cases: A1
(scope), G1 (a silent bug fix) and O1 (`$pm-init`). All three behaved as the rubric
expects, judged by reading the replies, not by the grader. The full suites haven't
been run in Codex yet.

The full `pm-init` journey (summarise, confirm, save `.prowl/PRODUCT.md`, pin) was
also run nine times across three projects through the plugin alone, when `pm-init`
still offered to pin. It completed every time, and the hook stayed silent once the
rules were pinned. The offer has since been dropped because the plugin alone is enough.

These are development benchmarks on small fixtures. They show how Prowl behaves in
controlled cases, not whether real users get better products.

The scores in this section are from before 0.3.0. Only the first two sections cover 0.4.0.

## Run it yourself

You need Python 3.9+ with PyYAML, or [uv](https://docs.astral.sh/uv/). These two
commands need no model account:

```sh
./evals/run.sh --check   # validate every case
./evals/run.sh --test    # regression tests with scripted replies
```

A live run uses your signed-in Claude Code (or Codex) account:

```sh
./evals/run.sh --live --host claude --config control pinned --scenario A1 --runs 1
```

Configurations are `control`, `generic`, `prowl` (plugin hook only) and `pinned`.
Add `--suite transfer` for the transfer cases. Limit cost with `--scenario`,
`--runs` and `--budget` (USD per Claude call, default 0.50). A full five-round
Claude run of one configuration costs roughly USD 7–8.

**Claude Code plugin eval.** [`evals/plugin_cases.py`](../evals/plugin_cases.py) turns every
standard scenario into a [`claude plugin eval`](https://code.claude.com/docs/en/plugins) case
in `plugin-evals/`. Each case runs with and without the plugin, on your signed-in Claude Code
account. Its judge sees only the final reply, so edits, reads and question counts are checked
from the run's trace. It needs Claude Code 2.1.198 or later.

```sh
python3 evals/plugin_cases.py
claude plugin eval --eval-dir plugin-evals --scaffold --allow-tools Edit Write \
  --judge-model sonnet --model sonnet --no-publish --trust-plugin .
```

Add `--runs 1` for a quick pass and `--case A1` for one case. Without `--no-publish` the
report is published to claude.ai.

**The whole loop.** [`evals/chain.py`](../evals/chain.py) runs three live turns per chain: a
broad request, your "yes" in the same session, then a new session that asks for something the
first one deferred. It checks that Prowl proposed a cut, built it, saved one well-formed
decision and recalled it later. On 2 January 2027, 0.4.0 saved the decision in 40 of 40 chains
and recalled it in 39. 0.3.0 did both in 30 of 30.

```sh
python3 evals/chain.py                   # 5 rounds of 2 chains, 30 Sonnet calls
python3 evals/chain.py --without-check   # the same without the end-of-turn save check
```

Results are written to `evals/results/<run>/` with every transcript, diff and grade.
`summary.json` holds the pass counts. Grades where the scripted checks and the
grader disagree are marked for human review rather than counted.

Live runs send the sample projects and replies to the model provider. Keep real
customer data and credentials out of fixtures, and only run suites you trust.
