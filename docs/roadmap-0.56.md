# Macaque Classic 0.56 — Stability and reliability

## Phase 1: 0.56.01 — Session reliability

- Restart and shutdown use the system login manager with interactive Polkit authorization. The existing confirmations, unsaved-work checks, installer guard and preview restriction remain in place. Failed requests surface the real service error; there is no forced reboot, administrator bypass, or automatic retry.
- An unexpected desktop-process exit gets one safe-session relaunch without deliberately restarting labwc or the background session services. A clean exit, explicit stop, preview, or a failure in a safe session does not trigger another relaunch. If recovery fails, the existing diagnostics path remains available. Unsaved data in the crashed process is not recoverable by this mechanism.
- Local diagnostics include session activity/type and read-only power authorization checks. Nothing is uploaded.
- New mocked regression tests run on the host and in the packaged desktop test suite. Hardware checks still required: authenticated restart/shutdown, two monitors, sleep/resume, and recovery on a physical desktop/laptop.

## Subsequent phases (planned, not shipped)

1. Input/sleep/display reliability: reproduce device freezes and wake failures with kernel, compositor and session diagnostics; test hotplug and dual-monitor recovery. No blind driver/kernel changes.
2. Startup and memory: measure boot/session startup time and memory on the 6 GB laptop and AMD desktop; reduce blocking work only after profiling.
3. Update and recovery: retain trusted versioned Debian packages, validate interrupted-update recovery and offer explicit rollback; do not automatically downgrade OS packages or touch personal files. Expand the existing one-login safe mode into a documented recovery workflow.
4. Macaque First Aid and System Profiler: expand local-only diagnostics, storage/device health and repair suggestions; require explicit authorization for repairs. Never repair mounted filesystems in place.
5. Backup and restore: scheduled backups to selected external drives with free-space checks, incremental verification, clear restore destinations, and opt-in scheduling. Keep existing manual backup/recovery available.
6. Software Center, network browser, wireless and power: improve update/uninstall status, dependency handling, and network discovery; test on real hardware. Preserve package signatures and credential privacy.
7. Appearance and responsiveness: polish themes, animation and desktop controls after the reliability baseline passes.

Every phase should keep the existing ISO and Debian package CI, installer/boot tests, updater download verification and regression guards. Physical-hardware checks are a separate release qualification, not implied by CI success.
