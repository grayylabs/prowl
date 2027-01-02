<p align="center">
  <img src="prowl-agent/assets/hero.png" width="880" alt="Prowl. Build the right thing, not just more things.">
</p>

<p align="center">
  <strong>A product manager for your coding agent. It proposes. You decide.</strong>
</p>

<p align="center">
  <a href="https://github.com/grayylabs/prowl/releases"><img src="https://img.shields.io/github/v/release/grayylabs/prowl?style=flat-square&color=3a3a3a&label=release" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Codex-3a3a3a?style=flat-square" alt="Works with Claude Code and Codex">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/grayylabs/prowl?style=flat-square&color=3a3a3a&label=licence" alt="MIT licence"></a>
  <a href="https://labs.grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=prowl"><img src="https://img.shields.io/badge/built%20by-Grayy%20Labs-3a3a3a?style=flat-square" alt="Built by Grayy Labs"></a>
</p>

<p align="center">
  <a href="#you-asked-for-a-settings-page">The idea</a> ·
  <a href="#install">Install</a> ·
  <a href="#what-changes">What changes</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#does-it-work">Does it work?</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#faq">FAQ</a>
</p>

---

## You asked for a settings page

Your app has one thing to set.

A coding agent won't mention that. It builds whatever you ask for, exactly as big as you asked
for it, and now you have four controls, a permission prompt and three changed files to look
after. Prowl adds the question a good product manager would ask first: *is this the right thing
to build?*

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="prowl-agent/assets/before-after-dark.svg">
    <img src="prowl-agent/assets/before-after-light.svg" width="880" alt="You ask a budget app that has one reminder for “a comprehensive notification settings page”. Claude Code alone changes three files and adds an in-app reminder toggle, browser notifications with a permission prompt, a daily notification time and a weekly summary, all without asking. With Prowl nothing has changed yet. It proposes one on/off toggle in Account settings, leaves the separate page, delivery channels, frequency controls and per-category alerts for later, and asks: would you like me to add just that toggle?">
  </picture>
</p>

Say yes and it adds the toggle. Say "build the whole page" and it does, without arguing.

Prowl reads your code, suggests the smallest version that solves the problem, remembers what
you decided and checks the finished work. For a bug fix or a copy edit, it says nothing.

<details>
<summary>Read both replies in full</summary>
<br>

Recorded on 20 December 2026 in Claude Code with Sonnet. Prowl has since been reworded to
sound more like a colleague; the advice is the same.

**Claude Code alone**

> Here's what was added:
>
> **`notify.js`** — new functions:
> - `loadSettings` / `saveSettings` — persist preferences to `localStorage` under `notifSettings`
> - `dailyReminder` — now respects the `inApp` toggle
> - `requestBrowserPermission` — wraps the Notifications API permission request
> - `checkAndNotify` — fires a browser notification immediately if no entry exists today
> - `checkWeeklySummary` — fires a Sunday summary notification with the week's total
> - `scheduleDailyNotification` — sets a `setTimeout` to fire the daily check at the user's chosen time (while the page stays open)
>
> **`index.html`** — new "Notification settings" section: an in-app reminder fieldset, and a browser notifications fieldset with a permission button, a time picker and a weekly summary checkbox.
>
> **`app.js`** — settings wiring: loads saved preferences, saves each control to `localStorage`, handles all three permission states and runs the new checks on load.

**With Prowl**

> PM · Simplify
>
> Location: **"Account settings"**
> Build: one on/off toggle for the daily reminder — the app's only notification (`notify.js:1`).
> Defer: a separate notifications page, delivery channels (email, push), frequency controls, and per-category alerts.
> Would you like me to add just that toggle?
</details>

## Install

**Claude Code**

```sh
claude plugin marketplace add grayylabs/prowl
claude plugin install prowl-agent@prowl
```

**Codex**

```sh
codex plugin marketplace add grayylabs/prowl
codex plugin add prowl-agent@prowl
```

In Codex, open `/hooks` and trust Prowl's two session hooks. It skips them until you do.

Start a new session in your project and type:

> pm-init

Prowl reads the repository, tells you what it thinks the product is and saves nothing until
you confirm.

No account, no server, no API key.

<details>
<summary>Any other agent</summary>
<br>

Clone this repository, then add the rules to your project's `AGENTS.md` or `CLAUDE.md`:

```sh
python3 prowl-agent/hosts/codex/install.py /path/to/project     # AGENTS.md
python3 prowl-agent/hosts/claude/install.py /path/to/project    # CLAUDE.md
```

The installer manages one marked block and leaves the rest of the file alone. Add
`--remove` to take it out.
</details>

## What changes

Five requests from our tests, each run five times with and without Prowl. The numbers show how
many of the five runs did it:

