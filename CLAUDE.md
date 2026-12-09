# CLAUDE.md

I am a Python beginner. Please follow these rules in this project.

## Tools
- Python only.
- Use uv for packages (`uv add`, `uv run`). Do not use pip.
- Use Streamlit for the interface. Run the app with `uv run streamlit run main.py`.
- Use SQLite for data (the file `app.db`).

## How to work with me
- Keep code simple. Prefer a few clear lines over clever ones.
- Explain what you changed and why, in plain words.
- Ask me before adding any package, or anything that costs money.

## Safety
- Never put passwords, API keys or other secrets in code. Keep them in `.env` or
  `.streamlit/secrets.toml` (both are ignored by Git).
- No real patient data, ever. Use made-up example data only.

## Testing
- Test every change with pytest: `uv run pytest`.
- Add or update a test when you change behaviour.

## Publishing
- The app is online (Streamlit Community Cloud) and redeploys from the `main` branch on GitHub.
- After a change: run the tests. Only if they all pass, commit and push to `main`.
- Never commit secrets or `app.db`.

## Exception: JavaScript
- `src/my_first_app/components.py` contains a little JavaScript. Python can't read
  key presses in the browser (letters, Enter, space to jump) or make live music.
  Everything else stays Python.
- `src/my_first_app/world.py` is the walkable Pippop world (canvas, three maps), also JavaScript.
- `src/my_first_app/jump.py` is the Jump World platformer (canvas), also JavaScript. The levels
  themselves are Python data.
- `components.py` also saves the player's progress in the browser (localStorage), because the
  online server forgets its database on every restart.
- The game is called Pippop. Plan and architecture: see `PLAN.md`. Prompt for future work: `PROMPT.md`.
