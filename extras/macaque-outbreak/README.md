# Macaque Outbreak 0.3.1

An original standalone retro first-person horror shooter for Macaque Classic and other Debian-based Linux systems. Escape the isolated Blackridge Research Complex after a containment failure. This is a native C++17/SDL2 raycasting game, not a browser app or a Marathon recreation. The original three maps return, joined by 17 new campaign sectors and two optional hidden bonus levels. All maps, creatures, sprites, textures, synthesized effects and rendering code are included in this repository.

## Play

Install the optional amd64 Debian package, then launch **Macaque Outbreak** from Applications / Games, or use:

```sh
sudo apt install ./macaque-outbreak_0.3.1_amd64.deb
macaque-outbreak
```

The game starts fullscreen, with a fixed 16:9 low-resolution display scaled to fit. F11 switches to windowed mode; use `macaque-outbreak --windowed` if preferred.

| Control | Action |
| --- | --- |
| WASD / arrow keys | Walk, strafe, turn |
| Mouse | Look left/right |
| Left click / Space | Shoot |
| E | Open bulkhead, interact with the lift |
| R | Reload current weapon |
| 1–8 | Select weapon slot |
| F / Tab | Flashlight / facility map |
| Shift | Sprint |
| Esc | Pause |
| F1 | Single-player cheats |
| F11 / M | Toggle fullscreen / sound |

Locate the access card in each sector and use its exit lift. Some lifts require one or two power fuses, and guardian encounters must be cleared. Explore unusual wall panels for optional supply caches and hidden bonus routes; the map conceals unopened secret rooms.

The 20-sector campaign visits the morgue, maintenance tunnels, lost archive, hydroponics, quarantine, reactor, freight depot, cold storage, pump works, security block, observatory, spore gardens, command center, armory, evacuation rail and final defense. Seven enemy types include walkers, runners, crawlers, ranged spitters, Wardens, Brutes and Overseers. Eight weapons are available, with unique ammo, firing effects and role:

| Key | Weapon | Role |
| --- | --- | --- |
| 1 | Pistol | Reliable starter |
| 2 | Scattergun | Close-range burst |
| 3 | SMG | Rapid fire |
| 4 | Plasma rifle | Heavy energy damage |
| 5 | Magnum | Heavy six-shot sidearm |
| 6 | Carbine | Sustained precision fire |
| 7 | Arc gun | Electrical chain damage across nearby enemies |
| 8 | Rocket launcher | Explosive splash damage, including self-damage at close range |

Version 0.3.0 includes 39 original synthesized sound cues, a stereo mixer with distance attenuation and directional creature sounds, environmental ambience, surface-dependent footsteps, weapon-specific firing, reload, impacts, creature growls, boss roars, pickup and door effects, secret and lift sounds, and a low-health heartbeat. M toggles sound immediately. The sound engine remains fully offline and requires no additional media files.

Version 0.3.1 adds 12 original zombie-focused cues (51 total): low and ragged idle groans, an alert growl, attack snarl, pain vocal, death rattle, shuffling steps, separate runner breath/attack/pain/death voices and a body impact. Individual vocal timers and subtle pitch variation keep crowds from sounding synchronized. Obstructed and distant zombies are quieter and muffled, so they can be heard behind closed doors before they are visible. The engine uses breath-driven moving-resonance synthesis for these voices, not recorded actors. Existing saves, weapons and levels are unchanged.

Choose Story, Standard or Hardcore difficulty. Highlight Practice / Sector on the title screen and press Left or Right to select any of the 20 main levels, then Enter to play with all weapons, invincibility and unlimited ammo. F1 opens the single-player cheat menu in a campaign. Existing 0.1.0 and 0.2.0 checkpoints are accepted; the new arsenal unlocks progressively in existing maps. The automatic checkpoint is saved at the start of each sector, not after each action. Cheated and practice runs do not overwrite campaign checkpoints. Use New Campaign to start over, or Continue Checkpoint to resume. Saved games are stored under your XDG data directory (normally ~/.local/share/MacaqueOS/MacaqueOutbreak).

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

The self-test checks all 22 maps' reachability, required objectives without secrets, doors, firing, ammo, reload, all 20 progression transitions, hidden level entry/return, fuse and boss gates, health, cheats and all three checkpoint formats, eight weapons, area and chain damage, every sound cue and stereo mixing. The SDL smoke test renders the main menu, native game frames and every sector with the SDL dummy driver, checks audio queue and mute behavior, and renders all eight weapons. It is not a substitute for playing on a real display.

All original project code and procedural assets are released under the MIT license. SDL2 is a separate dependency.
