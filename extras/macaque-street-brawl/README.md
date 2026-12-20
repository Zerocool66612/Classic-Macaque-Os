# Macaque Street Brawl 0.10.0

Original retro comedy beat 'em up for Linux. Fight through six fictional districts (16 scrolling zones per district), with arcade combat, jump punches and kicks, environmental hazards, oversized street props and 39 sound/music assets. This is the user's saved Arcade Streets Edition Debian package, published unchanged.

## Install

Download the .deb and its SHA256 file from this release. In the download folder:

```sh
sha256sum -c macaque-street-brawl_0.10.0_all.deb.sha256
sudo apt install ./macaque-street-brawl_0.10.0_all.deb
```

Launch Macaque Street Brawl from Games, or run `/usr/games/macaque-street-brawl`. The package is architecture-independent and uses Python, Tk, Pillow and PulseAudio/ALSA audio playback. It is not included in the OS ISO.

Controls: Enter starts, C continues at the title, arrows/WASD move, Z punches, X kicks, V grabs, Space performs special attack, C jumps in-game, C+Z/X performs an aerial attack. Checkpoints are stored in the user's home directory.

The release workflow checks package identity and SHA256, validates Python syntax and all WAV data, and runs the real Tk game under an isolated virtual display. The smoke test mutes audio; physical audio and complete game playthroughs remain manual checks.
