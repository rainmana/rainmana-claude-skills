"""
seedlib — compose-to-MIDI/WAV engine for melody seeds.

Claude composes the notes (the creative act); seedlib handles pitch math,
multi-track MIDI export (Logic Pro friendly), and a dry WAV render (Suno
audio-input friendly). Requires: midiutil, numpy, scipy.

Quick start:
    from seedlib import Seed
    s = Seed(tempo=72, meter=(6, 8), title="Ballad")   # tempo = beats/min of the
    s.add_melody("Melody", [                            #   meter's natural pulse
        ("Bb3", 2), ("Db4", 1), ("Eb4", 2), ("F4", 1),  # (note, dur in meter units)
        ("F4", 3), ("Eb4", 3),
    ], timbre="voice", velocity=80)
    s.add_drone("Drone", ["Bb2", "F3"], bars=8, restrike_bars=4)
    s.add_pulse("FrameDrum", hits=[(0, 92), (3, 55)], bars=(4, 8))
    s.write_midi("seed.mid")
    s.render_wav("seed.wav")

Durations are in METER UNITS: the denominator note of the meter. In 6/8,
1 unit = one eighth note (6 per bar). In 4/4, 1 unit = one quarter (4 per bar).
Tempo is the perceived pulse: in compound meters (6/8, 9/8, 12/8) tempo is
dotted-quarter BPM; in simple meters it is the denominator-note BPM.
Rests: use ("r", dur).
"""

from __future__ import annotations
import numpy as np

NOTE_INDEX = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

