"""Build compositions/captions.html from the measured voice phrases.

Phrase start/end times come from VAD + Whisper on the cleaned voice (voice clock);
the voice is placed at FILM_OFFSET in the film. Words inside a phrase are spread
by character count. Groups are 2-3 words (high-energy style)."""
import html, json, pathlib

FILM_OFFSET = 0.25
EMPH = {"hybrid", "‘curi’", "brek", "brek,", "brek.", "haba", "hilang.", "elektrik", "elektrik.", "bateri", "jem,", "motor",
        "rehat.", "laju,", "sekali.", "kurang", "bandar."}

# (start, end, [groups]) on the voice clock
PHRASES = [
    (0.16, 2.45, ["Korang tahu tak", "yang sebenarnya", "kereta hybrid ni"]),
    (2.50, 5.31, ["‘curi’ tenaga", "setiap kali", "kau tekan brek."]),
    (5.92, 7.85, ["Kalau kereta biasa,", "bila kita brek,"]),
    (8.20, 9.85, ["tenaga akan", "convert jadi haba"]),
    (10.00, 11.24, ["dan terus hilang."]),
    (11.35, 12.25, ["Kalau hybrid pula,"]),
    (12.60, 15.36, ["motor elektrik", "tukar tenaga tu", "jadi elektrik"]),
    (15.55, 17.05, ["dan simpan", "dalam bateri kereta."]),
    (17.70, 20.55, ["Jadi, masa", "jalan perlahan", "ataupun dalam jem,"]),
    (20.95, 22.65, ["kereta boleh guna", "motor elektrik."]),
    (22.85, 24.00, ["Enjin minyak rehat."]),
    (24.40, 25.05, ["Bila laju,"]),
    (25.40, 27.05, ["enjin dan motor", "kerja sekali."]),
    (27.45, 28.10, ["Hasil dia,"]),
    (28.45, 29.50, ["minyak kurang dibakar,"]),
    (29.60, 31.50, ["terutama waktu", "dalam bandar."]),
]

groups = []
for (s, e, gs) in PHRASES:
    words = [w for g in gs for w in g.split()]
    weights = [len(w) + 2 for w in words]
    tot = sum(weights)
    t = s
    wt = []
    for w, k in zip(words, weights):
        d = (e - s) * k / tot
        wt.append((w, t + FILM_OFFSET, t + d + FILM_OFFSET))
        t += d
    i = 0
    for g in gs:
        n = len(g.split())
        groups.append(wt[i:i + n])
        i += n

# group windows: open slightly before first word, close at next group's open (or +0.35 after last word)
out_groups = []
for gi, g in enumerate(groups):
    start = max(0.12, g[0][1] - 0.08)
    end = g[-1][2] + 0.3
    if gi + 1 < len(groups):
        nxt = max(0.12, groups[gi + 1][0][1] - 0.08)
        end = min(end, nxt) if nxt - g[-1][2] < 0.6 else end
    end = min(end, 31.86)
    out_groups.append((start, end, g))

markup, js = [], []
for gi, (start, end, g) in enumerate(out_groups):
    spans = []
    for wi, (w, ws, we) in enumerate(g):
        cls = "cw lime" if w.lower() in EMPH else "cw"
        spans.append(f'<span id="cw-{gi}-{wi}" class="{cls}">{html.escape(w)}</span>')
        js.append(f'  tl.fromTo("#cw-{gi}-{wi}", {{ opacity: 0, scale: 0.6, y: 18 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.16, ease: "back.out(2.6)" }}, {ws:.3f});')
    markup.append(f'      <div id="cg-{gi}" class="cg">{" ".join(spans)}</div>')
    js.append(f'  tl.set("#cg-{gi}", {{ opacity: 1, visibility: "visible" }}, {start:.3f});')
    js.append(f'  tl.to("#cg-{gi}", {{ opacity: 0, duration: 0.1, ease: "power2.in" }}, {end - 0.1:.3f});')
    js.append(f'  tl.set("#cg-{gi}", {{ opacity: 0, visibility: "hidden" }}, {end:.3f});')

doc = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    .cg {{ position: absolute; left: 110px; right: 110px; bottom: 690px; text-align: center; opacity: 0; visibility: hidden;
          color: #fff; font-weight: 900; font-style: italic; font-size: 70px; line-height: 1.12; overflow: visible;
          text-shadow: 0 6px 0 rgba(0,0,0,0.55), 0 0 22px rgba(0,0,0,0.6); }}
    .cw {{ display: inline-block; margin: 0 0.13em; }}
    .cw.lime {{ color: #d6f720; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(markup)}
  </div>
  <script>
  const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
  window.__timelines["captions"] = tl;
  </script>
</template>
"""
root = pathlib.Path(__file__).resolve().parent.parent
(root / "compositions" / "captions.html").write_text(doc)
json.dump([{"start": s, "end": e, "text": " ".join(w for w, _, _ in g)} for s, e, g in out_groups],
          open(root / "assets" / "captions.json", "w"), ensure_ascii=False, indent=1)
print(len(out_groups), "groups; last ends", round(out_groups[-1][1], 2))
