"""Build assets/audio/mix.wav: cleaned voice + extended music bed (ducked) + SFX.

Stems expected in assets/audio/: voice_clean.wav, music.wav (ElevenLabs, 105 BPM),
whoosh1/whoosh2/zap/pop/riser/brake/sizzle/charge .wav (ElevenLabs SFX)."""
import pathlib, subprocess

A = pathlib.Path(__file__).resolve().parent.parent / "assets" / "audio"
DUR = 43.0
VOICE_AT = 0.25
BAR = 60 / 105 * 4  # 2.2857 s

# (file, film_time_of_clip_start, gain_db, rate) — times put each sound's peak one frame after its picture
SFX = [
    ("pop", 0.00, -4, 1.0),       # hook line slams in
    ("pop", 2.72, -5, 1.12),      # 'curi' sticker
    ("pop", 4.26, -9, 0.9),       # pedal + battery
    ("brake", 4.25, -2, 1.0),     # tekan brek (squeal hits ~4.88)
    ("zap", 4.86, -6, 1.0),       # bolt to battery
    ("whoosh2", 5.88, -5, 1.0),   # cut -> biasa
    ("brake", 7.18, -3, 0.95),    # biasa brake
    ("sizzle", 8.0, 12, 1.0),     # discs heat up
    ("pop", 9.55, -6, 1.06),      # PANAS
    ("riser", 10.43, -10, 1.0),   # HILANG stamp (hit at 0.42)
    ("whoosh1", 11.30, 6, 1.0),   # cut -> hybrid
    ("pop", 11.66, -8, 1.15),     # wheel
    ("zap", 12.73, -6, 1.1),      # motor
    ("pop", 14.46, -8, 0.95),     # battery
    ("charge", 15.75, 26, 1.0),   # simpan dalam bateri
    ("pop", 16.46, -7, 1.2),      # compare chips
    ("whoosh2", 17.37, -6, 1.06), # cut -> jem
    ("pop", 18.86, -6, 1.0),      # speed sticker
    ("zap", 21.22, -7, 0.92),     # EV mode
    ("pop", 23.06, -6, 0.9),      # engine
    ("pop", 23.66, -10, 1.3),     # zzz
    ("whoosh1", 24.30, 6, 0.94),  # cut -> laju
    ("zap", 26.56, -5, 1.05),     # kerja sekali POWER
    ("pop", 28.76, -6, 1.1),      # bars
    ("whoosh1", 29.72, 4, 1.08),  # skyline
    ("pop", 31.06, -5, 1.0),      # JIMAT
    ("riser", 32.98, -1, 1.0),    # PANDAI impact (hit at 0.42 -> 33.40)
    ("whoosh2", 35.07, -5, 0.94), # cut -> outro
    ("pop", 35.62, -5, 1.0),      # team hybrid
    ("pop", 35.92, -5, 0.88),     # team petrol
    ("whoosh1", 38.95, 6, 1.0),   # logo
    ("zap", 39.10, -8, 1.2),      # logo spark
    ("pop", 40.56, -5, 1.1),      # follow
]

inputs = ["-i", str(A / "voice_clean.wav"), "-i", str(A / "music.wav")]
names = sorted({s[0] for s in SFX})
for n in names:
    inputs += ["-i", str(A / f"{n}.wav")]
idx = {n: i + 2 for i, n in enumerate(names)}

f = []
# voice placed at VOICE_AT
f.append(f"[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,adelay={int(VOICE_AT*1000)}:all=1,apad,atrim=0:{DUR},asplit=2[v][vsc]")
# music: extend by 2 bars at a bar line (bar 9 -> back to bar 7), then gain envelope (louder in the outro)
cut = 9 * BAR
back = 7 * BAR
f.append(f"[1:a]asplit=2[m1][m2]")
f.append(f"[m1]atrim=0:{cut:.4f},asetpts=PTS-STARTPTS[ma]")
f.append(f"[m2]atrim={back:.4f},asetpts=PTS-STARTPTS[mb]")
f.append(f"[ma][mb]acrossfade=d=0.03:c1=tri:c2=tri,atrim=0:{DUR},"
         f"volume='if(lt(t,34.9),0.33,0.33+(0.85-0.33)*min(1,(t-34.9)/0.6))':eval=frame,"
         f"afade=t=out:st={DUR-1.6}:d=1.6[mus]")
f.append(f"[mus][vsc]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=320:makeup=1[duck]")
labels = []
for k, (n, t, g, r) in enumerate(SFX):
    rate = f"asetrate={int(48000*r)},aresample=48000," if r != 1.0 else ""
    f.append(f"[{idx[n]}:a]{rate}aformat=channel_layouts=stereo,volume={g}dB,adelay={int(t*1000)}:all=1[s{k}]")
    labels.append(f"[s{k}]")
# split shared inputs: ffmpeg needs one consumer per input pad, so use asplit per file
uses = {}
for k, (n, *_r) in enumerate(SFX):
    uses.setdefault(n, []).append(k)
fixed = []
for n, ks in uses.items():
    outs = "".join(f"[{n}{j}]" for j in range(len(ks)))
    fixed.append(f"[{idx[n]}:a]asplit={len(ks)}{outs}")
f2 = []
for line in f:
    f2.append(line)
f = f2
for n, ks in uses.items():
    for j, k in enumerate(ks):
        f = [l.replace(f"[{idx[n]}:a]", f"[{n}{j}]", 1) if l.endswith(f"[s{k}]") else l for l in f]
f = fixed + f
f.append(f"[sfxin]")  # placeholder removed below
f.pop()
f.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{DUR}[sfx]")
f.append(f"[v][duck][sfx]amix=inputs=3:normalize=0:weights=1 1 0.9,"
         f"loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000,atrim=0:{DUR}[out]")

cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[out]",
       "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(A / "mix.wav")]
subprocess.run(cmd, check=True)
print("wrote", A / "mix.wav")
