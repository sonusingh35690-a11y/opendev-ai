# Contributing to OpenDev AI

Thank you for trying the project. Feedback and small, well-tested changes are welcome.

## First contribution

Try the [browser demo](https://sonusingh35690-a11y.github.io/opendev-ai/) on your phone or laptop.
Pick one small task and [check existing issues](https://github.com/sonusingh35690-a11y/opendev-ai/issues) before starting.

- **No setup needed.** Load the sample, switch to Hindi, and use the line
  buttons. Expect four findings on lines 2 through 5. If a message is unclear,
  [suggest a translation](https://github.com/sonusingh35690-a11y/opendev-ai/issues/new) with the rule ID and your wording.
- **First Python test.** Add a test in `test_opendev.py` that runs the clean
  patch through the SARIF CLI. Check exit code 0 and an empty results array.
  Use the existing patch helper and a temporary file.
- **First UI change.** Translate the empty editor hint in `index.html` when
  Hindi is selected. Check both languages after Clear and Load sample.

Use only invented snippets. The JSON download includes rule messages and
line numbers. Check the file before sharing it publicly.

## Try the example without an API key

From the repository root, run:

```sh
python opendev.py --diff example.diff --format json
python opendev.py --diff example.diff --lang hi
python -m unittest -v
```

The synthetic example is intentionally unsafe code shown as a diff, not executable
code. The expected local output is two findings: OD004 (TODO) on line 2 and
OD001 (dynamic evaluation) on line 3. The default exit status is 0 because
neither finding is an error. Use --fail-on warning to get exit status 1.

## Report a problem

Open a GitHub issue with the Python version, operating system, minimal synthetic
diff, command, expected result, and observed result. Do not include API keys,
private code, client information, or credentials.

## Submit a change

1. Fork the repository and create a focused branch.
2. Add a regression test and update the documentation if behavior changes.
3. Run python -m unittest -v and try the example locally.
4. Open a pull request describing the problem and what your tests cover.

Keep default checks local-only and dependency-free. AI feedback must remain
explicitly opt-in. Do not introduce automatic execution of model output.

## Development priorities

- Improve quoted filename and malformed patch handling.
- Add more realistic regression fixtures and evaluate false positives.
- Document safe CI setup for external contributor pull requests.
- Collect real user feedback before expanding detection rules.

This project is early-stage; findings and AI feedback require human review.
