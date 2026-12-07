"""Download one TCIA series (DICOM zip) from the NBIA API and extract it.

Usage: python -I scripts/tcia_get_series.py <SeriesInstanceUID> <output dir>
The output dir must be new or empty. Files are extracted there only, by base name, so a path inside the
archive cannot write elsewhere. Downloaded data is untrusted: one new folder per download, and no code runs from it.
"""
import io
import os
import ssl
import sys
import time
import urllib.parse
import urllib.request
import zipfile

BASE = "https://services.cancerimagingarchive.net/nbia-api/services/v1/getImage"


def _context():
    bundle = os.path.expanduser("~/.ccr/ca-bundle.crt")  # present only in the cloud workspace
    return ssl.create_default_context(cafile=bundle) if os.path.exists(bundle) else ssl.create_default_context()


def main(uid, out):
    os.makedirs(out, exist_ok=True)
    if os.listdir(out):
        print("output dir not empty:", out, file=sys.stderr)
        sys.exit(2)
    url = BASE + "?" + urllib.parse.urlencode({"SeriesInstanceUID": uid})
    t0 = time.time()
    with urllib.request.urlopen(url, context=_context(), timeout=1800) as r:
        data = r.read()
    print("downloaded %.1f MB in %.1f s" % (len(data) / 1e6, time.time() - t0))
    zf = zipfile.ZipFile(io.BytesIO(data))
    for name in zf.namelist():
        base = os.path.basename(name)
        if not base:
            continue
        with open(os.path.join(out, base), "wb") as f:
            f.write(zf.read(name))
    print("files:", len(os.listdir(out)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
