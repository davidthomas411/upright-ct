"""Build site/index.html from the like-for-like comparison (scripts/compare_build.py).

  python -I scripts/site_page.py <compare dir> <site dir>
"""
import datetime
import html
import json
import shutil
import sys
from pathlib import Path

import numpy as np

comp, site = Path(sys.argv[1]), Path(sys.argv[2])
media = site / "media"
media.mkdir(parents=True, exist_ok=True)
for old in media.glob("*"):
    old.unlink()
FAMS = ["thoracic vertebrae", "ribs", "lungs", "heart", "liver"]
pats = []
for d in sorted(comp.iterdir()):
    if (d / "compare.gif").exists() and (d / "summary.json").exists():
        shutil.copyfile(d / "compare.gif", media / (d.name + ".gif"))
        pats.append(json.loads((d / "summary.json").read_text()))
n = len(pats)


def cell(vals):
    return "%.1f (%.1f to %.1f)" % (np.median(vals), min(vals), max(vals)) if vals else "n/a"


rows = []
for f in FAMS:
    b = [p["families"][f]["distance_mm_before"] for p in pats if f in p["families"]]
    a = [p["families"][f]["distance_mm_after"] for p in pats if f in p["families"]]
    s = [p["families"][f]["distance_mm_spine"] for p in pats if f in p["families"]]
    h = [p["families"][f]["distance_mm_heldout"] for p in pats if f in p["families"]]
    better = sum(a_ < b_ for a_, b_ in zip(a, b))
    rows.append("<tr><th scope='row'>%s</th><td>%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%d of %d</td></tr>" % (
        f, len(b), cell(b), cell(s), cell(a), cell(h), better, len(b)))
table = ("<table><thead><tr><th>Structure</th><th>Patients</th><th>Before, mm</th><th>After posture only, mm</th><th>After posture and breathing, mm</th><th>Same, held-out view, mm</th><th>Patients closer after</th></tr></thead>"
         "<tbody>%s</tbody></table>" % "".join(rows))

