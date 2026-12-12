# Winter road experiment

Opt-in experiment based on the existing Hanami road and world from Sakura Rally (MIT, pinned by `prepare.py`). This is not a new route or a published build. `install.py <prepared-project>` changes the copy's terrain, road, backdrop, foliage, lighting and seasonal particles to a winter palette. Do not run it on a release project. It leaves existing roads and car physics unchanged: the surface is not an ice simulation.

The GitHub workflow imports the isolated build, runs the existing analog bot on Hanami and captures one rendered image. This does not establish phone performance, player handling, race functionality, audio, full winter art coverage or visual quality. A separately designed full winter map remains future work. No binaries are uploaded by this workflow.
