# Team contributions (from git history)

Source: `git log --all` on the project repository, 20 Oct 2026 - 28 Nov 2026 (31 active days).

**Identity mapping** (git shows several names per person):

| Person | Git author names | Role in the project |
|---|---|---|
| vsudak | `vsudak`, `Valentyn Sudak`, `SegaVintovar` (GitHub web merges, same e-mail) | Maze rendering, game flow, UI, config, scoring |
| brogaar | `Bastiaan Rogaar`, `Bastiaaan` | Pacman movement, ghosts, A* behaviour, sprites |

## 1. Summary

| | vsudak | brogaar |
|---|---|---|
| Authored commits (excl. merges and automatic checkpoints) | 88 | 28 |
| Main areas | `game.py`, `app.py`, `menu.py`, `scoreboard.py`, `instructions.py`, `pause.py`, `win_loose.py`, `level.py`, `config.py`, `game_state.py`, `pathfinder.py` | `pacman.py`, `ghost.py`, `behaviour.py`, sprite bank, `creature.py` |

Not counted: 39 commits named `Agent host session ...` (automatic checkpoints made by a tool under the vsudak account) and merge commits.

## 2. Who did what, and when

| Period | vsudak | brogaar |
|---|---|---|
| 20-24 Oct | Repository start, `work.txt` plan. Maze visible in pygame. Cells drawn with `Rect` walls. Map built from `Rect`s. | Created own branch `bastiaan`. Pacman sprite appears and rotates with WASD. Prepared `Rect` integration. |
| 26-31 Oct | Header and footer. Creature spawning logic. `constants.py`. `App` class switching Menu/Game. Main menu (Vice City style), logo, selected-button frame. Timer pauses when going to the menu. | Pacman moves inside the maze, changes direction. Coordinates and spawn work. |
| 2-6 Nov | Scoreboard page. Instructions page. `Module`, `Level`, `GameState`. Removed circular dependency. Map fed with gums. "Step 1": App orchestrates module dispatch via `GameState`. | Pacman movement squared to the grid. `SPEED` constant. Gums are consumed. Cell upgrade. First ghost (5 Nov), ghost movement (6 Nov). |
| 7-13 Nov | Level update, pause module, `WinLoose` screen, saving scores, timer fix. Ghosts moving (11 Nov). Palm background. Scoreboard finished. **Config validation and run via `pac-man.py`** (13 Nov). | Ghost random directions, then A* for chasing (Blinky). |
| 16-20 Nov | flake8 pass. Gum removal bug fix. Config validation finished, paths fixed for the built package (18 Nov). Own `Pathfinder` (18-19 Nov). Wasted screen, pacman and ghost respawn, pacman death (19 Nov). Frightened ghosts run away (20 Nov). | A* and frightened ghosts (16 Nov). **SpriteBank** (16-19 Nov). A* work, next-cell calculation for smoother controls (19-20 Nov). |
| 22-28 Nov | Chase/flee behaviour merged. Polishing. Bug fixes: ghosts in walls while invincible, `WinLoose` key error, pacman spawn in the middle. flake8 again. **Fullscreen** and **Busted / Wasted / Mission Passed banners** (28 Nov). | Frightened ghosts flee to their corners (22 Nov). Custom speed per ghost (24 Nov). try/except in the Makefile run, lint fixes (25 Nov). try/except around sprite loading (26 Nov). |

## 3. Merges and collaboration

| Date | Event | By |
|---|---|---|
| 21 Oct | First merge of both branches | brogaar / vsudak |
| 26 Oct, 28 Oct, 30 Oct | Merges 2-4 (two versions of `main` kept at first) | vsudak |
| 3 Nov | Merge of bastiaan work into valentyn branch | vsudak / brogaar |
| 13 Nov | Conflict resolved | vsudak |
| 16 Nov | GitHub pull requests #3 (valentyn) and #4 (bastiaan) | SegaVintovar (vsudak) |
| 19 Nov | Pull request #5 (bastiaan), then merge with Bastiaan | SegaVintovar / vsudak |
| 22 Nov | Large merge of ghost behaviour ("it works") | vsudak |
| 24 Nov | `valentyn` merged into `bastiaan` | brogaar |
| 27 Nov | Merge with latest `bastiaan` | vsudak |

## 4. Notes

- The history shows who committed, not who sat at the keyboard. Pair work and merges can hide some shared effort.
- Many vsudak commits named `laptop -> codam transfer` are only moves of work between a laptop and the school machine.
- The git history contains no project-management documents of its own beyond `docs/CHECKLIST.md` and `work.txt`, so this table can serve as the "who did what" evidence for the project-management folder.
