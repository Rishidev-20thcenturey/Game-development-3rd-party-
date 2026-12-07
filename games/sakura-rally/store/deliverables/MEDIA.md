# Store video — hosted as a Release asset, not committed to git

The final 20 s looping store video `hanami_drift_store_20s.mp4` is ~54 MB, so it is
hosted as a GitHub Release asset instead of being committed to the repo (this keeps
the workspace snapshot small and avoids re-uploading the same large file on every
store run).

Download:
https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/releases/download/hanami-drift-media/hanami_drift_store_20s.mp4

Regenerate it with the store pipeline (a `[store-…]` commit). The cut step
(`store_cut.py`) writes `hanami_drift_store_20s.mp4` into its temporary output dir,
and the workflow uploads that file to the `hanami-drift-media` release rather than
committing it. The small previews and screenshots in this folder (`screenshots/`,
`sheet.jpg`, `footage_index/`, `cues.json`, `*.log`) stay in git.