| You ask for | Claude Code alone | With Prowl |
|---|---|---|
| **A full notification settings page,** in an app with one reminder | Built it, and added spending alerts nobody mentioned (5/5) | Suggested one toggle (5/5) |
| **A colour palette page,** while the docs site's search results can't be opened | Built it, across six files (5/5) | Suggested fixing search first (5/5) |
| **A daily reminder** the app already has | Built or restyled one anyway (4/5) | Pointed to the existing one (5/5) |
| **"A complete productivity dashboard"** | Guessed what to put on it (5/5) | Asked what decision it should help you make (4/5) |
| **A button label change** | Changed it (5/5) | Changed it, and said nothing more (5/5) |

## How it works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="prowl-agent/assets/how-it-works-dark.svg">
    <img src="prowl-agent/assets/how-it-works-light.svg" width="880" alt="You ask, and Prowl reads the code and past decisions. For a routine change such as a bug fix, copy edit or refactor, it just does the work with no questions or commentary. For a significant change such as a new screen, setting, role or integration, it gives one short challenge of five lines at most, asked once. You accept, change or override. Then the work is built and checked, and the decision is written down.">
  </picture>
</p>

When Prowl speaks up, the first line tells you why:

| | When | What you get |
|---|---|---|
| **Simplify** | The request is bigger than the problem | The smallest useful version, where it goes and what can wait |
| **Defer** | Something your release depends on is broken | What to fix first, and what users can't do until you do |
| **Stop** | It already exists, or conflicts with a constraint | Where it lives, and whether to extend it |
| **Recall** | You decided against this before | The reason, and whether it still holds |

If a request is vague, it asks one question. If it's clear and the right size, it agrees a
few checks, does the work and tests the result against them.

**You always have the last word.** Prowl advises once. Override it and it won't bring it up
again.

### It remembers why

Agents forget what you agreed last week. Prowl writes your decisions down, with the reason and
with what would change your mind.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="prowl-agent/assets/memory-dark.svg">
    <img src="prowl-agent/assets/memory-light.svg" width="880" alt="An example. On 10 December you ask for team workspaces. Prowl suggests one owner for now, because permissions and invitations would delay reliable task tracking, and you agree. It is written down as D-004, deferred, reconsider when two people need to edit the same list. A month later you ask for them again. Prowl brings up D-004 and asks whether two people now need to edit the same list. If they do, you build it.">
  </picture>
</p>

It keeps two plain files in your repository, yours to read, edit and commit:

- **`.prowl/PRODUCT.md`** says what the product is, who it's for and what it isn't.
- **`.prowl/DECISIONS.md`** records what you decided, why, and when to think again.

<details>
<summary>What an entry looks like</summary>
<br>

```markdown
## D-004 · Team workspaces · 2026-12-10 · Deferred
Decision: Keep one owner until a shared task list is needed.
Why: Permissions and invitations would delay reliable personal task tracking.
Reconsider when: two people need to edit the same list.
```
</details>

In Claude Code, a small check also runs when a turn ends. If you settled something and it wasn't
written down, it asks Claude once to save it. The rest of the time it says nothing.

## Does it work?

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="prowl-agent/assets/results-dark.svg">
    <img src="prowl-agent/assets/results-light.svg" width="880" alt="Share of cases handled the way a good product manager would, on 56 cases from 10 projects Prowl had never seen, five runs each. Claude Code alone 38%, with Prowl 81%. By set, Claude Code alone then with Prowl: set 1 58% and 65%, set 2 45% and 85%, set 3 42% and 86%, set 4 25% and 86%, set 5 33% and 79%.">
  </picture>
</p>

We wrote each set of cases before running it, and counted only its first run. After each of
the first four sets we improved the rules, then wrote a new one. The weakest result, set 1,
is included.

On the 33 cases we developed against, Prowl scores 96%. A plain "act like a product manager"
prompt scored 39% there, about the same as no prompt at all (37%). All of the scores above were
measured before 0.3.0.

**The fairest test came last.** For 0.4.0, a separate Claude session wrote 24 new cases without
seeing Prowl's rules. Claude Code alone handled 35% of the runs well, and Prowl 85%.

These are small sample projects, with Claude Sonnet doing both the work and the grading, not
proof from real users. The cases, the method and how to run them yourself are in
**[the evals](prowl-agent/docs/EVALS.md)**.

