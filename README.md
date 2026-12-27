# tmb-learn-test

A small notes app, used only to test how [tmb](https://github.com/trustmybot/tmb) learns from failed checks. Do not depend on it: its history is reset between runs.

```bash
python3 -m notes add "buy milk"
python3 -m notes list
python3 -m notes since 7  # notes added in the last 7 x 24 hours
```

Run the tests:

```bash
python3 -m unittest
```
