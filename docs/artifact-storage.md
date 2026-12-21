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

The losing-model installation cleanup on 2026-10-26 removed 94,088,086,112
logical bytes of environments, checkpoints and exclusive generated dependencies
from `D:/Tools/RimQud/3d-benchmark-v1`. TripoSG, ReconViaGen v0.5, TRELLIS.2 FP8,
shared dependencies and benchmark results remain there. Current availability is
recorded in its `installation-state.json`; original setup manifests are historical.

Pinned source snapshots for the retired models and their exclusive source
dependencies were preserved at
`E:/Artifacts/RimQud/reproduction/retired-model-sources-20261026/`.
Its manifest records every retained file hash and Git revision, including the
Hi3DGen NiRNE submodule. These snapshots contain source, not trained checkpoints
or virtual environments. Recreate the pinned environments and download the
recorded checkpoints before intentionally rerunning a retired model.
The cleanup receipts and preservation verification are under
`D:/Maintenance/RimQud/retire-models-20261026/`.

## Consolidated archive, 2026-12-21

`G:/Archives/RimQud/` now holds every superseded run. Each `.7z` has a
`.manifest.json` beside it with the source folder and a SHA-256 for every member;
all four were extracted in full and compared before the originals were removed.

| Archive | Contents | Former location |
| --- | --- | --- |
| `joppa-captures-20261019.7z` | 18 dated capture and failure runs from the first Joppa stages, including `gameplay-20261019` | `local/<run>-20261019/` |
| `pilot-superseded-equipment.7z` | mail fitting trials v1-v9, detailed body trials v2-v3, head fits v3-v4 | `local/limbless-pilot-v1/equipment/` |
| `pilot-superseded-native-runs.7z` | native runs v1-v3, head ink v1-v2, body tint regions v1 | `local/limbless-pilot-v1/` |
| `rendering-attempts-20261021.7z` | rendering attempts 04-07 and the staged runtime v2 | `D:/Temp/rimqud-current-*` |
| `stage1-authoring-20261022/` | final horn compositions and their recipes | `G:/Archives/RimQud-stage1-authoring-20261022` |

Kept in `local/` because current assets depend on them: head fits v2 and v5, mail
trial v10, both mail material sets, sternum fits v1, the detailed body trials v1
and v4, the anatomical trial v2 and native run v4. Evidence records and the older
trial scripts still name the former paths. To rerun one of those scripts, extract
the matching archive into its former location first.
