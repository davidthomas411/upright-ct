# Abstract draft (empty)

AAPM 2027, deadline January 26, planned submission January 22. Fourth version, 2026-12-07. David decided the abstract
rests on the chest data only (LIDC-IDRI: supine chest CT and chest radiographs of the same patient within 7 days).
No result for this draft exists yet. Every bracket is a number or statement still to be filled. Check the AAPM word limit
before submission.

## Working title

Warping supine diagnostic CT to the upright posture with a skeleton-driven model: a test against paired chest radiographs

## Purpose

Patients treated on an upright machine have an upright planning CT, but their diagnostic imaging was acquired supine.
Using that imaging for target definition requires mapping it into the upright posture. We measured how the chest differs
between a supine CT and upright radiographs of the same patient, and tested whether a skeleton-driven warp of the CT, in
which each bone moves rigidly and soft tissue is interpolated between bones, accounts for the difference.

## Methods

We used [N] patients from the public LIDC-IDRI collection who had a supine chest CT and posteroanterior and lateral chest
radiographs within 7 days. For each patient, posteroanterior and lateral radiographs were simulated from the supine CT by
perspective projection at the film geometry. The thoracic spine, ribs, lungs and diaphragm were outlined on the real and
simulated radiographs with the same method. The supine CT was then warped so that its thoracic spine matched the spine on
the lateral radiograph, and radiographs were simulated again from the warped CT. We compared real and simulated radiographs
before and after the warp for thoracic kyphosis angle, vertebral position along the spine, rib angle, lung height and
diaphragm dome position. Lung width served as a control.

## Results

Before the warp, thoracic kyphosis on the upright radiograph differed from the supine CT by a median of [x] degrees
(interquartile range [x] to [x]; [N] patients), and vertebral position differed by [x] mm. After the warp, the difference
in vertebral position was [x] mm, and the difference in rib angle changed from [x] to [x] degrees. The diaphragm domes were
[x] mm (right) and [x] mm (left) lower on the upright radiograph than on the supine CT, and [x] mm and [x] mm after the
warp. Lung width differed by [x] mm before and [x] mm after.

## Conclusion

[One sentence on how large the spine and rib difference between supine CT and upright radiograph is. One sentence on how
much of it the skeleton-driven warp removes. One sentence on what it does not move, expected to be the diaphragm, and that
the test is two-dimensional, in the chest, with upright posture inferred from the radiographic technique.]
