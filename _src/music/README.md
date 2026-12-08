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
| still-standing.mp3 | Anno Domini Beats – Still Standing | – |
| drop.mp3 | Anno Domini Beats – Drop | – |
| dark-tranquility.mp3 | Anno Domini Beats – Dark Tranquility | – |
| free-me.mp3 | NEFFEX – Free Me | – |
| statement.mp3 | NEFFEX – Statement | – |
| manifest-it.mp3 | NEFFEX – Manifest It (Instrumental) | – |
| not-for-nothing.mp3 | Otis McDonald – Not For Nothing | – |
| mission-to-mars.mp3 | Audio Hertz – Mission to Mars | – |
| beat-your-competition.mp3 | Vibe Tracks – Beat Your Competition | – |
| bunny-hop.mp3 | Quincas Moreira – Bunny Hop | – |
| jazz-in-paris.mp3 | Media Right Productions – Jazz In Paris | – |
| if-i-had-a-chicken.mp3 | Kevin MacLeod – If I Had a Chicken | – |
| sfx/click.mp3 | Pen Clicking (SFX) | taps on steps and checkmarks |
| sfx/riser.mp3 | Suspense Builder (SFX) | short build into the price |

Upbeat pool (use these for new Shorts; they suit the fast pace): free-me, manifest-it, statement, no-turning-back, beat-your-competition, take-you-home-tonight, golden, drop, mission-to-mars, spring-in-my-step. The slower tracks (bunny-hop, if-i-had-a-chicken, jazz-in-paris, dark-tranquility, still-standing, retro, not-for-nothing, inception, forgiveness) are kept for older videos only.
Popular chart or film songs are never used: they are not licensed for this channel and would get copyright claims.

Add music to a rendered Short:

    python3 _src/video/set_music.py _src/video/specs/<k>.json _src/music/<track>.mp3 m

It picks the strongest 28.5 s section of the track on a beat, adds the clicks and the price build, fades out and sets YouTube loudness (-14 LUFS). Pass an offset in seconds as a 5th argument to choose the section yourself. Put "Music: <Artist> – <Track>" in the post text.
