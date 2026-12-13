#!/usr/bin/env bash
set -euo pipefail
case "${1:-}" in
 creative) packages=(gimp audacity obs-studio);;
 office) packages=(libreoffice);;
 fonts) packages=(fonts-noto-cjk fonts-noto-extra);;
 codecs) packages=(gstreamer1.0-plugins-ugly);;
 diagnostics) packages=(vulkan-tools);;
 *) echo 'Usage: bash install-optional-apps.sh {creative|office|fonts|codecs|diagnostics}'; exit 2;;
esac
sudo apt update
sudo apt install "${packages[@]}"
