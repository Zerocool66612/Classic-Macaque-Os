# Macaque Outbreak 0.1.0

An original standalone retro first-person horror shooter for Macaque Classic and other Debian-based Linux systems. Escape the isolated Blackridge Research Complex after a containment failure. This is a native C++17/SDL2 raycasting game, not a browser app or a Marathon recreation. All three original maps, creatures, sprites, textures, synthesized effects and rendering code are included in this repository.

## Play

Install the optional amd64 Debian package, then launch **Macaque Outbreak** from Applications / Games, or use:

```sh
sudo apt install ./macaque-outbreak_0.1.0_amd64.deb
macaque-outbreak
```

The game starts fullscreen, with a fixed 16:9 low-resolution display scaled to fit. F11 switches to windowed mode; use `macaque-outbreak --windowed` if preferred.

| Control | Action |
| --- | --- |
| WASD / arrow keys | Walk, strafe, turn |
| Mouse | Look left/right |
| Left click / Space | Shoot |
| E | Open bulkhead, interact with the lift |
| R / 1 / 2 | Reload / select pistol / select scattergun |
| F / Tab | Flashlight / facility map |
| Shift | Sprint |
| Esc | Pause |
| F1 | Single-player cheats |
| F11 / M | Toggle fullscreen / sound |

Locate the access card in each sector and use its exit lift. Explore unusual wall panels for optional supply caches. Three difficulty settings, practice mode, ammo and health pickups, a final Warden encounter and an optional cheat menu are included. The automatic checkpoint is saved at the start of each sector, not after each action. Cheated and practice runs do not overwrite campaign checkpoints. Use New Campaign to start over, or Continue Checkpoint to resume. Saved games are stored under your XDG data directory (normally ~/.local/share/MacaqueOS/MacaqueOutbreak).

## Optional Macaque Extras catalog

The .deb adds the game to Applications / Games without touching OS code. If Macaque Classic has the 0.55.27-era Trail Extras catalog, an opt-in script can add the Outbreak entry without rebuilding the ISO:

```sh
sudo python3 /usr/share/doc/macaque-outbreak/install_extras_catalog.py
```

The script validates the current catalog, keeps a backup, refuses unknown layouts, and changes no files unless all anchors match. Log out and back in for the shelf to refresh. Older or newer unsupported catalogs are left intact.

## Build and test

Requires a C++17 compiler, make, pkg-config, and libsdl2-dev. The provided runtime-only ABI fallback is used by the local test environment when SDL headers are missing. The release CI builds against official SDL2 development headers.

```sh
make
make test
python3 build-deb.py
```

The self-test checks every map's reachability, doors, firing, ammo, reload, sector progression, boss gate, health, cheats and checkpoint serialization. The SDL smoke test renders both the main menu and native game frames with the SDL dummy driver. It is not a substitute for playing on a real display.

All original project code and procedural assets are released under the MIT license. SDL2 is a separate dependency.
