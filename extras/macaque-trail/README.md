# Macaque Trail

An original single-player frontier survival game made for Macaque Classic. All locations, artwork, writing, game logic and encounters are original. The game runs offline in its own Qt WebEngine window.

## Play

Download the separate Debian package, install it, then launch **Macaque Trail** under Games / Applications. On an existing Macaque Classic installation the required Python/PySide6 packages should already be installed.

```sh
sudo apt install ./macaque-trail_1.0.0_all.deb
macaque-trail
```

F11 toggles native fullscreen. Three fictional routes, four expedition roles, selectable difficulties, party size, departure month, pace, rations, market trading, repairs, medical care, weather and branching encounters are available. Use Save & Load to create three separate manual saves. Autosave is written after each action. Cheats include invincibility, unlimited provisions, indestructible wagon, no hazards, double travel distance, extra supplies and money, and jumping to the next settlement. Starting a new sandbox expedition enables several cheats automatically. Two bonus horror routes are hidden by default: salvage gear to uncover route maps, or select Reveal secret expeditions in the Cheats menu. They feature fictional undead and werewolf encounters and original moonlit artwork.

Game data stays in the local WebEngine storage under `~/.local/share/MacaqueOS/MacaqueTrail` (or the equivalent XDG data directory). Uninstalling the package does not delete saved games. No remote content or external network connections are needed.

## Develop

Open `game/index.html` in a modern browser to preview the offline game. Use `node tests/test-engine.cjs` to run the simulation tests and `python3 tests/browser-smoke.py` with Playwright and Chromium/Chrome for the UI test. Build the package using `python3 build-deb.py`. The installer does not modify Macaque system files.