MODES = {
    "ionian":     [0, 2, 4, 5, 7, 9, 11],  "major":      [0, 2, 4, 5, 7, 9, 11],
    "dorian":     [0, 2, 3, 5, 7, 9, 10],
    "phrygian":   [0, 1, 3, 5, 7, 8, 10],
    "lydian":     [0, 2, 4, 6, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "aeolian":    [0, 2, 3, 5, 7, 8, 10],  "minor":      [0, 2, 3, 5, 7, 8, 10],
    "locrian":    [0, 1, 3, 5, 6, 8, 10],
    "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
    "minor_pentatonic": [0, 3, 5, 7, 10],
    "major_pentatonic": [0, 2, 4, 7, 9],
}

# Comfortable sung ranges (approximate, MIDI numbers)
VOCAL_RANGES = {
    "soprano": (60, 81), "mezzo": (57, 77), "alto": (53, 74),
    "tenor": (48, 69), "baritone": (45, 65), "bass": (40, 62),
}

GM_PERC = {"kick": 35, "low_tom": 41, "floor_tom": 43, "snare": 38,
           "rim": 37, "clap": 39, "shaker": 70, "tambourine": 54,
           "low_conga": 64, "ride": 51}


def n2m(name) -> int:
    """'Bb3' / 'F#4' / 'C4' -> MIDI number. Ints pass through. C4 = 60."""
    if isinstance(name, int):
        return name
    s = name.strip()
    letter, rest = s[0].upper(), s[1:]
    acc = 0
    while rest and rest[0] in "#b":
        acc += 1 if rest[0] == "#" else -1
        rest = rest[1:]
    octave = int(rest) if rest else 4          # bare pitch class ("F", "Bb") -> octave 4
    return (octave + 1) * 12 + NOTE_INDEX[letter] + acc


def m2n(m: int) -> str:
    names = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
    return f"{names[m % 12]}{m // 12 - 1}"


def scale_pcs(root, mode: str) -> set:
    r = n2m(root) % 12
    return {(r + i) % 12 for i in MODES[mode]}


def check_in_mode(events, root, mode: str) -> list:
    """Return list of (note_name, ) offenders outside the mode — for sanity checks."""
    pcs = scale_pcs(root, mode)
    bad = []
    for ev in events:
        n = ev[0]
        if n == "r":
            continue
        if n2m(n) % 12 not in pcs:
            bad.append(m2n(n2m(n)))
    return bad


class Seed:
    def __init__(self, tempo: float, meter=(4, 4), title="Seed"):
        self.meter = meter
        self.title = title
        num, den = meter
        self.compound = den == 8 and num % 3 == 0
        # quarter-note BPM for MIDI tempo meta
        if self.compound:
            self.q_bpm = tempo * 1.5          # dotted-quarter pulse -> quarter
        else:
            self.q_bpm = tempo * den / 4.0     # denominator pulse -> quarter
        self.unit_beats = 4.0 / den            # one meter unit, in quarter beats
        self.bar_beats = num * self.unit_beats
        self.tracks = []                        # dicts: kind, name, events...
        self._end = 0.0                         # in quarter beats

    # ---------- authoring ----------
    def add_melody(self, name, events, timbre="voice", velocity=80,
                   channel=0, start_bar=0.0, humanize_vel=6):
        """events: list of (note_name_or_midi | 'r', dur_units[, velocity])."""
        t = start_bar * self.bar_beats
        out = []
        rng = np.random.default_rng(len(self.tracks) * 7 + 3)
        for ev in events:
            note, dur = ev[0], ev[1]
            durb = dur * self.unit_beats
            if note != "r":
                vel = ev[2] if len(ev) > 2 else int(
                    np.clip(velocity + rng.integers(-humanize_vel, humanize_vel + 1), 1, 127))
                out.append((t, n2m(note), durb, vel))
            t += durb
        self.tracks.append(dict(kind="melody", name=name, notes=out,
                                timbre=timbre, channel=channel))
        self._end = max(self._end, t)
        return self

    def add_drone(self, name, notes, bars, start_bar=0.0, restrike_bars=None,
                  timbre="pad", velocity=50, channel=1):
        """Sustained pitches (open fifths, pedals). restrike_bars re-attacks
        periodically so long notes survive DAW import and sound bowed."""
        seg = (restrike_bars or bars) * self.bar_beats
        t0, tend = start_bar * self.bar_beats, (start_bar + bars) * self.bar_beats
        out, t = [], t0
        while t < tend - 1e-6:
            d = min(seg, tend - t)
            for i, n in enumerate(notes):
                out.append((t, n2m(n), d, max(20, velocity - 8 * i)))
            t += seg
        self.tracks.append(dict(kind="drone", name=name, notes=out,
                                timbre=timbre, channel=channel))
        self._end = max(self._end, tend)
        return self

    def add_pulse(self, name, hits, bars, start_bar=None, gm=None):
        """Percussion loop. hits: list of (offset_in_units, velocity) per bar.
        bars: int count, or (start_bar, end_bar). gm: GM_PERC key or MIDI num
        (default low_tom)."""
        if isinstance(bars, tuple):
            b0, b1 = bars
        else:
            b0, b1 = (start_bar or 0), (start_bar or 0) + bars
        key = GM_PERC.get(gm, gm) if gm else GM_PERC["low_tom"]
        out = []
        for b in range(int(b0), int(b1)):
            for off, vel in hits:
                out.append((b * self.bar_beats + off * self.unit_beats,
                            key, 0.5 * self.unit_beats, vel))
        self.tracks.append(dict(kind="perc", name=name, notes=out,
                                timbre="thump", channel=9))
        self._end = max(self._end, b1 * self.bar_beats)
        return self

    @property
    def bars(self):
        return self._end / self.bar_beats

    # ---------- MIDI ----------
    def write_midi(self, path):
        from midiutil import MIDIFile
        mf = MIDIFile(len(self.tracks), deinterleave=False)
        mf.addTempo(0, 0, self.q_bpm)
        num, den = self.meter
        den_pow = {2: 1, 4: 2, 8: 3, 16: 4}[den]
        clocks = 36 if self.compound else 24     # metronome per dotted-q / q
        mf.addTimeSignature(0, 0, num, den_pow, clocks)
        for ti, tr in enumerate(self.tracks):
            mf.addTrackName(ti, 0, tr["name"])
            for t, note, dur, vel in tr["notes"]:
                mf.addNote(ti, tr["channel"], note, t, max(0.05, dur * 0.96), vel)
        with open(path, "wb") as f:
            mf.writeFile(f)
        return path

    # ---------- audio ----------
    def render_wav(self, path, sr=44100, gain=0.7, tail=1.5):
        """Dry, plain render — intentionally characterless so Suno reinterprets
        timbre but keeps pitch/contour/dynamics. No reverb by design."""
        from scipy.io import wavfile
        spq = 60.0 / self.q_bpm                          # seconds per quarter
        total = self._end * spq + tail
        buf = np.zeros(int(total * sr))
        for tr in self.tracks:
            synth = SYNTHS[tr["timbre"]]
            for t, note, dur, vel in tr["notes"]:
                sig = synth(440 * 2 ** ((note - 69) / 12), dur * spq, vel / 127, sr)
                i = int(t * spq * sr)
                j = min(i + len(sig), len(buf))
                buf[i:j] += sig[: j - i]
        peak = np.max(np.abs(buf)) or 1.0
        buf = buf / peak * gain
        wavfile.write(path, sr, (buf * 32767).astype(np.int16))
        return path


# ---------- timbres (deliberately plain) ----------
def _env(n, sr, a, r):
    e = np.ones(n)
    ai, ri = max(1, int(a * sr)), max(1, int(r * sr))
    ai, ri = min(ai, n), min(ri, n)
    e[:ai] = np.linspace(0, 1, ai)
    e[-ri:] *= np.linspace(1, 0, ri)
    return e


def voice(f, dur, amp, sr):
    """Hollow vibrato-less quasi-voice: fundamental + soft partials."""
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    w = (np.sin(2 * np.pi * f * t) + 0.28 * np.sin(4 * np.pi * f * t)
         + 0.12 * np.sin(6 * np.pi * f * t) + 0.05 * np.sin(8 * np.pi * f * t))
    return w * _env(n, sr, min(0.06, dur / 4), min(0.12, dur / 3)) * amp * 0.32


def pad(f, dur, amp, sr):
    """Detuned pair, slow swell — drone/bow substitute."""
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    w = np.zeros(n)
    for det in (-0.7, 0.0, 0.7):
        w += np.sin(2 * np.pi * (f + det) * t + det * 9)
    return w / 3 * _env(n, sr, min(0.4, dur / 3), min(0.5, dur / 3)) * amp * 0.55


def pluck(f, dur, amp, sr):
    """Decaying harmonics — guitar/harp-ish for arps and riffs."""
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    w = np.zeros(n)
    for k, g in [(1, 1.0), (2, 0.5), (3, 0.25), (4, 0.12)]:
        w += g * np.sin(2 * np.pi * k * f * t) * np.exp(-t * (2.5 + k))
    return w * _env(n, sr, 0.004, min(0.05, dur / 4)) * amp * 0.5


def sine(f, dur, amp, sr):
    n = int(dur * sr)
    t = np.linspace(0, dur, n, endpoint=False)
    return np.sin(2 * np.pi * f * t) * _env(n, sr, 0.01, min(0.08, dur / 3)) * amp * 0.4


def thump(f, dur, amp, sr):
    """Percussion body + click; pitch input ignored beyond register."""
    d = 0.28
    n = int(d * sr)
    t = np.linspace(0, d, n, endpoint=False)
    body = np.sin(2 * np.pi * 55 * t * np.exp(-t * 2)) * np.exp(-t * 18)
    click = np.random.default_rng(1).standard_normal(n) * np.exp(-t * 300) * 0.15
    return (body + click) * amp * 0.9


SYNTHS = {"voice": voice, "pad": pad, "pluck": pluck, "sine": sine, "thump": thump}
