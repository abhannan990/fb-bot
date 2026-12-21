# Eagle 7 sample (archive long-video look, 16:9)
1. Voice: vb/audio/cg/*.json -> vb-voice.yml (tag cg-voice1, Lewis ref) -> make_voice.py (trims, gaps, writes eng/src/tl.json + eng/audio_voice.wav)
2. 3D studio clip: copy story3/assets/sketchfab/m4_sherman.glb to eng/models/, then
   Q="&dur=<beat 2 dur>&xr0=1.2&xr1=2.2" PAGE=3d.html GL=swiftshader node render.mjs marks 24 s3d/marks.json  and  ... DPR=1.5 node render.mjs jpgs s3d 24
3. eng/sound.py (music ../mus/death.ogg from OpenGameArt) -> audio/mix.wav
4. DPR=1.5 node render.mjs video out.mp4 24 <from> <to> in 4 parallel parts, concat, mux.
Needs node_modules: playwright (global link), three, @fontsource anton/inter/ibm-plex-mono/playfair-display/special-elite.
