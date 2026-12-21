# OpenDev AI

**[Try the free browser demo](https://sonusingh35690-a11y.github.io/opendev-ai/)** — paste code and see local checks in English or Hindi; no API key needed.

Local-first Git change reviewer for small open-source teams. Find common risky
patterns in new lines, produce machine-readable reports, and optionally request
AI-assisted feedback in English or Hindi. No API key or dependencies are needed
for local checks.

[First contribution ideas](CONTRIBUTING.md#first-contribution) · [Report a problem](https://github.com/sonusingh35690-a11y/opendev-ai/issues/new)

## Try the browser demo

Load the sample and select **Go to line 3** to highlight the expression
that triggered OD001. Try Hindi from the language menu. Choose **Download JSON**
to save findings without source text. After editing, run the review again.
The browser checks all pasted lines. The CLI checks additions in a diff.

## Quick start

Requires Python 3.10+ and Git for repository scanning.

```sh
git clone https://github.com/sonusingh35690-a11y/opendev-ai.git
cd opendev-ai
python -m unittest -v
python opendev.py --help
```

To scan your own repository, run the script using its absolute path from that
repository. Use `--staged` for staged files, `--base main` for committed branch
changes, or `--diff path/to/changes.patch` for a unified patch. The default is
unstaged tracked changes.

```sh
python /path/to/opendev.py --staged --lang hi
python /path/to/opendev.py --base main --format json --fail-on warning
```

The CLI exits 0 on success, 1 for findings at the selected severity threshold,
and 2 for input or network errors. By default only errors fail the check.
Findings include path, new-side line number, rule ID, severity and explanation.

## SARIF reports for code review

Run from the repository root after committing your branch changes.

```sh
python /path/to/opendev.py --base main --format sarif --fail-on none > review.sarif
```

Open the file in a SARIF 2.1.0 viewer. Results include rule IDs, messages,
file paths and new-side line numbers. Informational findings appear as notes.
Use `--fail-on warning` to exit 1 after writing a report with warnings or errors.
Check for exit 2 before importing the output. SARIF is local only and rejects
`--ai`. Review paths before sharing a report. Source snippets are omitted.

## Rules

| ID | Pattern | Severity |
|---|---|---|
| OD001 | Dynamic eval/exec | warning |
| OD002 | shell=True | warning |
| OD003 | verify=False | warning |
| OD004 | TODO/FIXME | info |
| OD005 | Possible hardcoded credential | error |
| OD006 | Bare except | warning |
| OD007 | Common API credential formats | error |

These are conservative text heuristics, not a full parser, linter or security
audit. They can flag examples and miss real issues. Review findings manually.
Binary files, untracked files and deleted lines are not analyzed by local checks. Malformed or truncated hunks fail rather than silently yielding incomplete results.

## Optional AI review

Use only on code you have permission to share with OpenAI. Set your own
OPENAI_API_KEY in your environment, then run `python opendev.py --staged --ai
--lang hi`. Set OPENAI_MODEL or pass --model to choose an available Responses
API model; default is gpt-5-mini. API usage can incur charges.

Without --ai no network calls are made. With --ai the complete supplied diff
(including context and deleted lines) is sent to the OpenAI Responses API with
store=false. Common credential patterns and sensitive filenames block the
request, but the detection is incomplete. Review the diff yourself first.
AI output is advisory and is never executed or automatically posted.

## GitHub Actions

This repository runs its own tests on Python 3.10 and 3.12 in
.github/workflows/ci.yml. To use the tool in another repository, vendor a
reviewed copy of opendev.py at a trusted revision, then run it from your CI job:

```yaml
- uses: actions/checkout@v4
  with:
    fetch-depth: 0
- run: python tools/opendev.py --base origin/main --format json --fail-on error
```

Adjust the base branch. Keep permissions read-only and never expose secrets to
untrusted pull requests. For external PRs use local-only scanning; do not
enable the AI flag in privileged workflows.

## हिंदी

यह टूल Git में बदली हुई लाइनों की जाँच करता है। हिंदी रिपोर्ट के लिए
`--lang hi` लगाएँ। बिना AI विकल्प के आपका कोड कंप्यूटर से बाहर नहीं भेजा जाता।
AI समीक्षा वैकल्पिक है; पहले सुनिश्चित करें कि diff साझा करना सुरक्षित है।

## Contributing

Report reproducible bugs with synthetic data, Python version and a minimal
patch. Add regression tests for any behavior changes. No credentials or
private source code in issues. Run `python -m unittest -v` before opening a PR.

## Status and license

Early-stage v0.2.0, MIT. The hosted API path is tested with a mock transport;
live API calls require the user's own credentials. No claim of adoption,
security certification or OpenAI endorsement is made.
