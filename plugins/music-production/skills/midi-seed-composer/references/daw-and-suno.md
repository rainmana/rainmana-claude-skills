# Logic Pro & Suno integration notes

## Logic Pro import

- seedlib writes **SMF format 1** (multi-track) with named tracks; Logic
  creates one software-instrument track per MIDI track and shows the names.
- Percussion is written on **channel 10** with GM keys (seedlib GM_PERC), so
  a Drum Kit / Drum Machine Designer patch maps correctly.
- Tempo + time signature are embedded. When dragging the file into an
  existing project, Logic asks whether to import tempo — tell the user to
  accept it (or pre-set the project tempo) or the regions will be reinterpreted
  at the project tempo.
- Compound meters: seedlib's `tempo` argument is the **dotted-quarter BPM**
  in 6/8, 9/8, 12/8 (the felt pulse); the file's embedded quarter-note tempo
  is derived automatically (×1.5). Mention the felt pulse to the user, not
  the internal number.
- Note lengths are written at 96% of full value so repeated notes don't
  merge/legato on import.
- Drones re-strike (default every 4 bars) instead of one very long note —
  survives quantize operations and sounds bowed on sustained patches.

## Suno audio-input seeding

- Feed the **WAV**, not the MIDI (Suno takes audio input; MIDI is for the DAW).
- Render **dry and plain on purpose** — no reverb, simple timbres. A produced
  seed makes Suno imitate the production; a plain seed makes Suno keep the
  pitch/contour/dynamics and reinterpret the timbre with the style prompt.
- 30–60 s of seed is the sweet spot: enough to establish melody + arrangement
  shape, enough room left for Suno to develop it.
- Put the **arrangement escalation in the seed** (solo verse → verse + drone
  → verse + percussion): Suno inherits dynamic shape from audio input more
  reliably than from style-prompt adjectives.
- The style prompt still matters — seed constrains *what* is played, prompt
  constrains *how it sounds*. Keep the user's style prompt and negative
  prompt in play; the seed replaces melody-invention dice rolls only.
- If the user re-voices the MIDI through their own Logic instruments and
  bounces that as the seed instead, even better — closer timbre priors.

## Revision workflow

Seeds are parametric. When the user wants changes ("peak earlier", "narrow
the range", "make the refrain darker", "swap to Dorian", "half-time the
drum"), edit the event lists / parameters and regenerate both files. Never
ask the user to accept a near-miss; thirty-second turnaround is the point.

Keep the generation script in the working directory during the conversation
so revisions are edits, not rewrites, and offer the script itself to users
who want to iterate in their own environment.
