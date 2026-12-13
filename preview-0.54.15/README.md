# Macaque Classic 0.54.15 preview · Debian 13 amd64

This directory contains the desktop preview for existing Macaque Classic installations. The desktop sources for this build are included in the package under /opt/macaque-classic. The older top-level desktop directory on this branch is historical. Use the package below for testing.

The desktop update includes 15 application icons, new Macaque Web artwork, Bluetooth and launcher changes, and window and theme work. Test on a spare installation or snapshot first. The package configures greetd and builds the native Control Strip. Back up local desktop and login customizations before installation.

From this directory in a checkout of release/0.54.15, assemble the package and verify its checksum.

```sh
bash assemble.sh
sudo apt install ./macaque-classic_0.54.15_amd64.deb
```

Reboot after installation. Macaque-05415.zip is an alternative incremental patch for supported 0.54 builds. Do not install both.

## Installer test plan

The installer checksum and five part checksums are supplied here for verification. The ISO itself is separate. Once all five installer files are available, run these commands alongside the checksums.

```sh
sha256sum -c parts.sha256 &&
cat Macaque-05415.part0[1-5] > Macaque-Classic-0.54.15-amd64.iso &&
sha256sum -c Macaque-Classic-0.54.15-amd64.iso.sha256
```

SHA-256 checksums are unsigned. The filesystem contents were checked offline. Boot and installation testing is pending. Please report Proxmox SeaBIOS and OVMF results separately, including first boot after ejecting the ISO. For ThinkPad E580 tests, Wi-Fi, suspend/resume and desktop responsiveness are especially useful.
