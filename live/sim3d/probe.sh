#!/bin/bash
# Probe: what tools and free 3D assets are available on the GitHub machine
set -x
blender --version | head -2
mkdir -p /tmp/a && cd /tmp/a
curl -sL -o ual.zip https://opengameart.org/sites/default/files/universal_animation_librarystandard.zip; ls -la ual.zip; file ual.zip
unzip -l ual.zip | head -60
