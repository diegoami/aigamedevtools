# City ambience loops (P4, Stable Audio)

Four looping beds, stereo 44.1 kHz Vorbis, 22 s, matched to -23 dBFS RMS: `street_traffic.ogg`, `ubahn.ogg`, `horns.ogg`, `crowd_cafe.ogg` (details in `ambience.json`).

**Status:** interim. The owner chose Stable Audio as the ambience source and wants the **local, free Stable Audio Open** (needs a one-click licence acceptance on the Hugging Face model pages, not done yet). These files come from the hosted **Stable Audio 3 Small SFX** on fal.ai (about $0.03 per clip), generated at guidance 1.5 (higher guidance hard-clipped the audio), loudness-matched with a lookahead limiter and turned into loops with a 2 s equal-power crossfade. Recipe, scripts and the comparison with the synth and ElevenLabs versions: [`probes/P4-city-ambience/`](../../probes/P4-city-ambience/README.md).

Known: the crowd clip has a few very loud clinks that the limiter squashes (RMS -26.9 dBFS); nobody has listened to these in the game yet. Licence terms not reviewed.
