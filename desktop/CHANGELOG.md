## 0.52.11 — Native desktop and application integration preview

- Native Wayland application windows, extended displays, cross-monitor window movement and edge snapping.
- Shared desktop selection, context menus and movable desktop icons across outputs.
- Desktop tabs with configurable gestures; native drag-to-bottom remains unavailable.
- Persistent browser profile, cookies, history and tab restoration.
- Light and dark login themes and lock-screen appearance settings.
- Automatic update indicator, configurable checks and manual check status.
- Installed Linux and Flatpak application discovery, icons, menus and desktop shortcuts.
- Include libglib2.0-bin for gio application launching; Steam remains optional.
- Improved local hardware and graphics diagnostics and independent Control Strip themes.
- Physical hardware regression testing remains ongoing.

## 0.50.05

- Initialize connected displays before desktop startup.
- Include GPU firmware, Mesa diagnostics and video acceleration packages.
- Allow XWayland for legacy applications in the native Wayland session.
- Physical multi-monitor and GPU validation pending.

## 0.50.05 — Appearance & Desktop Polish

- Fixed Control Strip expanded background gaps.
- Preserved transparent collapsed Control Strip corners.
- Improved Classic Platinum appearance.
- Added custom system accent color selection.
- Unified desktop and Finder accent colors.
- Removed unwanted yellow selection highlights.
- Corrected desktop icon selection behavior.
- Added independent desktop and Control Strip themes.
- Added optional two-way theme synchronization.
- Added Reset Appearance to Defaults.
- Added empty-desktop deselection handling.

## 0.50.04 — Preserve native Control Strip redesign during installation

- Package installation and local rebuild compile the maintained embedded C++ source rather than regenerating it from the older upstream snapshot.
- Retains existing module behavior and optional original frame.

## 0.50.03 — Platinum interface refinement

- Original Qt stylesheet refinements: compact beveled scrollbars, progress bars, sliders, group boxes and default-button borders.
- Existing palettes, accent colors, window controls and applications retained. Inspired by Platinum9.1 and browser Platinum projects; no third-party artwork or fonts imported.

## 0.50.02 — Compact Platinum Control Strip

- New 24-pixel compact frame with 31-pixel module spacing and angled grip.
- Right-click the grip to toggle Compact Platinum frame; previous custom dimensions and artwork remain available in the original frame.
- Existing module actions, order, visibility, drag and collapse behavior retained in source. No new scrolling controls in this revision.

## 0.50.01 — Macaque appearance presets and recent documents

- Save and import validated portable .macaque-theme appearance presets in Appearance Manager.
- Save a recovery preset automatically before applying an imported appearance.
- Clear Recent Documents history without deleting user files.
- Original implementation and offline tests; reviewed ZacOS 9 as a feature reference without copying code.

## 0.50.00 — Linux diagnostics expansion and classic appearance improvements

- Portable appearance presets: save, import, validate and automatically back up before applying.
- Clear Recent Documents from the Macaque system menu without removing user files.
- Adds original theme validation and offline regression tests, inspired by a review of ZacOS 9. Not a copy of its GPL source.

- Add CPU, memory, storage, filesystem capacity and PCI inventory to Recovery & Diagnostics.
- Retain existing desktop and installer functionality. Preview build; hardware validation pending.

## 0.42.3 — Full-screen from the first Install click

- Fix the missed first screen: the desktop Install icon now opens disk/swap preparation as a real full-screen top-level window, rather than a 760 × 530 internal window.
- Keep confirmation dialogs normal-sized and preserve disk/swap confirmation and busy-operation guards.
- Provide Back to Desktop and hide the full-screen preparation view when opening Terminal or handing off to Calamares.
- Validate the actual desktop-icon double-click, screen-sized geometry, repeated opening, normal confirmation dialogs and wizard handoff. The ISO repeats this test on Wayland without real disk or sudo operations.

## 0.42.1 — Independent window controls and full-screen installer

- Choose Classic square buttons or Traffic lights independently of light/dark colors and interface fonts.
- Choose Left or Right placement for the full group of window controls. The default is Left.
- Apply choices immediately to existing built-in windows and native Linux windows using compositor decorations. Applications with their own title bars retain their own controls.
- Appearance and Settings → Fonts both expose synchronized Button style and Button position selectors. Preferences survive login.
- The live installer wizard now uses Calamares' supported frameless/full-screen branding mode; confirmation dialogs retain normal sizing.
- Keeps GNU Chess and the successful 0.41.2 boot/install foundation.

## 0.42 — GNU Chess and Classic window controls

- Play GNU Chess inside the built-in board, with Quick, Normal and Deep thinking times. GNU Chess is included in the ISO and installed as a desktop-update dependency.
- Engine searches run outside the UI thread and cancel on undo, game/mode changes and close. Practice and two-player modes remain available.
- Classic interface uses square Platinum close, minimize and zoom boxes. Appearance and Settings → Fonts provide Match theme, Classic and Traffic lights choices, applied immediately to open built-in windows.
- Native Linux windows receive matching Platinum glyphs; applications drawing their own title bars retain their own controls. Log out/in after updating for compositor theme changes.
- Keeps the installed/booting 0.41.2 installer foundation and light blue selections.

