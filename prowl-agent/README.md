<p align="center">
  <a href="https://github.com/grayylabs/prowl"><img src="assets/prowl-mark.png" width="112" alt="Prowl"></a>
</p>

<h1 align="center">Prowl Agent</h1>

<p align="center">
  <strong>A product manager for your coding agent.</strong><br>
  It proposes. You decide.
</p>

Prowl suggests the smallest version that solves the problem, remembers what you decided and
checks the finished work. For a bug fix or a copy edit, it says nothing.

```sh
claude plugin marketplace add grayylabs/prowl
claude plugin install prowl-agent@prowl
```

**[See the demo, results and Codex install →](https://github.com/grayylabs/prowl#readme)**

| In this folder | |
|---|---|
| [`core/PROWL.md`](core/PROWL.md) | The rules. Everything else loads or tests them |
| [`commands/`](commands), [`hooks/`](hooks), [`hosts/`](hosts) | The Claude Code and Codex plugins, and the installers |
| [`evals/`](evals), [`plugin-evals/`](plugin-evals) | The test cases. [How they work](docs/EVALS.md) |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to change Prowl |