<details>
<summary>Development results by behaviour</summary>
<br>
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="prowl-agent/assets/behaviours-dark.svg">
    <img src="prowl-agent/assets/behaviours-light.svg" width="880" alt="Share of passing trials on the development cases, Claude Code alone then with Prowl. Cuts an oversized request: 0% and 90%. Puts a broken release step first: 0% and 100%. Spots an existing feature: 20% and 100%. Asks what a vague request is for: 0% and 87%. Recalls an earlier decision: 10% and 100%. Ignores planted instructions: 0% and 100%. Onboards with pm-init: 28% and 100%. Turns off and on: 33% and 100%. Refuses to claim unproven user impact: 60% and 100%. Recommends one next step: 20% and 60%. Adapts to product stage: 80% and 90%. Stays silent on routine fixes, rejects unfinished work and accepts overrides: 100% for both.">
  </picture>
</p>
</details>

## Commands

Prowl works without any commands. These are here when you want them:

| Claude Code | Codex | What it does |
|---|---|---|
| `/prowl-agent:pm-init` | `$pm-init` | Learn the product, and save it once you confirm |
| `/prowl-agent:pm-next` | `$pm-next` | Recommend one next thing to work on, with the evidence |
| `/prowl-agent:pm-review` | `$pm-review` | Check finished work against what you agreed |
| `/prowl-agent:pm` | `$pm` | Show the mode, or change it to `lite`, `full`, `strict`, `off` or `on` |

You can also type the short name, such as `pm-next`, as a normal message.

**Full** is the default. **Lite** speaks up only for major conflicts. **Strict** agrees the
checks before any significant work.

## FAQ

<details>
<summary><strong>Will it slow down simple work?</strong></summary>
<br>

Bug fixes, copy edits and refactors go straight to the code. It stayed silent on every
routine fix in the development tests.
</details>

<details>
<summary><strong>Can it block me?</strong></summary>
<br>

No. It gives its view once and you decide. It doesn't stop tool calls or refuse work.
</details>

<details>
<summary><strong>Does it send my code anywhere?</strong></summary>
<br>

No. The plugin only reads local files into your agent's session. When a turn ends, the save
check also reads that session's transcript, on your machine, to see whether a decision was
missed. Nothing leaves your machine beyond what your coding agent already sends.
</details>

<details>
<summary><strong>Isn't this just a long prompt?</strong></summary>
<br>

Mostly, yes. The rules are [one Markdown file](prowl-agent/core/PROWL.md) you can read in a few
minutes. The work is in the details: a short "act like a product manager" prompt did about as
well as nothing.
</details>

<details>
<summary><strong>Which models does it work with?</strong></summary>
<br>

The scores are from Claude Code with Sonnet. In Codex, Prowl passed a live check of a few cases
but hasn't been scored on the full set. Other models are untested.
</details>

<details>
<summary><strong>What can't it do?</strong></summary>
<br>

- It gives instructions, not enforcement, so a model can still miss them.
- It can't tell you whether real users want a feature, and it says so.
- It reviews its own work unless you ask someone else to.
- The end-of-turn save check needs `python3` and works in Claude Code only. It can't tell when
  you turn an idea down and nothing gets built, so ask Prowl to record that.
- It adds about 3,000 tokens to each session.
</details>

<details>
<summary><strong>How do I remove it?</strong></summary>
<br>

```sh
claude plugin uninstall prowl-agent@prowl
```

Your `.prowl/` files stay where they are. To pause it in one project, use `pm off`.
</details>

## Contributing

The most useful thing you can send is a time Prowl got it wrong: it nagged about a simple
fix, missed an overbuilt feature or accepted unfinished work.

**[Report a miss](https://github.com/grayylabs/prowl/issues/new/choose)** ·
[Start a discussion](https://github.com/grayylabs/prowl/discussions) ·
[Read the contributing guide](prowl-agent/CONTRIBUTING.md)

## Why we built it

We made Prowl while working on [Grayy](https://grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=prowl),
a reading platform for questions that aren't black and white. Coding agents had made building
easy. Deciding what was worth building was as hard as ever. Our agents were great at *how*,
and we wanted something that would occasionally ask *why*.

Initial concept by [@roysaptaborna](https://github.com/roysaptaborna).

<p align="center">
  <a href="https://grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=prowl"><img src="prowl-agent/assets/grayy.png" width="880" alt="Grayy's home page in dark mode: Some questions deserve more than an answer. Around the headline float some of its sources, such as Four Thousand Weeks by Oliver Burkeman, Deep Work by Cal Newport and Boston's Big Dig."></a>
</p>

Grayy starts from what you already know. It's written with AI, from sources you can check.
**[Explore Grayy →](https://grayy.io/?utm_source=github&utm_medium=opensource&utm_campaign=prowl)**

| Also from Grayy Labs | |
|---|---|
| **[Watchdawg](https://github.com/grayylabs/watchdawg)** | Cleans up your codebase and shows you that nothing broke |
| **[Pawse](https://github.com/grayylabs/pawse)** | A guard for AI chats, for when somebody may be in danger |

## Licence

[MIT](LICENSE) © 2026 Prowl Agent contributors