## 0.41.2 — Installer graphics and selection colors

- Route every live installer launch through the validated native Wayland helper.
- Use software Qt Quick rendering for installer slideshow stability; retain verbose logs and signal exit status.
- Use light blue desktop selections and accessibility highlights.
- Gate ISO publication on actual Wayland installer startup and branded slideshow rendering, alongside installed boot/update checks. Full GUI installation and laptop testing remain manual.

## 0.41.1 — Installer bootloader and dialog corrections

- Restrict the desktop maximize rule to the desktop title, keeping dialogs normal-sized.
- Finalize GRUB again after package changes, immediately before installer unmount.
- Reject BIOS targets that are not the whole disk containing the installed boot files.
- Probe fresh boot UUIDs, regenerate the menu before embedding GRUB, and remember the selected BIOS disk for Debian updates.
- Gate ISO publication on disposable installed-disk BIOS boot and a real desktop package upgrade with a subsequent two-drive boot.
- Publish matching desktop package/checksum alongside the ISO.
- Physical laptop, UEFI installation, and full Calamares GUI validation remain manual.

## 0.41 — Update Center and recovery

- Show release notes, transfer activity, running-version checks and update history.
- Publish desktop .deb + SHA256 release assets so the in-system updater can find them.
- Retain installed desktop packages and offer explicit rollback to saved older versions.
- Serialize desktop installs, verify inspected hashes again and record failed/cancelled operations.
- Add one-login recovery startup: skip startup apps, display restoration and window animations without changing preferences.
- Include desktop update history in local diagnostics reports.
- Rollback is package-only, not an OS snapshot; the first upgrade may lack a previous cached package.
- Real APT changes, recovery login and hardware installation require manual testing.

## 0.40.1 — Macaque Web downloads

- Follow user-clicked new-window download links inside browser tabs; block automatic popups.
- Use server-suggested filenames and unique default names for existing files.
- Add Web Downloads progress, cancellation, saved/failed status and Show in folder.
- Confirm before closing active downloads; keep download files separate from installation.
- Verified a real local HTTP attachment byte-for-byte with Chromium sandbox enabled.
- External authenticated downloads and physical-device integration still need testing.

## 0.40 — Optional work and fonts

- Pause optional UI timers when inactive; preserve hidden countdown alarms.
- Defer Chess, Teapot, browser and backup modules until requested.
- Bundle MIT-licensed Chicago Kare, Settings/Fonts and Standard fallback.
- Stage font and attribution into both ISO filesystem and desktop package.
- Keep USB, Wi-Fi, lock and power service behavior unchanged.

## 0.39 — Classic Finder behavior

- Spatial folder windows, per-folder view/geometry/layout memory, grid positioning.
- Managed aliases with Show Original, rename tracking and missing-target repair.
- Get Info panels with custom icons, labels and stationery pads; label sorting/search.
- Multi-selection retention, scoped file shortcuts, and multi-item file actions.
- Running-app menu with application hiding and workspace-aware Show All.
- Direct mounted-drive opening, deferred/revalidated safe eject, removal notices.
- Full/empty Trash icon, keeping the existing reversible Trash backend.
- Silent checks avoid audio device probing; explicit fake audio checks remain active.

## 0.30 Wayland preview

Native labwc session, greetd/gtkgreet login, swaylock/swayidle, portals, Wayland-only launch rules and compositor shortcut integration. Lid overrides disabled pending implementation; logind owns lid policy. Offscreen/fixture checks pass; live GPU/PAM/locking/installer integration still requires machine testing.

# Changelog

## 0.20 — Web, workspaces and files

- Embedded Qt WebEngine browser with tabs, bookmarks and website downloads;
  regular-user execution with sandbox retained. Live rendering remains unverified.
- Four internal workspaces, overview, names, move-window controls and shortcuts.
- File-manager sidebar, pinned folders, editable address, history, filter, sort,
  hidden-file control, live filesystem refresh, F5 and Ctrl+L.
- Welcome Center and optional startup preference.
- Safe publish helper for a separate empty GitHub repository.
- New integration tests; prior desktop features and data formats retained.

## 0.14 — Daily preview

- Added Classic Downloads: paste a direct HTTPS file link, track progress, cancel,
  and save into Macaque HD/Downloads without switching to the host browser.
- Included a GIMP Flatpak-reference link and an explicit Install downloaded Flatpak
  action that hands the downloaded file to the existing Flatpak installation panel.
- Added size/time/redirect limits, TLS validation, cancellation cleanup and protection
  against overwriting existing downloads. Files never install or run automatically.
- Prepared standalone GitHub project documentation, a source-only test runner,
  ignore rules and a concrete compatibility/status table.

## 0.13

Experimental Flatpak discovery/file-based installation and emulator setup panels.
Real Flatpak launches and Mac OS guest boots remain unverified.

## 0.12

Unified internal Search Classic (F6), icon-only system menu, Backup & Recovery,
internal ZIP/media associations and Copy Path.

## 0.11

Simplified top bar and original classic-style sound effects with volume/mute.

## 0.9–0.10

Built-in desktop apps, Chess, software-rendered Teapot Studio, wallpapers, mouse
preferences, file dragging, desktop settings, notifications and window controls.
