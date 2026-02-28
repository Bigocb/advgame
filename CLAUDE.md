# CLAUDE.md — AI Assistant Guide for advgame

This file provides context for AI assistants (Claude Code and others) working in this repository.

---

## Project Overview

**advgame** is a text adventure game system with two major components:

1. **Game Engine** (Python, root level) — procedurally generates maps, rooms, exits, items, and narrative text for a roguelike-style text adventure game.
2. **NLP/ML Data Pipeline** (`data/`) — generates, tags, curates, and stores AI-written flavour text (room descriptions, narrative fragments) using Hugging Face transformer models and a Flask REST API, backed by a MySQL database.
3. **Frontend** (`views/`) — Vue 3 + Vite SPA for managing and curating generated text entries.

The long-term vision (from `notes.md`) is a browser-based game where each player's world is persisted server-side, rooms are generated on demand as the player explores, and room descriptions are sourced from the curated NLP dataset.

---

## Repository Structure

```
advgame/
├── main.py              # Game engine entry point
├── models.py            # Data-model factory functions
├── scene.py             # Room/scene assembly logic
├── story.py             # Narrative / description generator
├── objects.py           # Area class with procedural generation
├── maps.py              # Predefined map templates (2–4 room layouts)
├── run.sh               # Startup script for backend services
├── notes.md             # Raw design notes
├── data.db              # SQLite placeholder (unused; MySQL is primary)
├── data/
│   ├── data.db          # SQLite placeholder
│   ├── wonderland.txt   # Sample seed text (Alice in Wonderland)
│   ├── remove.json      # Config for text filtering
│   └── src/
│       ├── controller/  # Flask REST API (app.py)
│       ├── generator/   # Text generation daemon (generate.py)
│       ├── tagging/     # Zero-shot classification daemon (tagging.py)
│       ├── process/     # CLI data curation tool (process.py)
│       ├── metrics/     # DB metrics reporter (db.py)
│       └── main.py      # Pipeline entry point
└── views/
    ├── advgame-nlp/     # Vue 3 + Vite management SPA
    └── vue-argon-dashboard/  # Creative Tim dashboard template
```

---

## Game Engine (Root Level)

### Entry Point — `main.py`
- Creates a new player via `models.create_player()`
- Picks a random map template from `maps.get_map()`
- Calls `Scene.build_scene(user_map)` if no existing user data
- Runs `Story.main_story_thread(area, player)` to generate narrative output

### Data Models — `models.py`
All game objects are plain Python dicts returned by factory functions:

| Function | Returns |
|---|---|
| `create_player()` | `{level, inventory, strength, speed, views, facing}` |
| `create_area()` | `{id, shape, exits, items, others, monsters, magic, start}` |
| `create_exit()` | `{id, type, open, openable, leadsTo}` |
| `create_item()` | `{type, color, material}` |
| `create_monster()` | `{type, health, power}` |
| `create_magic()` | `{type, power}` |
| `create_view()` | `{id, desc}` |
| `get_room_shapes()` | list of `(shape_name, exit_count)` tuples |

Currently only `("square", 4)` is a supported shape.

### Scene Assembly — `scene.py`
- `Scene.build_scene(map_template)` — iterates the map template, builds each area, wires up exits between rooms
- Exits are either **doors** (lead to another room) or **windows** (dead ends leading "Outside")
- Uses `Area.build_area()` from `objects.py`

### Narrative — `story.py`
- `Story.main_story_thread(area, player)` — walks through areas, generates descriptions
- Descriptions vary by room shape and number/type of exits
- Player "facing" direction (`player["facing"]`) determines which wall description is shown

### Procedural Generation — `objects.py`
- `Area.build_area(shape, num_exits)` — randomly populates items, monsters, magic, exits
- `Area.get_exits(num_exits)` — creates exit objects; first exit is a door to another room, rest are windows
- `Area.check_user_data()` — placeholder always returns `False` (persistence not yet implemented)

### Map Templates — `maps.py`
- `maps.get_map()` returns a list of 3 templates
- Templates are lists of room-name strings: e.g., `["start", "hall_1", "hall_2", "hall_3"]`

---

## Data Pipeline (`data/src/`)

### Controller — `data/src/controller/app.py`
Flask REST API running on port 5000 (overridable via `PORT` env var). CORS is fully open.

| Endpoint | Method | Purpose |
|---|---|---|
| `/generate` | POST | Queue a text-generation task |
| `/tag` | POST | Queue a tagging task |
| `/metrics` | GET | Return DB statistics |
| `/process` | GET | Fetch one unprocessed raw_data entry |
| `/entries` | GET | Fetch all kept+removed entries |
| `/delete` | POST | Delete a raw_data entry by id |
| `/keep` | POST | Mark entry as kept or discarded |
| `/edit` | POST | Update entry text and mark as edited |

