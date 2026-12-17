# Macaque Classic

Macaque Classic is a Debian 13 Linux desktop inspired by Mac OS 9. It has its own desktop shell, file manager and Control Strip, built around a Wayland session with labwc.

## Download Macaque Classic 0.55.20

**[Download the installer ISO · 1.63 GiB · 64-bit PC (amd64)](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/download/v0.55.20-slim-build-111/macaque-classic-0.55.20-installer-20261217-232755.iso)**

[ISO checksum](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/download/v0.55.20-slim-build-111/macaque-classic-0.55.20-installer-20261217-232755.iso.sha256) · [Build 111 release notes and test results](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/v0.55.20-slim-build-111) · [All releases](https://github.com/Zerocool66612/Classic-Macaque-Os/releases)

This slim installer is an **experimental preview**. The automated BIOS boot check passed. Full Calamares installation, UEFI installation and physical laptop testing still require manual verification.

Already running Macaque Classic? Open **Software Update** to check for desktop updates. The [0.55.20 desktop package](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/download/v0.55.20-slim-build-111/macaque-classic_0.55.20_amd64.deb) and its [checksum](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/download/v0.55.20-slim-build-111/macaque-classic_0.55.20_amd64.deb.sha256) are also available separately.

## What’s new in the 0.55 series

- Smaller installer ISO and separate checksum-verified desktop update packages.
- Native Wayland refinements, the restored Applications icon grid and an **All Apps** shortcut for installed Linux applications.
- Classic-style scrollbars, including Macaque Web, and improved AppImage launch profiles.
- Better context-menu positioning, Alt+Tab window switching, Steam fullscreen handling, and menu bar / Control Strip recovery after lock or sleep.
- Improved file transfer and download handling, group drag payloads, LinuxHD discovery, and ZIP/7z archive extraction.
- Dedicated archive and update icons, improved dialog styling, and Classic, Light and Dark appearance settings for the desktop, boot artwork, login and lock screen.
- Account portraits on login and lock screens and expanded automated installer/updater regression checks.

### In development: 0.55.21

The [development branch](https://github.com/Zerocool66612/Classic-Macaque-Os/tree/fix/file-management-05505) adds a searchable **Add Favorite…** picker to the Control Strip App Launcher, a **Remove Favorite** submenu, persistent per-user favorites, and improved GTK authentication button contrast. The original system authentication agent and policies are retained.

These changes are being built and tested; the 0.55.20 preview above remains the latest published download until the new package and ISO pass CI.

## Explore the desktop

- Choose Classic, Light or Dark appearance and customize the window controls.
- Open folders in their own windows, use spring-loaded folders and keep frequently used items in the Control Strip.
- Try the classic scrollbars in Macaque Web and use Alt+Tab to switch windows.

## Try the live system

1. Download the ISO and its checksum to the same folder. From that folder on Linux, run the command below and check for `OK`.
2. Attach the ISO to a virtual machine or write it to a spare USB drive with an image writer. Writing the image erases the USB drive.
3. Boot the live desktop and check your graphics, network, sound and input devices. Back up your files before installing and double-check the target disk.

```sh
sha256sum -c macaque-classic-0.55.20-installer-20261217-232755.iso.sha256
```

## Feedback and testing

[Join the Linux Community discussion](https://linuxcommunity.io/t/introducing-macaque-classic-my-mac-os-9-inspired-linux-desktop/13464) or [report a GitHub issue](https://github.com/Zerocool66612/Classic-Macaque-Os/issues). Please include the build number, hardware or VM settings, whether you booted with BIOS or UEFI, and the steps to reproduce the problem.

## Project history

<details>
<summary>Earlier release notes, screenshots and historical build instructions (through 0.42.3)</summary>

## 0.42.3 — Full-screen Install entry screen

[Download the 0.42.3 installer ISO and checksums](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/v0.42.3-preview-build-16) · [Desktop update](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/v0.42.3-desktop-preview)

The actual Install-icon double-click passed on Wayland before assembly and again
against the finished ISO filesystem: preparation fills the screen, confirmation
dialogs stay normal-sized, Back/Escape work, and opening Terminal/Calamares hides
preparation. Inventory, disk and sudo operations are mocked in that UI test.
BIOS live startup, installed-disk boot, real package update and two-drive boot also
passed. Full Calamares disk installation and UEFI installation remain manual tests.

The **Install Macaque Classic** desktop icon now opens the first disk/swap
preparation screen full-screen. 0.42.1 only changed the later Calamares wizard;
it left that first screen at 760 × 530. Confirmation dialogs remain normal-sized.
**Back to Desktop** returns safely, and opening Terminal or continuing to Calamares
hides the preparation screen so it does not cover the next application.

## 0.42.1 — Choose window controls independently

[Desktop update](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/v0.42.1-desktop-preview) · [New installer ISO and checksums](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/v0.42.1-preview-build-14)

The new ISO passed BIOS live startup, Wayland installer startup/software slideshow,
fresh installed BIOS boot, desktop-package upgrade and subsequent two-drive boot.
Full Calamares disk installation and UEFI installation remain manual tests.

**Appearance** (also **Settings → Fonts**) now offers separate **Button style**
(Classic or Traffic lights) and **Button position** (Left or Right) settings.
They work independently of light/dark colors and Classic/Standard interface fonts.
The choices apply immediately and persist across login. Native apps using Macaque's
compositor decorations follow the same choices; apps drawing their own title bars
retain their own controls.

The installer wizard uses Calamares' frameless/full-screen branding option;
confirmation dialogs stay normal-sized. Existing applications stay windowed.

## 0.42 — GNU Chess and Classic window controls

The built-in Chess board can play against GNU Chess locally, with Quick, Normal
and Deep thinking times. Practice and two-player modes remain available.
GNU Chess is installed by the desktop update and included in future ISOs.

Classic interface fonts now select square Platinum window controls by default.
**Appearance → Window buttons** (also **Settings → Fonts**) lets you choose
Match theme, Classic or Traffic lights. Existing built-in windows update immediately.
Native Linux windows using compositor decorations get matching Platinum glyphs;
apps drawing their own title bars retain their own controls.

Desktop update: save work, install **0.42** from **Software Update**, then log out
and back in. The newest installer ISO remains the working **0.41.2** linked below.

## 0.41.2 — Wayland installer graphics and light blue selections

[Download the 0.41.2 ISO, desktop update and checksums](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/v0.41.2-preview-build-12).

Every live installer launch now uses the validated Wayland helper. Calamares uses
software Qt Quick rendering for its slideshow and records verbose diagnostics
and process exit signals. Desktop selections and accessibility highlights use
light blue. The 0.41.1 bootloader and dialog corrections remain included.

The published ISO passed native Wayland installer startup and branded slideshow
rendering in its extracted Debian filesystem, BIOS live-userspace startup, fresh
installed BIOS boot, a real desktop-package update and another boot with a second
drive attached. The public desktop update download passed checksum/metadata checks.
The full Calamares disk-installation wizard, UEFI installation and physical laptop
installation still require manual testing; startup checks do not establish that
the reported 1% crash is resolved on every machine.

## 0.41.1 — Installer boot and dialog corrections

The installer now refreshes the selected GRUB bootloader after its package jobs,
checks that a BIOS target is the whole disk containing the boot filesystem, and
remembers that target for Debian GRUB updates. Confirmation dialogs no longer
match the desktop's maximize rule.

The [0.41.1 installer ISO, desktop update and checksums](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/v0.41.1-preview-build-9) are uploaded.
The actual ISO passed its BIOS live-userspace boot check. Its extracted filesystem
also passed a fresh installed-disk BIOS boot, a real 0.41 → 0.41.1 desktop-package
upgrade, and another boot with a second virtual drive present.

These are disposable backend VM tests, not a full Calamares GUI, UEFI-install or
physical-laptop certification. The separate update verification also passed: feed parsing, public HTTPS package
download, SHA256 and package metadata. CI used authenticated API metadata to avoid
the shared runner's anonymous GitHub rate limit; the file download used the normal
updater path.

## 0.41 — Update Center and recovery

Open **Controls → Software Update** to check desktop releases, read release notes,
download a checksummed package and install it in the internal Terminal. Save work
before installation and log out/in afterwards. Administrator authentication and
APT confirmation remain required. Prototype and live sessions cannot install updates.

**Update History** lists saved desktop versions and past results. **Roll Back Saved
Desktop** explicitly installs a cached older desktop package. This is not a full
system snapshot: Debian packages, drivers and personal files are not rolled back.
The first upgrade may have no previous package cached; successful updates retain
their package for subsequent rollback. Refresh history after installation.

**Recovery & Diagnostics → Use recovery mode next login** schedules a single login
without startup apps, saved display restoration or window animations. Save work,
log out, and sign in. Preferences are retained and the following login is normal.
You can cancel the request before logging out. Local support reports include
update history, and are never automatically uploaded.

Desktop packages and checksums are published separately from installer ISOs.
The [0.41 installer ISO and checksum](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/v0.41-preview-build-6) are now available.
ISO assembly and included desktop checks passed. The automated BIOS boot check
did not confirm startup; validate this preview in a VM or live USB before installation.
Package/rollback checks use mocked APT; actual installation and recovery login remain manual tests.

## 0.40.1 — Macaque Web downloads

Click a website download link and choose where to save it. The browser's
Downloads button shows transfer progress, Cancel and Show in folder. Clicked
new-window links stay inside Macaque Web; automatic popups remain blocked.
Server filenames are retained and existing files get a unique default suggestion.
Closing active downloads requires confirmation. Files are never auto-installed.

A real local HTTP attachment was saved byte-for-byte with WebEngine sandboxing
enabled; external authenticated downloads still need manual testing.
This source update does not include a new ISO; the latest ISO is still 0.39.

## 0.40 — Optional-app efficiency and classic fonts

- Teapot Studio stops its repaint timer when paused, shaded, minimized or on
  another workspace. Workspace Overview stops refreshing while hidden.
- Clockwork has no repeating refresh while paused or hidden. Stopwatch elapsed
  time is calculated when needed, and a single deadline timer preserves hidden
  countdown alerts.
- Chess, Teapot Studio, Macaque Web and Backup & Recovery load their Python modules
  when those apps are requested. Wi-Fi, USB detection, lock and power behavior
  retain their existing service cadence.
- **Settings → Fonts** switches between Classic and Standard interface typography.
  Classic uses the bundled **Chicago Kare** font for top-bar menus, menu popups,
  window titles and desktop labels, with DejaVu Sans fallback. Document/editor
  and terminal fonts remain unchanged. A Font License button shows the notice.
- Chicago Kare is distributed unmodified under its publisher's **MIT license**,
  with copyright, license, pinned upstream source and attribution included.
  Both the installer staging and desktop package install it into the system
  font directory. No Apple-supplied font binaries are bundled.

![Actual 0.40 offscreen font/settings preview](docs/classic-font-preview.png)

This is a **source and desktop-package update**. The published 0.39 ISO does not
include these changes. No 0.40 ISO has been built or uploaded by this update.
Behavior tests verify stopped timers, preserved time/alarms, deferred imports,
font selection/fallback and packaged font/license staging. There are **no measured
CPU, RAM or battery savings**, and no GNOME/KDE performance comparison is claimed.

## 0.39 — Classic Finder desktop update

Spatial folders are enabled by default: opening a folder reuses its existing window,
and closing/reopening restores its position, size, icon/list view, sort order,
hidden-file setting and icon positions. Turn **View → Spatial Folders** off for
single-window navigation with Back/Forward history. Drag icons within a folder to
position them on a 25-pixel grid; **Clean Up Folder Icons** resets their arrangement.

Right-click a managed file to **Make Alias**, **Show Original**, or choose a **Label**.
Aliases have an arrow marker, follow renamed originals within the managed volume
(up to a bounded 10,000-entry scan), and offer to locate missing originals. They
are Macaque `.mcalias` data files, not native Linux or original Mac aliases.

**Get Info** opens separate panels with dates, size, location, permissions, labels,
custom icons and a **Stationery pad** checkbox. Opening stationery creates an
independent copy. Labels can be sorted in Files or searched with `label:Project`
(or `label:Project notes`). Metadata is local to Macaque and follows filesystem
identity across renames/moves; it is not a portable cross-filesystem tag format.

The small applications icon at the right of the top bar offers **Hide Application**,
**Hide Others**, **Show All**, and window switching for built-in Macaque windows.
External Wayland applications continue to use the compositor's controls.
Mounted removable volumes open directly from their desktop icons. Their context
menu offers safe eject through the existing UDisks backend, with identity checks
and no forced unmount. Unmounted volumes open USB Drives controls first. Drive
removal produces a notification. USB browsing remains read only; use the existing
Import/Export controls for transfers. Trash now changes its icon when full; Put
Back and confirmed permanent emptying remain available.

![Macaque 0.39 actual offscreen desktop render](docs/classic-finder-preview.png)

The **[0.39 installer ISO and SHA256 checksum](https://github.com/Zerocool66612/Classic-Macaque-Os/releases/tag/v0.39-preview-build-3)** are now published. The ISO build and included desktop checks completed successfully. The checksum matches GitHub's recorded ISO digest. The automated BIOS userspace check did **not** confirm startup; Wayland, UEFI, physical USB boot and installation still need manual testing. Start in a VM. The attached boot-check report records those limits.

Run `bash build-iso.sh` or the ISO workflow to produce another candidate. Release names follow the package version automatically.
Desktop packages are only for an existing installed Macaque system, not a live USB
or a stock Ubuntu/Fedora desktop. Back up your data and save work before updating.

## Macaque startup menu theme

The custom GRUB theme uses teal waves, a striped title bar, Macaque branding and a blue selection bar. Installed systems show the boot menu for seven seconds. GRUB keeps its generated kernels, recovery entries, console and edit commands. The live ISO stages the same GRUB theme for UEFI, plus a matching Syslinux background for legacy BIOS.

![Macaque GRUB layout preview — not a firmware screenshot](docs/grub-theme-preview.png)

For an **existing installed Macaque system**, run `sudo bash iso/install-grub-theme.sh` from this source folder. It backs up the current theme/configuration, runs `update-grub`, and restores the previous files if generation fails. It does not run `grub-install` or change partitions. Desktop update packages do not apply this theme automatically.

Theme staging and asset checks pass; actual firmware rendering has not been tested. The 0.39 preview ISO includes this theme. Firmware rendering and actual boot still need manual validation.

## 0.38.2 — Classic window and folder navigation

- Roll up windows using the title-bar shade button, title-bar double-click (Mouse preference), title context menu, or Window menu. Unrolling preserves content and the original size constraints.
- Spring-loaded folders in Macaque Files icon and list views: hover a dragged file over a folder to temporarily browse inside it. Nested folders work; drop or cancel returns to the starting folder. Ctrl-drop still copies. Apps, source folders/descendants, and read-only host locations do not spring open.
- Mouse preferences include an enable switch and hover delay (300–2000 ms; default 700 ms).
- These controls apply to built-in Classic windows and Files; external Linux application windows use compositor controls.
- Source update; the published 0.38.1 ISO does not include this change yet.

# Macaque Classic 0.38.1 — Session Menu

New square monkey/penguin branding in About This Computer, Welcome Center, first-run animated welcome, installer artwork, boot splash and login screen. The round version appears in About This Computer and is included in desktop/assets/branding/round.png.

Install packages/macaque-classic_0.38_amd64.deb on an existing installed Macaque Classic system using the existing update procedure. Log out and back in to refresh desktop branding. This update includes login artwork; boot splash branding is included for newly built ISOs. Existing installations retain their current boot splash.

Build a fresh ISO with ./build-iso.sh using the existing build prerequisites. No ISO was built or boot-tested for this artwork update. The standalone welcome-preview.mp4 is retained from the previous release; the actual first-run desktop animation uses the new shared icon.

# Macaque Classic 0.38 — Setup & Everyday Essentials

Build: extract this kit into a new folder, open that folder in a terminal and run `bash build-iso.sh`. The ISO and checksum are always placed directly in `output/` after assembly/readback. The BIOS QEMU test then runs and saves its result alongside the ISO. A failed or inconclusive boot test no longer hides the assembled image in a root-owned build directory. Failure still means manual boot testing is required before installing.

## Included in this update

- The top-left monkey menu now includes Shut Down…, Restart… and Log Out…. These confirm first, check open built-in documents and running operations, then request native system power-off/reboot or exit the current labwc session back to login.
- These are computer/session actions, not a restart of the Python desktop. System policy and inhibitors apply; failures are displayed. Prototype/nested sessions refuse the power actions and retain Quit Desktop Preview.
- Command dispatch, cancellation, unsaved-work guards, preview isolation and failure feedback were checked with simulated commands. Actual shutdown/restart/logout still need native VM testing.

### Retained desktop drawer tabs

- Classic bottom-edge drawer tabs for built-in windows. Right-click a striped title bar and choose Tab to Desktop, use Window → Tab Active Window to Desktop, or drag the title bar down to the bottom edge.
- Click a tab to open/collapse its drawer. Only one drawer opens per workspace at a time. Right-click a tab to detach it as a normal window or close it; dragging an opened drawer's title bar away also detaches it.
- The actual live window is retained, including unsaved edits. Detach restores its saved normal geometry. Closing still respects the application's save/cancel prompt. Tabs are session-local; they do not automatically reopen apps after logout.
- Tabs follow their workspace and stay reachable on desktop resize. A scrolling/reorderable tab row handles overflow and avoids the visible Control Strip. External Flatpak/emulator windows are not managed by this feature.
- Keeps v0.37.1 branding, including the restored rainbow system-menu icon. Updated ISO output naming now identifies v0.38.

### Retained desktop features

- Non-skippable 15-second welcome: no Skip/Mute buttons; Escape, Return, accept/reject and close requests do not dismiss it before completion. First-login-only policy retained; normal OS shutdown remains under system control.
- Setup Assistant follows the intro: appearance/sound, native Wi-Fi link, validated system time-zone selection through timedatectl/polkit, and essential app links. Finish records completion; reopen from the monkey menu.
- Lock & Sleep: lock, inspect session/lid policy, idle controls and lock-before-suspend. New ISO logind policy suspends on lid close and ignores it when docked. Desktop-package updates retain existing system lid policy. Real wake, docking and password authentication require hardware testing.
- Software Center: confirm adding official user Flathub, refresh metadata, browse/search, list installed user apps and available updates, confirm install/remove/update and launch through native integration. Asynchronous operations have timeouts and close protection. Network and Wayland-capable apps required; real downloads untested here.
- Backup & Recovery: native personal-subfolder backup (hidden files/symlinks excluded), recovery into a fresh folder, and validated appearance/accessibility/clock preference recovery with confirmation and a backup of current settings. Existing 250 MB / 10,000-file limits apply. Startup app lists/executable paths are not imported.
- Accessibility: 11–24 px text, high contrast, visible keyboard focus, reduced motion and keyboard guide. Larger text expands the panel height to fit. Reduced motion shows a still welcome card for the full intro duration. Settings Controls now scrolls.

### Retained welcome soundtrack

- Original gentle synth-and-bell welcome music now accompanies the 15-second intro. Warm chords and a short melody are synthesized locally; no sampled commercial recording is included.
- Welcome music is a separate event in Classic Sounds. Global sound enable, event mute, Do Not Disturb, effects volume and the system output volume apply. The intro has no Mute/Skip controls and ignores dismissal shortcuts until it finishes; existing system sound preferences still apply.
- Updated welcome-preview.mp4 includes the new track. Automatic first-login-only guards, manual replay, and the first-run flow are retained.

### Retained first-run welcome features

- Original 15-second full-screen Qt welcome animation: Hello/Bonjour/Hola, rainbow macaque logo reveal, Welcome to Macaque Classic, Made by Drew and original welcome music. It renders directly in Qt; the included MP4 is a watchable preview of the same frames, not a runtime dependency.
- Automatic playback happens once per account for a newly installed target, on the first native login. Calamares creates a stable installation ID. Existing targets without that new ID are not opted in by a desktop update. Live USB and desktop-preview sessions never auto-play it.
- A private persistent claim is written before playback, so an interrupted session or a crash does not trigger another automatic greeting. If that claim cannot be saved, automatic playback is skipped rather than risking a loop.
- The intro completes before Setup Assistant opens. Existing sound preferences, event settings, Do Not Disturb and system output volume are respected.
- Monkey system menu → Replay Welcome lets you watch it manually, including in previews. Replaying does not reset the automatic first-run claim.
- Includes welcome-preview.mp4 with the original music. This preview is encoded from the actual Qt animation; real installed-session playback, compositor stacking, audio hardware and end-to-end first-login installation still need VM/hardware testing.

### Retained desktop features

- Compact top panel: 22 logical pixels (previous released default: 32), spacious mode: 28. Text remains 12 px; icon sizes are retained.
- Always-visible search button beside Controls opens the internal apps/files search. Native Macaque sessions also offer an explicit This PC home-files scope. Hidden files and symlinks are excluded; scans stop at 10,000 entries or 250 matching files. Preview sessions keep search inside the managed Classic volume.
- New front-facing macaque crest with six horizontal retro rainbow colors, inspired by the small host-panel logo reference. This is a redraw, not the exact original asset.
- Full source kit: no separate panel patch required. This version identifies itself as 0.38 and produces distinctly named 0.38 media.

### Retained laptop and reliability features

- Touchpad: tap to click, natural scrolling, disable while typing and pointer speed.
- Displays: modes, scale, monitor position and rotation, saved confirmed settings and an independent 20-second rollback guard. Recovery is best effort if the compositor or hardware fails.
- Power Profiles: select profiles supported by the system service.
- Bluetooth: power, discovery, connect/disconnect, confirmed removal and a native PIN/passkey pairing wizard.
- Audio Devices: output/input selection, microphone level and mute, test tone.
- Recovery & Diagnostics: bounded local logs, service information and private ZIP export to Documents. Review before sharing; no automatic upload.
- Installer Status: preserved stdout/stderr, exit codes, logs and a confirmed restart action. A normal wizard exit may also mean cancellation. The final installer page offers an unchecked restart choice.

All 30 desktop suites and build-kit checks passed with offscreen Qt and simulated hardware services. ISO assembly, real hardware controls, physical installation and reboot remain unverified.

### Retained from 0.31

- Installer password rule fixed in the build: 8–128 characters, matching confirmation, no inherited dictionary-score rejection. The installed system's PAM policy is unchanged.
- Screenshot app in Applications, the system menu and Controls: Classic desktop or Classic window, plus actual Wayland full-screen and region capture through grim/slurp. Optional 0–10 second delay, pointer inclusion for native captures, preview, clipboard copy and automatic PNGs in Macaque HD/Pictures. Esc cancels region selection. Print opens the tool; Shift+Print selects a region; Ctrl+Print captures the display. Full-screen/region mode includes external app windows; Classic captures only cover the Qt desktop/windows.
- Laptop Controls panel: output volume, mute, microphone mute, screen brightness, battery status and a link to Battery & Power.
- Global Wayland laptop media keys: speaker mute/down/up, microphone mute and brightness down/up. Changes use the default PipeWire device and logind backlight controls in 5% steps. Output is capped at 100%; backlight stays at least 5%. Feedback appears over the Classic desktop and may be covered by external app windows.
- F-key row behavior follows the keyboard's media events. Fn/Fn Lock may be needed. Ordinary F1–F12 remain app shortcuts. No firmware-level Fn remapping is claimed. VM brightness and external-monitor brightness generally do not expose a supported laptop backlight.

Keyboard routing, PipeWire/logind boundaries, screenshot saving/cancel/failure cleanup and UI checks are verified with fixtures/offscreen Qt. Real laptop keys/backlight, microphone/audio hardware and live Wayland grim/slurp capture still need device testing. No new ISO was assembled here. The prior desktop was reached in VirtualBox with 3D acceleration enabled; physical USB boot remains unresolved.

## Build on Ubuntu / Kubuntu

Use an x86-64 Linux computer with Internet, Docker, about 60 GB free space and preferably 8 GB RAM. Open the extracted `macaque-classic-installer-kit-v0.38` folder in Terminal, or clone the repository. First-time Docker setup:

```bash
sudo apt update
sudo apt install docker.io
sudo systemctl start docker
```

Then run:

```bash
bash build-iso.sh
```

The builder uses a privileged Debian live-build container. It mounts this kit and its output folder; it does not flash USB or install to the host. Finished media is `output/macaque-classic-0.38-installer-DATE-TIME.iso` with `.sha256` and `.boot-check.json`. Boot-test logs are `output/boot-check.log` and `output/boot-check.qemu.log`. The generated ISO is copied before the QEMU test. An inconclusive test is reported explicitly; it is not a successful boot certification. The earlier empty serial-log failure can occur while the manually booted VM reaches the desktop. Manual VirtualBox testing requires VMSVGA with 3D acceleration enabled for the accelerated compositor.

## Installed desktop update

The included `packages/macaque-classic_0.38_amd64.deb` is only for an existing installed Macaque target, not the live USB or your normal Ubuntu/Kubuntu build host. It rebuilds the Control Strip for target Qt and may download dependencies:

```bash
sudo apt install ./packages/macaque-classic_0.38_amd64.deb
```

Save work and reboot afterward. Installer-policy and boot-image changes require a new ISO; a desktop update cannot change an already-built ISO. Package configuration is not tested in a real target chroot here. Keep your older working image and backups.

## Wayland and compatibility

The OS uses labwc, greetd/gtkgreet, native Qt/GTK/SDL Wayland clients, swaylock, swayidle and GTK/wlroots portals. Debian's labwc package pulls in XWayland binaries, but the session disables the XWayland server and provides no automatic X11 fallback. Flatpaks are launched with Wayland access and X11 sockets disabled. Older X11-only applications and some emulator builds will not run. External apps retain compositor-managed windows above the Classic desktop; internal apps use classic Qt frames.

The installed login requires a password. Live media has the `macaque` account and live-only recovery console on Ctrl+Alt+F2. Recovery autologin/account-initialization overrides are removed from the installed target. Lid closing uses system logind policy; custom lid actions are disabled. The visual screensaver is not a secure lock.

The offline installer and checked GRUB wrapper retain selected-disk handling and root UUID checks. Another physical disk can retain an older bootloader; do not rewrite other disks blindly. Swap defaults to none, with an optional swap file. Actual physical USB/bootloader installation remains unverified for this release.

## Testing and publication

26 desktop suites pass offscreen, including native Control Strip loading, real internal screenshot PNG/clipboard checks, media key routing and mocked PipeWire/logind/grim/slurp boundaries. Build-kit fixtures check password rules and installed recovery cleanup. The authoring runtime denies AF_UNIX, so the real shortcut socket test is explicitly skipped. No 0.38 ISO assembly, live display capture, PAM authentication or physical laptop key/backlight/audio test ran here.

[GitHub releases](https://github.com/Zerocool66612/Classic-Macaque-Os/releases) contain published ISO assets; source archives are build kits. Source pushes do not upload an ISO or update installed machines. Software Update discovers matching desktop `.deb` and `.deb.sha256` release assets. No signed custom Macaque update feed is claimed.

## Desktop gallery (0.30.4)

Current 0.30.4 UI, rendered from the Qt desktop code with the real embedded Control Strip and example data. These are offscreen UI captures, not photographs of a hardware boot. The author has reached the desktop in VirtualBox with 3D acceleration enabled; physical USB boot and installation remain under testing.

### Dark mode

![Macaque Classic 0.30.4 dark desktop with Files, Notes, Teapot Studio and Control Strip](docs/desktop-0.30.4-dark.png)

### Light mode

![Macaque Classic 0.30.4 light desktop with Files, Notes, Teapot Studio and Control Strip](docs/desktop-0.30.4-light.png)

The system menu uses the new white macaque profile, with green only on hover/press. ISO files belong under **Releases → Assets**; GitHub's source ZIP is a build kit, not a bootable ISO. Check the version shown on each release before downloading.

---

Project direction and original Control Strip: Drew Owen. AI-assisted development. No general project redistribution license has been selected; dependency notices remain in effect. No Apple ROM, OS image or application is bundled. Classic Mac emulator configuration does not implement Mac OS 9.2.2 application compatibility. No UNIX certification is claimed.

0.38 restores the original rainbow monkey system menu icon; other branding keeps the new artwork.

</details>
