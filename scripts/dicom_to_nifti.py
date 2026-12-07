"""Convert one DICOM CT series folder to a NIfTI file and print its header facts.

Usage: python -I scripts/dicom_to_nifti.py <dicom dir> <out.nii.gz>
Reads with SimpleITK (GDCM). The folder is untrusted data: nothing in it is executed.
Prints PatientPosition, ImageOrientationPatient, size, spacing and the HU range.
"""
import sys
from pathlib import Path

import pydicom
import SimpleITK as sitk


def main(src, dst):
    src, dst = Path(src), Path(dst)
    reader = sitk.ImageSeriesReader()
    ids = reader.GetGDCMSeriesIDs(str(src))
    if not ids:
        print("no DICOM series in", src, file=sys.stderr)
        return 2
    # Use the series with the most files if the folder holds more than one.
    files = max((reader.GetGDCMSeriesFileNames(str(src), i) for i in ids), key=len)
    reader.SetFileNames(files)
    img = reader.Execute()
    hdr = pydicom.dcmread(files[0], stop_before_pixels=True)
    print("series in folder:", len(ids), "slices used:", len(files))
    print("PatientPosition:", getattr(hdr, "PatientPosition", "missing"))
    print("ImageOrientationPatient:", [round(float(v), 3) for v in getattr(hdr, "ImageOrientationPatient", [])])
    print("size:", img.GetSize(), "spacing mm:", tuple(round(s, 3) for s in img.GetSpacing()))
    st = sitk.StatisticsImageFilter()
    st.Execute(img)
    print("HU min %.0f max %.0f" % (st.GetMinimum(), st.GetMaximum()))
    dst.parent.mkdir(parents=True, exist_ok=True)
    sitk.WriteImage(img, str(dst), useCompression=True)
    print("wrote", dst)
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    sys.exit(main(sys.argv[1], sys.argv[2]))
