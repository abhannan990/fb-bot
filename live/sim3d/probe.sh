#!/bin/bash
set -x
mkdir -p /tmp/a && cd /tmp/a
curl -sL -o ual.zip https://opengameart.org/sites/default/files/universal_animation_librarystandard.zip && unzip -q -o ual.zip
cd "$GITHUB_WORKSPACE"
blender -b -P live/sim3d/scene.py -- /tmp/out still 2>&1 | grep -E "ACTIONS|BONES|OBJECTS|Error|error" | cut -c1-3000
