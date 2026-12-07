# Music for Shorts

From the YouTube Audio Library (downloaded by the channel owner). Use only in videos for this channel. Never link to or publish these files on their own.

| File | Track | Used for |
|---|---|---|
| spring-in-my-step.mp3 | Silent Partner – Spring In My Step | P6 |
| golden.mp3 | Vibe Tracks – Golden | P3, B1 |
| take-you-home-tonight.mp3 | Vibe Tracks – Take You Home Tonight | P2 |
| no-turning-back.mp3 | NEFFEX – No Turning Back | P7 |
| forgiveness.mp3 | Patrick Patrikios – Forgiveness | P4 |
| retro.mp3 | Wayne Jones – Retro | P8 |
| inception.mp3 | Aakash Gandhi – Inception | P5 |
| sfx/click.mp3 | Pen Clicking (SFX) | taps on steps and checkmarks |
| sfx/riser.mp3 | Suspense Builder (SFX) | short build into the price |

Add music to a rendered Short:

    python3 _src/video/set_music.py _src/video/specs/<k>.json _src/music/<track>.mp3 m

It picks the strongest 28.5 s section of the track on a beat, adds the clicks and the price build, fades out and sets YouTube loudness (-14 LUFS). Pass an offset in seconds as a 5th argument to choose the section yourself. Put "Music: <Artist> – <Track>" in the post text.
