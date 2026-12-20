# Macaque Speedway 0.2.0

Fast cars. Bad decisions. Questionable drivers.

An original native C++17/SDL2 pseudo-3D comedy arcade racer for Macaque Classic and compatible amd64 Debian-based Linux systems. No browser, account, internet connection, game ROM or existing commercial assets required.

## Install and play

Download the optional Debian installer, then run:

```sh
sudo apt install ./macaque-speedway_0.2.0_amd64.deb
macaque-speedway
```

The app also appears in Applications / Games. It starts fullscreen at a fixed 16:9 aspect ratio and scales to fit; F11 toggles windowed mode. Use `macaque-speedway --windowed` to start in a window.

| Control | Action |
| --- | --- |
| W / Up | Accelerate |
| S / Down | Brake |
| A D / Left Right | Steer |
| Space / Shift | Turbo |
| H | Ridiculous horn |
| Esc | Pause |
| F1 | Secret cheats |
| F11 / M | Fullscreen / mute |

## Race modes

Championship starts with Chicken County and the Rust Rocket or Granny Express. Finish among the top three to unlock the next circuit and additional vehicles. Select the garage to choose an unlocked car. The game automatically saves progress and personal race records after legitimate championship finishes. Quick Race allows practice on all six tracks, without changing championship records.

## New in 0.2.0: the Police & Spike Strips update

Cartoon patrols can now pursue the player on every circuit, with longer city and night pursuits and more spike deployments on Road Rage difficulty. Flashing police cars appear in a dedicated rear-view panel and near the dynamically deployed spike hazards. The warning HUD displays approaching strips. Hitting a strip punctures a tire, reduces top speed and handling, creates tire smoke, and plays an original tire-pop effect. The tire temporarily recovers after eight seconds or can be repaired with the green trackside repair pickups. The finish screen counts police escapes, tickets and strip hits. Invincible bumper also protects the tires; the existing repair cheat now fixes them. Progress from 0.1.0 carries forward automatically.

Six circuits:
- Chicken County (3 laps): chickens and hay bales, plus angry roadside farmers.
- Cone Zone (3 laps): city traffic and cartoon police chases.
- Snow Joke Pass (3 laps): slippery handling, snow and cows.
- Dusty Disaster (3 laps): desert, hay, cactus and cones.
- Moon Mootorway (3 laps): low gravity bounce and space cows.
- Banana Boulevard (4 laps): a rainy night finale, banana peels and police.

Six rides: Rust Rocket, Granny Express, Lawn Enforcement, Turbo Trolley, Porcelain GT and Banana Bullet. Each has unique top speed, acceleration and handling. Turbo crates and boost pickups refill the energy meter. Go off-road or collide and the damaged car loses top speed. Five AI opponents compete across three difficulties.

The trackside announcer is text-based, with original synthesized engine, horn, impact, cluck-like, skid, turbo, siren and victory effects. Comedy events are deliberately exaggerated. F1 toggles unlimited turbo, moon gravity, giant wheels, invincible bumper and reversed circuits; repair/refill is also available. Cheat and practice runs never update records or unlocks. Saves live in `$XDG_DATA_HOME/macaque-speedway/progress` (normally `~/.local/share/macaque-speedway/progress`).

## Optional Extras shelf registration

Install the separate package, then optionally add it to the compatible Macaque Classic game shelf:

```sh
sudo python3 /usr/share/doc/macaque-speedway/install_extras_catalog.py --check
sudo python3 /usr/share/doc/macaque-speedway/install_extras_catalog.py
```

This script is opt-in and keeps a backup. Unknown catalog layouts are left unchanged. The normal application launcher works independently of the shelf. Log out and back in after a successful registration.

## Build and test

Requires GNU make, C++17 and SDL2 development headers. A minimal runtime-only fallback is included for the local test environment.

```sh
make
make test
python3 build-deb.py
```

The simulation test exercises all six full races, hazards, unlocks, cheats and persistence, plus police deployment on all circuits, swept spike hit/miss, tire repair, ticket and escape behavior. The SDL dummy-driver smoke test renders all six circuits and the garage/title, and exercises the sound queue. Interactive display, sound hardware and controller support have not been verified; keyboard is the supported control method.

All game visuals, maps, game logic and synthesized audio are original project assets. MIT licensed.
