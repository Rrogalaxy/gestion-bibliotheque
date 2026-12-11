# Copilot instructions

## Project overview

This is a French-language desktop library-management application for a POO course project. It uses Python, CustomTkinter for the GUI, and SQLAlchemy with SQLite for a partially implemented persistence layer.

## Setup and commands

Create and activate a virtual environment from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run the desktop application:

```bash
python main.py
```

The application requires a graphical desktop session.

There is currently no test suite or test runner configuration. There is no lint/type-check configuration in the repository. Use byte-compilation as the available repository-wide syntax check:

```bash
python -m compileall -q main.py classes controller view
```

To compile a single Python file while changing it:

```bash
python -m py_compile path/to/file.py
```

Do not add a test command assuming one framework exists; no `pytest`, `unittest`, Ruff, Mypy, or similar configuration is present.

## Architecture

- `main.py` is the executable entry point. It loads `default_values.json` and creates `view.app.App`.
- `view/app.py` owns the root CustomTkinter window, navigation, active librarian, top bar, profile menu, and page lifecycle.
- `view/pages.py` contains the main application screens. `App.PAGES` maps names such as `home`, `loans`, `readers`, `books`, `orders`, and `admin` to page classes.
- `view/dialogs.py` contains modal workflows for authentication and CRUD operations.
- `view/ui.py` provides shared CustomTkinter components (buttons, tables, tags, fields, avatars, and cards).
- `view/theme.py` contains the Figma-derived color constants and Inter/Lora font selection; call `theme.init_fonts()` once before building the UI.
- `view/data.py` is the active in-memory data layer. `App.store` is a `Store` instance seeded by `_seed()`, and pages/dialogs mutate it through public methods.
- `classes/` contains SQLAlchemy ORM models and `classes/database.py` creates `sqlite:///library.db`. `controller/connection.py` and `controller/auth.py` provide low-level SQLAlchemy select/insert helpers.

Important: the visible UI currently uses `view.data.Store` and is not wired to the SQLAlchemy models/database. Preserve this boundary unless the task explicitly changes the persistence architecture. Do not treat `library.db` as the source of truth for the current UI.

## Data and persistence conventions

- `TODAY` in `view/data.py` is captured once when the module loads. Relative sample dates are built with `d(offset)`.
- `OUT_OF_SERVICE_MAX = 3`; condition values in the UI are on a 1-10 scale. `condition_info()` maps 10 to neuf, 8-9 to bon état, 6-7 to usé, 4-5 to abîmé, and 1-3 to hors d’usage.
- Store entities use dataclasses and integer IDs. Lookup and mutation behavior belongs on `Store` methods rather than being embedded in page classes.
- After mutating a Store collection, call `app.refresh()` in the dialog/page callback when the current screen must be rebuilt. Use `app.toast(...)` for transient success feedback.
- The SQLAlchemy base is `classes.base.Base`; ORM tables live under `classes/books/`, `classes/borrowings.py`, `classes/clients.py`, and `classes/librarians.py`. Association tables are declared alongside their models.
- Database files match `*.db` and are ignored by Git.

## UI conventions

- New screens should subclass `Page` in `view/pages.py` and implement `build()`. `Page` already provides `self.app`, `self.store`, and `self.body`.
- Navigation is centralized: add page mappings in `App.PAGES` and, for top-bar screens, add the appropriate entry to `NAV_OF` and `NAV_ITEMS`.
- Reuse helpers from `view/ui.py` and design tokens from `view/theme.py`; do not introduce one-off colors or typography in page code.
- French is the user-facing language. Keep labels, placeholders, notifications, comments where relevant, and tag text consistent in French.
- Displayed dates use `fmt()` and French long dates use `fr_long()`. Accept date input with `parse_date()`.
- Modal workflows subclass `Modal` or use `FormDialog`; modal callbacks should mutate through `app.store` and close through `Modal.close()`.
