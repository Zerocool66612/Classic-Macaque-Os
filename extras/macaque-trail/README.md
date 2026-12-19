# Macaque Trail

An original single-player frontier survival game made for Macaque Classic. All locations, artwork, writing, game logic and encounters are original. The game runs offline in its own Qt WebEngine window.

## Play

Download the separate Debian package, install it, then launch **Macaque Trail** under Games / Applications. On an existing Macaque Classic installation the required Python/PySide6 packages should already be installed.

```sh
sudo apt install ./macaque-trail_1.1.1_all.deb
macaque-trail
```

F11 toggles native fullscreen. Three fictional routes, four expedition roles, selectable difficulties, party size, departure month, pace, rations, market trading, repairs, medical care, weather and branching encounters are available. Use Save & Load to create three separate manual saves. Autosave is written after each action. Cheats include invincibility, unlimited provisions, indestructible wagon, no hazards, double travel distance, extra supplies and money, and jumping to the next settlement. Starting a new sandbox expedition enables several cheats automatically. Three bonus horror routes are hidden by default: salvage gear to uncover route maps, or select Reveal secret expeditions in the Cheats menu. They feature fictional undead, werewolves and Sandmaws (giant original armored desert burrowers).

## New in 1.1.1

- Maximized desktop launch, compact fit-to-window game layout and paginated journal and guide. Main expedition controls and shooting rounds fit on a single screen, including 1280×720 windows. Smaller desktop windows scale to fit rather than clipping controls.
- Only the three standard routes appear on the regular setup screen. Recovered maps are kept in a separate menu without creature spoilers. Hunts and arcade practice only appear after encountering the relevant creature.
- Existing saved expeditions and previously recovered maps are preserved. An already-running legacy secret expedition remains unlocked.
- The game remains a standalone, offline Qt WebEngine desktop app, with no internet access or browser required.

## New in 1.1.0

- Default retro pixel-art expedition scenery and interface, with an optional modern presentation (Retro button) and light/dark modes.
- Playable wildlife hunting for food, limited ammunition and moving targets. Click or aim with arrows/WASD and press Space. Buy more rounds at a trading post.
- Secret bounty hunts and wagon-defense encounters on Hollow Lantern Run (undead), Moonfang Pass (werewolves), and Whispering Sand Basin (Sandmaws). Werewolves and Sandmaws require two hits; Sandmaws can only be hit while above ground.
- An Arcade menu provides consequence-free practice. Unlock hidden route maps by salvaging gear or use Cheats > Reveal secret expeditions to reveal all three maps. The creatures stay undisclosed until encountered.
- Unlimited ammunition and add 120 rounds cheats. Creature encounters can damage the crew and wagon; hunting takes a day and uses supplies.
- Existing 1.0.0 saves migrate automatically. The game is a separate optional update, not a new OS ISO.

Game data stays in the local WebEngine storage under `~/.local/share/MacaqueOS/MacaqueTrail` (or the equivalent XDG data directory). Uninstalling the package does not delete saved games. No remote content or external network connections are needed.

## Develop

Open `game/index.html` in a modern browser to preview the offline game. Use `node tests/test-engine.cjs && node tests/test-range.cjs` to run the simulation tests and `python3 tests/browser-smoke.py` with Playwright and Chromium/Chrome for the UI test. Build the package using `python3 build-deb.py`. The installer does not modify Macaque system files.
