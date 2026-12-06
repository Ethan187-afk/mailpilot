# Contributing

```bash
pip install -e .
python -m unittest discover -s tests -v     # no extra dependency; Node (optional) enables the UI test
```

- **Translations**: edit the `I18N` object in `src/mailpilot/web_ui.py` and server messages in `src/mailpilot/i18n.py`. Tests fail if a key is missing in one language.
- **AI providers**: add a class with `complete(system, user) -> str` in `llm.py` and register it in `PROVIDERS` and `settings.py`.
- **Mail providers**: add an entry in `providers.py` and the matching `<provider>_1…4` strings in the UI.
- Keep it dependency-free (standard library only) and French/English strings in sync.
