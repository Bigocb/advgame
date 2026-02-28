# Minimal Note App — Tech Stack Options

> Design ethos: minimal, fast, keyboard-first, cross-platform (macOS / Windows / Linux).
> Inspired by: Sublime Text (speed, commands), Notion (structured content), Obsidian (local-first, linking).

---

## Cross-Platform Strategy

Three viable approaches, in order of modern preference:

---

### Option A — Tauri + React/TypeScript (Recommended)

| Layer | Choice |
|---|---|
| Shell | [Tauri](https://tauri.app) (Rust backend, system WebView) |
| UI | React + TypeScript |
| Editor | CodeMirror 6 |
| Storage | SQLite via `tauri-plugin-sql` |
| Styling | CSS Modules or vanilla-extract |

**What you get from the inspiration apps:**
- Sublime: Command palette, multi-cursor, syntax themes via CodeMirror
- Obsidian: Local file storage, wikilink graph, markdown-first
- Notion: Block-style editing via ProseMirror schema layers

**Pros:**
- Binary size ~10–15 MB (vs Electron's ~200 MB)
- Uses the OS's own WebView — no bundled Chromium
- Strong security model (Rust core, explicit capability allowlist)
- Web tech UI = fast iteration, familiar tooling

**Cons:**
- WebView inconsistencies across OS (mitigated by sticking to modern CSS)
- Rust required if you extend the backend
- Smaller plugin ecosystem than Electron

---

### Option B — Electron + React/TypeScript

| Layer | Choice |
|---|---|
| Shell | [Electron](https://electronjs.org) |
| UI | React + TypeScript |
| Editor | CodeMirror 6 or ProseMirror |
| Storage | SQLite (better-sqlite3) or local markdown files |
| Styling | CSS Modules |

**Proven track record:** VSCode, Obsidian, Slack, Figma (desktop) all use Electron.

**Pros:**
- Consistent rendering — ships Chromium, so identical across OS
- Largest ecosystem of existing Electron tooling
- Node.js APIs available directly — no Rust needed
- Battle-tested for text editors specifically

**Cons:**
- Heavy: ~200 MB bundle, ~150–300 MB RAM baseline
- Slow cold start vs native
- Overkill for a minimal app philosophically

---

### Option C — Flutter (Desktop)

| Layer | Choice |
|---|---|
| Framework | [Flutter](https://flutter.dev) + Dart |
| Editor | Custom widget or `flutter_quill` |
| Storage | SQLite via `sqflite` |
| Styling | Flutter's own design system |

**Pros:**
- Single codebase for desktop + mobile (iOS/Android) if you ever want it
- Native rendering (Skia/Impeller) — no WebView at all
- Very fast UI performance

**Cons:**
- Dart is a niche language
- Rich text editing in Flutter is still rough (flutter_quill lags behind CodeMirror)
- Minimal design tooling is less mature than web CSS
- Smaller community for desktop-specific use cases

---

## Recommendation

**Start with Tauri + React + CodeMirror 6.**

It aligns with the minimal ethos (small binary, no bundled browser), uses web tech you likely know, and CodeMirror 6 is the best open-source editor engine available — it powers GitHub's editor, Replit, and many others. Obsidian's own plugin community has shown what's possible on top of it.

If you later want the absolute maximum ecosystem compatibility, migrate to Electron — the React + CodeMirror layer stays identical.

---

## Core Feature Mapping

| Feature | Inspired by | Implementation |
|---|---|---|
| Command palette | Sublime | `cmdk` (React) |
| Markdown editing | Obsidian | CodeMirror 6 + markdown extension |
| Block editor | Notion | ProseMirror schema (optional later) |
| Backlinks / graph | Obsidian | SQLite index of `[[wikilinks]]` |
| Syntax highlighting | Sublime | CodeMirror 6 language packs |
| Local-first storage | Obsidian | Tauri FS API → flat markdown files |
| Minimal chrome | All three | Single-window, no toolbar, sidebar toggle |

---

## Next Decision Points

Once you pick a stack, the next choices are:

1. **Storage format**: Plain `.md` files (Obsidian-compatible) vs SQLite vs both
2. **Editor model**: Markdown-source with preview vs WYSIWYG block editor
3. **Sync strategy**: Local-only first, then optional (iCloud/S3/self-hosted)
4. **Mobile**: Flutter opens this door cheaply; Tauri/Electron would need a separate mobile app
