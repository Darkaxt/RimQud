# Durable local artifact storage

The E: Temp cleanup promoted retained RimQud inputs and experiments to
`E:/Artifacts/RimQud`:

* `references/qud-transplant-probe-pawns-20261019/donor/` contains the original
  donor inputs used by current authoring helpers. The accompanying original POC
  capture remains accessible beside `donor`.
* `references/native-extracts-20261020-21.zip` preserves native source extracts,
  masks and diagnostic reference packets.
* `runtimes/conversion/` contains the conversion Python dependencies, including
  `unity-libs` used by head selection.
* `experiments/` contains earlier probe packages, screenshots, run metadata and
  report ledgers. Each ZIP contains an exact per-file SHA-256 manifest.

`E:/Artifacts/catalog.json` maps the original paths to the retained files. The
ZIPs are historical evidence; extract a selected archive to a fresh explicitly
owned temporary run folder when reproducing an old experiment. Existing probe
scripts' output-root guards still apply. Current authoring helpers use directly
accessible preserved references rather than requiring archive extraction.

Historical prompts, packets, logs and ledgers retain their original paths as
provenance. Those recorded paths do not imply that the old Temp folders still
exist. Maintained source and reviewed published images stay in this repository;
model benchmark runtimes and outputs remain under `D:/Tools/RimQud/3d-benchmark-v1`.

The private preservation inventory and cleanup receipts are under
`D:/Maintenance/Temp/e-temp-20261025/`. Other projects' E: Temp contents are
outside this cleanup.
