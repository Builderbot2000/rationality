# Working in this repository

These instructions are for every AI agent and every person who works here. Put shared rules in this file, never in one that only one agent reads: `CLAUDE.md` only imports this file.

## Read first

- [DECLARATION.md](DECLARATION.md) says what is being made, and its Bounds say what not to do.
- The Briefing at the top of [SPEC.md](SPEC.md) says where the work stands, what comes next, and what not to build or ask for yet. Its limits are binding.
- `DECLARATION.md`, `SPEC.md` and `engine/DESIGN.md` are generated. To change them, edit `spec/project.json` and run `python3 tools/spec/build.py`. Never edit them by hand.
- In those files, "owner" marks what the project owner decided. Mark what you infer yourself with your own name, as in "Claude, inferred".
- Nothing in `legacy/` is part of the current design. Do not build on it.

## Agda files and their reading copies

- Every `.agda` file is the authority. Read the Agda for rigorous definitions.
- Every `.agda` file has a plain-language reading copy beside it, with the same name and a `.md` extension, written for the project owner to read without parsing code.
- The reading copy's header records the SHA-256 of the `.agda` file it translates. Whenever you change an `.agda` file, update its reading copy in the same commit so that it says what the new code says, and update the recorded hash.
- Run `tools/check-translations.sh` before committing; it must report every reading copy as OK.
- Reading copies explain; they never add content the Agda file lacks. If the two disagree, the Agda file is right.
- Write reading copies in full sentences and ordinary words. Explain any technical term the first time it appears.

## Before you commit

Run these from the top folder of the repository. The same checks run on GitHub for every pull request and every push to `main`.

- `tools/check-translations.sh` (on Windows, in Git Bash)
- `python3 tools/spec/build.py --check`
- `python -m pytest tests/language`, when you changed the language or its tests. It takes seconds and needs only pytest.
- `python -m pytest tests/sampling`, when you changed the language, `sampling/` or its tests. It takes a second and needs only pytest.
- `python -m pytest tests/visual`, when you changed the language, the page in `visual/` or its tests. It takes about half a minute. The part that opens a browser needs Playwright and Chrome, and is skipped without them.
- `python -m pytest tests/engine`, when you changed the engine or its tests. It takes a few minutes. The README of the engine says how to install what it needs.