cards = []
for p in pats:
    pid = p["patient"]
    nums = ", ".join("%s %.0f to %.0f mm" % (f, p["families"][f]["distance_mm_before"], p["families"][f]["distance_mm_after"])
                     for f in FAMS if f in p["families"])
    cards.append('<article class="clip"><img loading="lazy" src="media/%s.gif" alt="%s: real CT, generated film, real film, '
                 'deformation, generated CT"><div class="bar"><h3>%s</h3><p>Outline distance, real film against generated film, '
                 'before to after: %s.</p></div></article>' % (pid, pid, html.escape(pid), nums))

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Supine CT to upright: checked against the patient's real films</title>
<style>
:root { --bg: #f3f5f7; --surface: #ffffff; --ink: #14202b; --muted: #55646f; --line: #d5dce2; --accent: #b45309;
  --screen: #05090d; --display: "Space Grotesk", "Segoe UI", system-ui, sans-serif; --body: "Inter", "Segoe UI", system-ui, sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, Consolas, monospace; }
@media (prefers-color-scheme: dark) { :root { --bg: #0c1218; --surface: #131b23; --ink: #e5ecf2; --muted: #93a3b0;
  --line: #24313d; --accent: #f0a53d; color-scheme: dark; } }
* { box-sizing: border-box; }
body { background: var(--bg); color: var(--ink); font-family: var(--body); font-size: 15px; line-height: 1.55; padding: 28px 16px 56px; margin: 0; }
.wrap { max-width: 1180px; margin: 0 auto; display: flex; flex-direction: column; gap: 26px; }
h1, h2, h3 { font-family: var(--display); margin: 0; letter-spacing: -0.01em; }
h1 { font-size: clamp(26px, 4vw, 40px); line-height: 1.1; } h2 { font-size: 20px; }
p { margin: 8px 0 0; max-width: 78ch; } .muted { color: var(--muted); }
.eyebrow { font-family: var(--mono); font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); margin-bottom: 10px; }
.steps { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; }
.steps div { background: var(--surface); border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px; font-size: 14px; color: var(--muted); }
.steps b { display: block; color: var(--ink); font-family: var(--display); margin: 4px 0 2px; }
.tag { display: inline-block; font-family: var(--mono); font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 3px; color: #14181c; }
.real { background: #e6ebf0; border: 1px solid #b9c4cd; } .gen { background: #ffb03c; }
.sw { display: inline-block; width: 22px; height: 0; border-top: 3px solid; vertical-align: middle; margin-right: 6px; }
table { border-collapse: collapse; background: var(--surface); border: 1px solid var(--line); border-radius: 6px; font-size: 14px; }
th, td { padding: 7px 14px; border-bottom: 1px solid var(--line); text-align: left; } td { font-variant-numeric: tabular-nums; }
.tw { overflow-x: auto; }
.clip { background: var(--screen); border: 1px solid var(--line); border-radius: 6px; overflow: hidden; color: #dfe7ee; }
.clip img { display: block; width: 100%; height: auto; }
.clip .bar { padding: 10px 14px 12px; } .clip h3 { font-size: 16px; } .clip p { color: #9fb0bd; font-size: 13px; margin: 2px 0 0; max-width: none; }
.cards { display: flex; flex-direction: column; gap: 18px; }
.box { background: var(--surface); border: 1px solid var(--line); border-radius: 6px; padding: 16px 18px; }
.box ul { margin: 10px 0 0; padding-left: 18px; display: flex; flex-direction: column; gap: 6px; max-width: 90ch; }
footer { color: var(--muted); font-size: 13px; max-width: 90ch; }
</style></head><body><div class="wrap">
<header><div class="eyebrow">Thomas lab, work in progress</div>
<h1>Supine CT to upright, checked against the patient's real films</h1>
<p class="muted">A patient planned for upright treatment has older scans taken lying down. We deform the supine CT toward the
upright posture and check the result against something real: the same patient's upright chest films.</p></header>

<section><h2>How to read every picture</h2>
<p><span class="tag real">REAL</span> comes from the patient: the supine CT and the upright films.
<span class="tag gen">GENERATED</span> is computed by us: a film calculated from a CT, or a deformed CT.</p>
<p><span class="sw" style="border-color:#8a949c"></span>White outline: an organ found on the <b>real</b> film.<br>
<span class="sw" style="border-color:#3caaff"></span>Blue outline: the same organ on the film <b>generated</b> from the CT <b>before</b> deformation.<br>
<span class="sw" style="border-color:#ff961e"></span>Orange outline: the same organ on the film <b>generated</b> from the CT <b>after</b> deformation.</p>
<p class="muted">All three outlines are drawn by the same tool (FleXray), run on the real film and on the generated films in the same way.
If the deformation is right, orange lies on white.</p></section>

<section class="steps" aria-label="The five steps of each animation">
<div><span class="tag real">REAL</span><b>1. CT, supine</b>The patient's CT with its organs.</div>
<div><span class="tag gen">GENERATED</span><b>2. Film, before</b>A film calculated from that CT, from where the real film's camera stood.</div>
<div><span class="tag real">REAL</span><b>3. Film, upright</b>The patient's real film. White against blue is the change from supine to upright.</div>
<div><span class="tag gen">GENERATED</span><b>4. Deformation</b>The CT is deformed. Orange should move from blue onto white.</div>
<div><span class="tag gen">GENERATED</span><b>5. CT, upright</b>The output: a CT in the posture of the real films.</div>
</section>

<section><h2>Result so far: __N__ patients, spine curvature and breathing</h2>
<p>Mean distance between the outline on the real film and the outline on the generated film, in mm on the detector.
Median over patients (range). Each patient's value is the median over that group's outlines on the frontal and side film.</p>
<div class="tw">__TABLE__</div>
<p class="muted">Posture: six spine numbers fitted to image similarity. Breathing: three numbers (diaphragm descent, chest
expansion front to back and side to side) fitted to the organ outlines on the real films. Because breathing is fitted to
the same outlines it is scored on, the held-out column repeats the score with breathing fitted on the other film only
(frontal fitted, side scored, and the reverse). Arm position and breast position are not yet in the deformation.</p>
<p><b>Reading.</b> With breathing fitted on both films, heart, lung and liver outlines move closer in most patients, by 1 to 2 mm in the median.
In the held-out view they do not: the distance is larger than before any deformation. So this breathing fit does not yet
carry from one film to the other, and the gain in the fitted column cannot be claimed as a result. Bones are unchanged throughout.</p></section>

<h2>Patients</h2>
<section class="cards">
__CARDS__
</section>

<section class="box"><h2>Limits</h2><ul>
<li>__N__ patients from LIDC-IDRI, drawn at random from 63 whose two films have a recorded pixel size and equal image size (193 have a frontal and a side film).</li>
<li>The posture on the films is not recorded. A 1.8 m source distance and a frontal plus side pair fit a chest stand, standing or seated; that is an inference.</li>
<li>The outlines are model outputs (FleXray), not measurements. Using the same tool on both films removes much of its bias but not all: the generated films are blurrier than real ones (computed from a 3 mm CT grid), which can shift an outline. FleXray's authors have not evaluated side chest films.</li>
<li>Distances are on the detector, not in the patient, and include any error in the fitted camera position.</li>
<li>The generated films contain no arms: the lab's warp removes them from the CT.</li>
<li>The CT organs in steps 1 and 5 are from TotalSegmentator and are moved by the same deformation as the CT.</li>
<li>The deformation is the lab's skeleton rig (bones rigid, soft tissue interpolated) with six spine numbers fitted to the films by image similarity, followed by a three-number breathing field. The breathing field scales ribs by a few percent instead of rotating them rigidly, and moves the lung bases as one sheet.</li>
<li>Research output. Not for clinical use.</li></ul>
<p class="muted">CT and films: LIDC-IDRI (TCIA), CC BY 3.0. CT organs: TotalSegmentator. Film organs: FleXray (weights CC BY-NC 4.0).
Body model: MHR. Film calculation: DiffDRR. Rig and warp: 3d-mesh-demo-webcam.</p></section>
<footer>Built on __DATE__ from the study's own outputs. Code: <a href="https://github.com/davidthomas411/upright-ct">davidthomas411/upright-ct</a>.</footer>
</div></body></html>
"""
(site / "index.html").write_text(PAGE.replace("__N__", str(n)).replace("__TABLE__", table).replace("__CARDS__", "\n".join(cards))
                                 .replace("__DATE__", datetime.date.today().isoformat()), encoding="utf-8")
print("wrote", site / "index.html", "patients:", n)


