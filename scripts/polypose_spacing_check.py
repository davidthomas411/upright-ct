import csv, sys
import nibabel as nib, numpy as np
prep, out = sys.argv[1], sys.argv[2]
names = {int(r["label"]): r["name"] for r in csv.DictReader(open(prep + "/bodies.csv"))}
a = nib.load(prep + "/bodies.nii.gz"); b = nib.load(out + "/bodies_warped.nii.gz")
A = np.asarray(a.dataobj); B = np.asarray(b.dataobj)
print("shapes", A.shape, B.shape)
order = ["C7"] + ["T%d" % i for i in range(1, 13)] + ["L1", "L2"]
lab = {n.replace("vertebrae_", ""): k for k, n in names.items() if n.startswith("vertebrae_")}
def cen(V, k, aff):
    idx = np.argwhere(V == k)
    return None if len(idx) < 20 else (aff[:3, :3] @ idx.mean(0) + aff[:3, 3]), len(idx)
rows = []
for u, l in zip(order[:-1], order[1:]):
    ca, na = cen(A, lab[u], a.affine); cb, nb_ = cen(A, lab[l], a.affine)
    wa, nwa = cen(B, lab[u], b.affine); wb, nwb = cen(B, lab[l], b.affine)
    d0 = np.linalg.norm(ca - cb); d1 = np.linalg.norm(wa - wb)
    rows.append((u + "-" + l, d0, d1, d1 - d0, 100.0 * nwa / na))
    print("%-8s spacing before %5.1f mm  after %5.1f mm  change %+5.1f mm   upper vertebra volume after/before %3.0f%%" % rows[-1])
ch = np.array([r[3] for r in rows])
print("adjacent vertebra centroid spacing change: median |change| %.1f mm, max |change| %.1f mm, n=%d pairs" % (np.median(abs(ch)), abs(ch).max(), len(ch)))
with open(out + "/vertebra_spacing.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["pair", "spacing_before_mm", "spacing_after_mm", "change_mm", "upper_volume_after_percent"])
    for r in rows: w.writerow([r[0]] + [round(float(x), 2) for x in r[1:]])
