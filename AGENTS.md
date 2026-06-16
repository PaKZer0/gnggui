# AGENTS.md

## Project

Goblins and Grutas (G&G) manager — a GTK+3 desktop app for managing a tabletop RPG. Spanish codebase.

## Architecture

```
gtkmain.py          ← real entry point (migrations then GUI)
main.py / gng.kv    ← abandoned Kivy stub, ignore
migrator.py          ← DB migrations (runs before GUI)
core/               ← backend
  models.py           Peewee ORM + SQLite (gng.db)
  core.py             Dice engine (d8 system)
  combat.py           Multi-combatant manager (new system)
  controller.py       Business logic (CRUD, rolls, old+new combat)
gui/                ← GTK+3 frontend
  abstractgui.py      Singleton base, generic combo/spinner loading
  gtkgui.py           GTK app (~2840 lines, Glade + programmatic UI)
  gngui.glade         Glade UI definition file
tests/              ← unittest suite (in-memory SQLite)
  combat.py           CombatManager unit tests (18 tests)
```

**Two entry points exist.** The real one is `gtkmain.py`. `main.py` is an abandoned Kivy experiment — do not use or modify it.

## Commands

```bash
# Run all tests (needs Xvfb on headless CI)
xvfb-run python3 -m unittest tests

# Run a single test module/class
python3 -m unittest tests.core
python3 -m unittest tests.controller
python3 -m unittest tests.gtkgui.partida
python3 -m unittest tests.gtkgui.equipo
python3 -m unittest tests.gtkgui.personaje

# Run the app
python3 gtkmain.py
```

There is no `requirements.txt`, no linter, and no typechecker configured.

## System dependencies

```
sudo apt install libgirepository1.0-dev python3-gi gobject-introspection gir1.2-gtk-3.0
pip install wheel peewee faker
```

**Use a virtualenv with `--system-site-packages`** so the system `gi` (GObject Introspection) is available:

```
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install wheel peewee faker
```

Do not try to `pip install pygobject` — it's provided by the `python3-gi` system package.

## Database quirks

- **Single SQLite file**: `gng.db` at the project root. The app opens/closes it; no connection pooling.
- **`init_db(test=False)` has a footgun**: It creates a **local** `db` variable, does `bind()` and `connect()` on it, but the module-level `db = SqliteDatabase('gng.db')` is never updated. The `get_db()` function returns the module-level `db` (which may not be connected or bound). Tests use `Controller(test=True)`, which passes `SqliteDatabase(':memory:')` via `init_db(test=True)`. Prefer `Controller(test=True)` for test databases rather than direct `init_db` calls.
- **Migrations (`migrator.py`) run before the GUI** in `gtkmain.py`. Migrations use raw `sqlite3` connections (not peewee) for pragma checks and DDL. They are idempotent — column-existence checks prevent re-application.
- **`playhouse.migrate`** (from peewee) is used for DDL migrations (add/drop columns).

## Combat system

- **Two combat systems coexist**: The old 1v1 system (`Controller.iniciativa()`, `Controller.combate()`) is still used by the Tiradas tab. The new multi-combatant system (`CombatManager` in `core/combat.py`) is used by the Combate tab.
- **`CombatManager`** is a pure-logic class (no DB access) that coordinates N combatants through initiative, turn order, attacks, and damage. The controller persists HP changes to the DB via `apply_combat_hp()`.
- **`Combatant`** wraps a player with combat state: initiative roll, HP, ballesta tracking (`ballesta_cargada`, `skip_next_turn`), team, weapons.
- **Three attack phases**: `WAITING` → `DECLARED` (GM selects target/weapon, shown to players) → `RESOLVED` (dice rolled, damage applied) → next turn.
- **Ballesta**: Fires every other turn. After firing, `ballesta_cargada=False` and `skip_next_turn=True`. Skipping a turn recharges the ballesta.
- **Distance attacks**: When `distance=True`, negative results cause no self-damage (arrow misses instead of backfiring).
- **Equipment fields**: `Equipo` has `es_arco` (ranged) and `es_ballesta` (crossbow, alternate turns) boolean fields, added via migration.
- The **Combate tab** is built programmatically (not in glade); its widgets are created in `build_combat_tab()` and managed through `refresh_combat_tab()`.
- The **combat_window** (player-facing) is also rebuilt programmatically in `build_combat_window()` and synced via `refresh_combat_window()`.

## Controller / testing

- `Controller(test=True)` initializes with `:memory:` SQLite. Pass `db_instance` to reuse a pre-populated database.
- Tests should call `controller.close_db()` and `controller.drop_db()` in `tearDown()`.
- GTK GUI tests require `refresh_gui()` (processes pending events + sleep) after every button click or setter call. Defined in `tests/gtkgui/__init__.py`.
- The `stats_window` has a `deleteme-row` placeholder label that is removed programmatically on first `onShowStats` — tests must account for this.
- `GnGGladeGui` is a singleton; `run_gui(test=True)` uses `get_instance()` which returns the same instance.

**Bug workflow**: When a GUI bug is reported, always create a test to reproduce it first, then fix. This ensures regression coverage.

## Combat system

- **Two combat systems coexist**: The old 1v1 system (`Controller.iniciativa()`, `Controller.combate()`) is still used by the Tiradas tab. The new multi-combatant system (`CombatManager` in `core/combat.py`) is used by the Combate tab.
- **`CombatManager`** is a pure-logic class (no DB access) that coordinates N combatants through initiative, turn order, attacks, and damage. The controller persists HP changes to the DB via `apply_combat_hp()`.
- **`Combatant`** wraps a player with combat state: initiative roll, HP, ballesta tracking (`ballesta_cargada`, `skip_next_turn`), team, weapons.
- **Three attack phases**: `WAITING` → `DECLARED` (GM selects target/weapon, shown to players) → `RESOLVED` (dice rolled, damage applied) → next turn.
- **Ballesta**: Fires every other turn. After firing, `ballesta_cargada=False` and `skip_next_turn=True`. Skipping a turn recharges the ballesta.
- **Distance attacks**: When `distance=True`, negative results cause no self-damage (arrow misses instead of backfiring).
- **Equipment fields**: `Equipo` has `es_arco` (ranged) and `es_ballesta` (crossbow, alternate turns) boolean fields, added via migration.
- The **Combate tab** is built programmatically (not in glade); its widgets are created in `build_combat_tab()` and managed through `refresh_combat_tab()`.
- The **combat_window** (player-facing) is also rebuilt programmatically in `build_combat_window()` and synced via `refresh_combat_window()`.

## Packaging

- `setup.py` uses `cx_Freeze` to build a Windows executable. Entry point is `gtkmain.py` (not `main.py`). Packages `gi`, excludes `tkinter`.
- `setup_win.py` is an alternative cx_Freeze script for **MSYS2/MinGW** environments. It bundles all required GTK+3 DLLs and GI typelib files for standalone distribution on Windows.