### Generator Daemon — `data/src/generator/generate.py`
- Polls the MySQL `tasks` table for type-1 tasks
- Runs Hugging Face text generation (`huggingtweets/alice_lbl-lotrbookquotes-theprincess_lbl` and related models)
- Inserts results into `raw_data` table

### Tagging Daemon — `data/src/tagging/tagging.py`
- Polls MySQL for type-2 tasks
- Runs zero-shot classification via `roberta-large-mnli`
- Classifies text against candidate labels; stores tags in DB

### CLI Curation — `data/src/process/process.py`
Interactive CLI for manually reviewing, keeping, or discarding generated text entries.

### Metrics — `data/src/metrics/db.py`
Queries MySQL and returns statistics: counts of kept/removed entries grouped by model and sample.

---

## Frontend (`views/advgame-nlp/`)

Vue 3 + Vite single-page application for managing the NLP pipeline data.

**Key views:**
- `Home` — overview / dashboard
- `Posts` — submit generation requests, view generated text
- `Tagging` — trigger and review text tagging
- `About` — project info

**Communication:** All API calls go through the Flask controller via `axios`.

---

## Development Workflows

### Running the Full Backend Stack

```bash
source env/bin/activate
python3 data/src/controller/app.py &       # Flask API on :5000
python3 data/src/generator/generate.py &   # Text generation daemon
python3 data/src/tagging/tagging.py        # Tagging daemon (foreground)
```

Or use the provided script:
```bash
bash run.sh
```

### Running the Game Engine Only

```bash
python3 main.py
```

### Frontend Development

```bash
cd views/advgame-nlp
npm install
npm run dev        # Dev server with hot reload
npm run build      # Production build
npm run lint       # ESLint + Prettier
npm run test:unit  # Vitest unit tests
```

### Python Dependencies

Each microservice has its own `requirements.txt`:

```bash
pip install -r data/src/controller/requirements.txt
pip install -r data/src/generator/requirements.txt
```

---

## Conventions

### Python
- **Factory pattern** for all game data: use `models.create_*()` functions, never construct dicts manually
- **Static methods** throughout `Scene`, `Story`, `Area` — these classes have no instance state
- **Snake_case** for file names, function names, and variable names
- **camelCase** for JSON/dict keys (matching the frontend expectation)
- No type annotations currently — maintain consistency when editing

### JavaScript / Vue
- Vue 3 Composition API style
- Single-file components (`.vue`)
- Vue Router for client-side navigation
- Axios for all HTTP requests to the Flask API

### Git Branches
- `master` — stable/main branch
- `dev` — active development branch
- `claude/*` — AI-assistant feature branches

---

## Known Issues & Technical Debt

### Security Concerns (Do Not Ignore)
- **Hardcoded MySQL credentials** in `controller/app.py`, `generator/generate.py`, `tagging/tagging.py`, and `process/process.py`. These should be moved to environment variables before any production deployment.
- **SQL injection vulnerabilities** — all SQL queries use f-string interpolation instead of parameterized queries. Every `cursor.execute(f"... {variable} ...")` call must be converted to use `%s` placeholders.

### Incomplete Features
- `Area.check_user_data()` always returns `False` — user persistence is not yet implemented
- `player["strength"]` and `player["speed"]` are set to empty strings in `create_player()` — not yet used
- `create_other()` returns an empty dict — not yet defined
- `main.py` has a hardcoded `name = "Joe"` placeholder

### Architecture Notes
- The SQLite `data.db` files at root and `data/` appear unused; the live system connects to MySQL at `mysql.cldevlab.shop`
- The `vue-argon-dashboard/` directory is a third-party template included for reference; `advgame-nlp/` is the active frontend

---

## Database Schema (MySQL — `advgame_01`)

Based on query patterns in the source code:

**`tasks`** — job queue for generator and tagging daemons
- `id` (auto-increment)
- `type` (1 = generate, 2 = tag)
- `sample` (text sample/prompt)
- `seedCount` (number of outputs to generate)

**`raw_data`** — generated text entries
- `id`
- `seed` — seed text used
- `sample` — sample name/category
- `text` — generated text
- `summary` — optional summary
- `keep` — curation flag (0 = not kept, 1 = keep)
- `remove` — curation flag (0 = keep in queue, 1 = processed)
- `edited` — whether the entry was manually edited (0/1)

---

## Docker

Each backend service has a `Dockerfile`:
- `data/src/controller/Dockerfile` — Python 3.8 Alpine, Flask controller
- `data/src/generator/Dockerfile` — Python 3.8 Slim, transformer generation
- `views/advgame-nlp/Dockerfile` — Node frontend
