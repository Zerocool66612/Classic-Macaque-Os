# Macaque Classic: comparison with ZacOS 9

Source reviewed: https://github.com/chromasystemprofessional/Zac-OS-9

ZacOS 9 is GPL-3.0-or-later. Its architecture and product features are useful references, but code and artwork are **not copied** into Macaque Classic. The additions below are independently written.

## Implemented in this Macaque update

- Portable, data-only appearance preset save/load via Appearance Manager.
- Strict validation for imported presets: only known colors, desktop patterns, built-in wallpaper names, window-button preferences and sound/strip toggles.
- Saved themes never contain scripts, arbitrary file paths, credentials or user data.
- An existing preset is never overwritten by export. Before applying an imported preset, Macaque saves an automatic rollback preset.
- Clear Recent Documents command with confirmation; files remain untouched.
- Regression tests for preset serialization, invalid fields, duplicate JSON keys and import size limits.

## Worth improving next (prioritized)

1. **Separable desktop shell:** split the main window, file browser, menu bar and other apps into independent Wayland-friendly processes; retain the existing labwc session until a replacement is proven.
2. **Printer Picker and Print Queue:** native CUPS integration, discovery, feedback and queue management, without writing a new print stack.
3. **Spring-loaded folders:** hover-to-open while dragging in Finder, with cancellation and accessible delay setting.
4. **Network browser:** discover SMB servers and saved shares using system services, protect credentials with the desktop secret store.
5. **Offline updater:** allow an authenticated local update package or ISO source, with integrity validation and clear rollback behaviour.
6. **Account and guest modes:** use native Linux account/session services and proper permission separation, not parallel in-app accounts.
7. **True theme bundles:** extend presets to optional user-provided icons, cursors and sound sets with strict resource limits and licensing checks; do not import third-party executable data.
8. **Accessibility and internationalization:** keyboard navigation, screen-reader semantics, scaling and translated help.
9. **Native Wayland window behavior:** unify classic window controls across internal Qt apps and external Wayland windows.
10. **Documented privacy contract:** declare every network contact and ensure no implicit telemetry is added.

Macaque already has classic window-control choices, recent documents, a Control Strip, a Software Center, an Extensions Manager, backup/recovery and basic Mac emulation launch helpers. Prioritize improving and testing those existing features rather than cloning them.

## Testing gates

The source checks and desktop package CI run automatically. Do not claim tested native Wayland behavior, hardware compatibility or a successful installer/ISO merely because a package workflow passes.
