# Komorebi SUV — experimental prototype

A fictional compact crossover created for Hanami Drift, inspired by the general
idea of everyday SUVs. It has no real-world vehicle badge or name. This is an
early procedural model, not a finished or approved release; resemblance and
third-party design/trademark risks still need review.

The experiment is opt-in. It does not change the live game's existing builds:
first prepare a clean upstream project with `prepare.py`, then run
`python3 games/sakura-rally/suv/install.py <prepared-project>`. This adds a third
garage entry and an experimental SUV scene using a custom collision hull and preliminary
suspension/mass values. The drivetrain and wheel geometry derive from Sakura;
the handling and performance bars are provisional and need real playtesting. The
existing two cars and their tuning are untouched.

Regenerate the GLB with `python3 build_suv.py` (requires numpy and trimesh).
`hanami_suv.glb` includes the `Body` and four wheel pivot nodes expected by the
game and a `Paint` material for livery changes. `suv_probe.gd` checks selection, model load, pivots, livery, lights and
straight-line acceleration in Godot. These checks are not a phone gameplay test.
