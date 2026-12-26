# Fabrique musique.mp3 : « L'Entrée des gladiateurs » de Julius Fučík (1897, domaine public).
#   pip install numpy tinysoundfont    puis    python3 tools/musique.py <banque.sf2>
# Il faut aussi ffmpeg. Le fichier dure 76 mesures et finit sur un silence écrit dans la partition :
# le lecteur audio peut reboucler là sans coupure audible.
import re, subprocess, sys
from pathlib import Path
import numpy as np, tinysoundfont

CROCHE = 60 / 224 / 2
# une mesure = 8 croches ; note + octave + durée en croches (1 par défaut) ; "|" sépare les mesures
THEME = ("C6:2 B5:2 A#5 B5 A#5 A5 | G#5:2 G5:2 F#5:2 G5:2 | A5:2 G#5:2 G5 G#5 G5 F#5 | F5:2 E5:2 D#5:2 E5:2 |"
         "G5:2 D5 D5 C#5:2 D5:2 | G5:2 D5 D5 C#5:2 D5:2 | B4 C5 C#5 D5 D#5 E5 F5 F#5 | G5 G#5 A5 B5 A5:2 G5:2 |"
         "C6:2 B5:2 A#5 B5 A#5 A5 | G#5:2 G5:2 F#5:2 G5:2 | A5:2 G#5:2 G5 G#5 G5 F#5 | F5:2 E5:2 D#5:2 E5:2")
FIN1 = "D#5:2 D#5 D#5 F#5:2 B4:2 | G5 A5 G5 F#5 E5:4 | B5:2 B5 B5 B5:2 B5:2 | B5 B5 B5 B5 B5 B5 B5:2"
FIN2 = "D5:2 D5 D5 A5:2 D5:2 | D#5:2 D#5 D#5 A#5:2 D#5:2 | B5 D6 C#6 C6 B5:2 A5:2 | G5:2 R:6"
PONT = ("E5:6 E5 E5 | E5:6 E5 E5 | E5 D#5 D5 C#5 C5 B4 A#4 A4 | G#4 G4 F#4 F4 E4 D#4 D4 C#4 |"
        "F#5:6 F#5 F#5 | F#5:6 F#5 F#5 | F#5 F5 E5 D#5 D5 C#5 C5 B4 | A#4 A4 G#4 G4 F#4 F4 E4 D#4 |"
        "G5:6 G5 G5 | G5:6 G5 G5 | G4 A4 A#4 B4 C5 C#5 D5 D#5 | E5 F5 F#5 G5 G#5 A5 A#5 B5")
G, C, D, B, EM, EB = "G2 D2 G3 B3 D4", "C3 G2 G3 C4 E4", "D3 A2 F#3 C4 D4", "B2 F#2 F#3 A3 D#4", "E3 B2 G3 B3 E4", "D#3 A#2 G3 A#3 D#4"
# "-" : pas d'accompagnement, "!" : tutti à l'unisson
ACC = [G, G, C, C, G, G, D, D, G, G, C, C]
CHORDS = ACC + [B, EM, "!B2", "!B2"] + ACC + [D, EB, D, "."]
PONT_ACC = [C, C, "-", "-", D, D, "-", "-", G, G, "-", "-"]
CHORDS = CHORDS + PONT_ACC + CHORDS
bars = [m for s in (THEME, FIN1, THEME, FIN2, PONT, THEME, FIN1, THEME, FIN2) for m in s.split("|")]
assert len(bars) == len(CHORDS) == 76
BOUCLE = 76 * 8 * CROCHE

def midi(n):
    m = re.fullmatch(r"([A-G])(#?)(\d)", n)
    return 12 * (int(m[3]) + 1) + "C D EF G A B".index(m[1]) + (m[2] == "#")

ev = []
def note(ch, key, vel, t, d, legato=.85):
    ev.append((t * CROCHE, 1, ch, key, vel)); ev.append(((t + d * legato) * CROCHE, 0, ch, key, 0))

def morceau(t0):
    for i, (bar, ch) in enumerate(zip(bars, CHORDS)):
        t = t0 + i * 8
        pos = 0
        for tok in bar.split():
            n, _, d = tok.partition(":"); d = int(d or 1)
            if n != "R":
                k, v = midi(n), 112 if pos % 4 == 0 else 98
                leg = .6 if d == 2 else .92
                note(0, k, v, t + pos, d, leg); note(1, k + 12, v - 26, t + pos, d, leg); note(2, k - 12, v - 24, t + pos, d, leg)
            pos += d
        assert pos == 8, bar
        temps = range(0, 8, 2)
        if ch == ".":
            note(3, midi("G2"), 115, t, 2, .7); note(3, midi("D2"), 105, t + 4, 2, .7); note(3, midi("G2"), 115, t + 6, 2, .7)
        elif ch[0] == "!":
            for b in temps: note(3, midi(ch[1:]), 108, t + b, 2, .55)
        elif ch != "-":
            a, b, *acc = map(midi, ch.split())
            note(3, a, 116, t, 2, .7); note(3, b, 108, t + 4, 2, .7)
            for k in acc: note(4, k, 74, t + 2, 1); note(4, k, 74, t + 6, 1)
        # batterie
        for b in (0, 4): note(9, 36, 112, t + b, 1)
        for b in (2, 6): note(9, 38, 84, t + b, 1)
        if i % 4 == 3:
            for b in (3, 5, 7): note(9, 38, 60, t + b, 1)
        if (i if i < 44 else i - 44) % 8 == 0 or i in (36, 40, 44): note(9, 49, 92, t, 4)
morceau(0)

SR = 44100
s = tinysoundfont.Synth(samplerate=SR, gain=-8)
sf = s.sfload(sys.argv[1])
for ch, prog, vol, pan in ((0, 56, 118, 58), (1, 72, 78, 84), (2, 61, 82, 44), (3, 58, 122, 64), (4, 60, 104, 38)):
    s.program_select(ch, sf, 0, prog); s.control_change(ch, 7, vol); s.control_change(ch, 10, pan)
s.program_change(9, 0, True); s.control_change(9, 7, 100)
out, now, total = [], 0, int(BOUCLE * SR)
for t, on, ch, k, v in sorted(ev):
    n = int(t * SR)
    if n >= total: break
    if n > now: out.append(np.frombuffer(s.generate(n - now), np.float32).copy()); now = n
    s.noteon(ch, k, v) if on else s.noteoff(ch, k)
out.append(np.frombuffer(s.generate(total - now), np.float32).copy())
x = np.concatenate(out).reshape(-1, 2)
# petite salle : quelques échos courts
y = x.copy()
for d, g in ((.031, .22), (.047, .17), (.071, .12), (.103, .08)):
    n = int(d * SR); y[n:] += g * x[:-n, ::-1]
y = np.tanh(y / np.percentile(np.abs(y), 99.7) * .8) * .5
dst = Path(__file__).resolve().parent.parent / "musique.mp3"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-b:a", "80k", str(dst)], input=y.astype("<f4").tobytes(), check=True)
print(f"BOUCLE = {BOUCLE:.4f} s, {dst.stat().st_size // 1024} Ko")
