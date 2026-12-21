# Contributing to OpenDev AI

Thank you for trying the project. Feedback and small, well-tested changes are welcome.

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
