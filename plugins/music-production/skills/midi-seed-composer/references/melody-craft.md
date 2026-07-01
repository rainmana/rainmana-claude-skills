# Melody craft crib sheet

Read this before composing. The engine handles pitch math; these are the
decisions that make a seed sound *authored* instead of generated.

## Mode selection by vibe

| Wanted feel | Mode | Why |
|---|---|---|
| Ancient folk, lament, ballad | Aeolian | No leading tone = pre-tonal, "old" |
| Defiant/earthy minor, Celtic/Nordic | Dorian | Raised 6th brightens without sweetening |
| Ominous, ritual, Iberian/metal | Phrygian | b2 above tonic is the threat note |
| Dreamy, floating, film-score wonder | Lydian | #4 refuses to resolve downward |
| Anthemic folk-rock, sea shanty | Mixolydian | Major with b7 = major without piety |
| Euphoric pop, hymn | Ionian | Save it for when sincerity is the point |
| Blues/rock riffs, pentatonic chant | Minor pentatonic | No semitones = nothing to resolve |

## Idioms that read as "authored" (use one or two, not all)

- **The b7 dip below tonic** (Aeolian/Dorian/Mixolydian): melody touches the
  lowered 7th *underneath* the tonic and returns. The oldest gesture in folk
  music. In Bb: Ab3 under Bb3.
- **The Dorian lift**: one raised-6th appearance late in an otherwise Aeolian
  tune = a shaft of defiance/light. Don't repeat it; it's an event.
- **Suspended ending**: end a refrain on scale degree 3 or 2 instead of the
  tonic. Strophic songs repeat because the melody keeps asking a question.
- **Phrygian b2 neighbor**: tonic–b2–tonic as an ornament = instant ritual
  menace.
- **Under-third cadence**: approach the final tonic from below (degree 7 or
  b7 → 1) rather than descending onto it — medieval/folk fingerprint.

## Contour templates

- **Arch**: rise across phrases 1–2, peak in phrase 3, descend to cadence.
  The default; almost always right for ballads and anthems.
- **Lament descent**: each phrase starts lower than the last. Grief shape.
- **Axis/chant**: circle one reciting tone with neighbor motion; melody as
  incantation (ritual, verses meant to carry many lyrics).
- **Wave (pop)**: small arch per phrase, highest arch at the hook.

**Peak discipline: touch the melody's highest note exactly once.** Repeated
peaks stop being peaks. Place it ~60–70% through the strophe.

## Phrase and rhythm rules of thumb

- 4 phrases per verse section (AABA', ABAB', or AAAB). Repetition with one
  variation is what makes a melody learnable on first listen.
- Mostly stepwise motion; **one memorable leap** per strophe (4th, 5th, or
  6th), ideally at the emotional pivot. Approach or leave leaps by step in
  the opposite direction.
- Long notes at phrase ends = singable (breath). End phrases on units 2–3x
  the prevailing note length.
- 6/8 lilt patterns: quarter+eighth (long-short) is the processional/ballad
  cell; three even eighths for urgency; dotted-quarter for arrival notes.
- Match range to the voice: keep melodies inside a 9th–10th and inside the
  target VOCAL_RANGES entry (seedlib). Fragile/intimate briefs want the
  *lower two-thirds* of the range; belted anthems can sit near the top.

## Structure defaults for seeds

- Strophic ballad: 2-bar drone intro → strophe (8-bar verse + 4-bar refrain)
  → repeat strophe with percussion added → 2-bar outro on held tonic.
- Pop seed: 4-bar chord/arp intro → 8-bar verse melody → 8-bar hook melody
  (higher, simpler, more repetition) → hook again with countermelody.
- Escalation is data: putting the arrangement growth *in the seed* (solo →
  +drone → +pulse) transfers dynamics to Suno, not just pitch.
- 30–60 seconds total. Long enough to establish, short enough to leave room.

## Sanity checks before rendering

- Run `check_in_mode(events, root, mode)` — intentional chromatic notes
  (Dorian lift, Phrygian neighbor) will flag; confirm they're the ones you
  meant.
- Confirm the peak note occurs once. Confirm the final melody note is the
  tonic (or a deliberate suspension).
- Say the contour out loud in the explanation to the user: which bar peaks,
  which idiom is in play, why the mode fits the brief. The user is making
  creative decisions; give them the reasoning, not just the file.
