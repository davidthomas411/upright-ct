"""Build the lab rig's atlas for one subject (anatomy/atlas_build.py build), importing the lab repo read-only.

Usage: python -I scripts/rig_build_atlas.py <lab repo> <subject dir> <mhr_rest npz with joints> <out prefix>
"""
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
repo, subject, rest, prefix = sys.argv[1:5]
sys.path.insert(0, repo)
sys.path.insert(0, str(Path(repo) / "tools"))
Path(prefix).parent.mkdir(parents=True, exist_ok=True)
from anatomy import atlas_build as ab

t0 = time.time()
ab.build(subject, rest, prefix)
print("atlas build: %.1f s" % (time.time() - t0))
