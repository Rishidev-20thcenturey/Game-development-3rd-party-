extends SceneTree
## Sakura Rally -> HANAMI DRIFT: footage for the vertical (9:16, 1080x1920) social reel.
## (Game-development-3rd-party, MIT)
##
## Run by .github/workflows/sakura-rally-reel.yml under Movie Maker (`--write-movie`, 30 fps,
## window override 1080x1920): every main-loop iteration is one frame of footage and advances the
## game by exactly 1/30 s, so the footage is smooth however slowly the CI machine renders. Built on
## store_reel.gd (the 16:9 store video's director): the same directed CineCamera cuts at measured
## lap progress, slow motion and the hay-bale swerve. The real game is driven in four takes
## (`only=hanami|momiji|race|liaison`), one CI job each; the cut job stitches them:
##
##   hanami  the title flyover (MENU, the logo shot), a whole-map high drone (custom Camera3D far
##           above the Hanami valley), then a Hanami time trial under directed cuts (the village
##           flyover, the Senbon-torii tunnel, the hay-bale hairpin in slow motion, the vermilion
##           bridge, the gravel esses drifting towards the camera).
##   momiji  a Momiji Valley time trial at golden hour: the intro swoop, the village, the great
##           torii, the stone bridge and a slow-motion drift through the gravel hairpin.
##   race    a Hanami race: window 0 rides the launch, then up to two mid-race windows are
##           filmed at clean close moments (rival ahead, cars upright): chase / alongside /
##           slow-motion front / drone. Our car runs a showoff autopilot at 0.80 (mid-pack); in
##           reel mode the rivals race with the calm upstream traffic rules under the keeper —
##           six bots racing on the road, none of them off it fighting.
##
##   liaison a director pass over the open liaison (Hanami's finish stop -> Momiji's grid): a
##           fast-forward to the Momiji time control, a slow aerial over the service park — the
##           parking lot with the parked rally cars, the TC board and the SS2 board — then the
##           car sweeping past it (summer, Natsu's leg: terraces, village, stone bridge).
##
## The player's car is driven by upstream's Autopilot (showoff): a plain RaceBot parked in 1st
## gear, which rolled the car and filmed nothing. Rivals are RaceDirector + RaceBotPlus as usual.
## Every AI car (ours and the rivals) drives under a track keeper (mobile/race/track_keeper.gd):
## soft ease inside the road, hard clamp at the edge — no AI car is ever in the grass.
## Stretches the edit never uses are fast-forwarded (no rendering, game time x FF_SCALE) and are
## skipped by the cut. No mid-wait car rescue: a track teleport in a timed mode returns the car to
## its last checkpoint with zero velocity, which starved the fast-forward of progress entirely.
##
## Cues (footage seconds) go to <footage>/cues.json; the cut reads them. The HUD stays hidden for
## the whole reel (a vertical social cut, not a gameplay capture).
##
## The fixed timestep of Movie Maker makes the waits below count footage time, not wall time.

const TrackKeeper := preload("res://mobile/race/track_keeper.gd")

const FF_SCALE := 8.0
const SLOWMO := 0.3
const CINE_FOV := 72.0 ## 9:16 is narrow horizontally: widen the lens past the 55-60 the shots pick
const MAP_DRONE_S := 10.0 ## the whole-map shot (the cut uses ~5 s of it)
## lower than the first pass (380-520 m read as too high from above the valley); still above
## the ~283 m ridge line at the valley edges, and the orbit is pulled inside it so the frame
## keeps the valley's detail instead of a postage-stamp map
const MAP_DRONE_ALT_MIN := 300.0
const MAP_DRONE_ALT_MAX := 400.0
const MAP_DRONE_FAR := 6000.0
const MAP_DRONE_FOV := 74.0
const MAP_DRONE_VIS := 1200.0 ## trees/buildings stop culling this far out for the drone
const RACE_WINDOWS := 3
const RACE_WINDOW_GAP_S := 20.0
const WAIT_WALL_MIN := 20.0
const BUDGET_MIN := 150.0

## Directed cuts: [lap progress (m), shot, side (+1 right), anchor lap progress or NAN, slow motion
## through the anchor]. Measured corners (the same ones the 16:9 take used).
const HANAMI_CUTS := [
	[30.0, "drone", 1.0, NAN, false], ## village / shrine flyover (prog 0..107)
	[200.0, "roadside", 1.0, 235.0, false], ## Senbon-torii tunnel (prog 200..300)
	[630.0, "roadside", -1.0, 680.8, true], ## tarmac hairpin through the hay bales
	[1660.0, "drone", 1.0, NAN, false], ## the vermilion bridge (prog 1709..1785)
	[2235.0, "roadside", 1.0, 2277.0, true], ## gravel hairpins (prog 1869..2551)
]
const MOMIJI_CUTS := [
	[0.0, "drone", 1.0, NAN, false], ## the village (prog 0..100)
	[330.0, "roadside", 1.0, 356.0, false], ## the great torii + stone lanterns
	[690.0, "drone", 1.0, NAN, false], ## the stone bridge (prog 732..790)
	[1010.0, "roadside", 1.0, 1074.0, true], ## gravel hairpin C06 (prog 1074)
]
## demo.gd's designed run wide into the round hay bales at Hanami's tarmac hairpin.
## Crest AT the bales (692), wide release past them (ends ~726) — the car stays 6-9 m out across the whole bale zone (690..705) instead of being released back onto the line exactly where the bales stand.
## Sharpened (was [692, 34, 4, 9]) and with a handbrake kick through the carve, so the rear steps
## out and the car is sideways at the bales — a real drift, not a wide-line sweep.
const HANAMI_SWERVE := [691.0, 24.0, 3.0, 11.0]
## Handbrake kick window (fractions of the swerve bump): step the rear out on turn-in, hold it
## through the apex, release as the car carves. Engages only below KICK_SPEED_MAX m/s so a fast
## approach never kicks (it falls back to the sharpened line alone).
const KICK_AT := -0.6
const KICK_RELEASE := 0.3
const KICK_SPEED_MAX := 30.0

var opts := {"footage": "/tmp/sakura_reel"}
var main: Node
var game: Node
var cues: Array[Dictionary] = []
var fps := 30.0
var reached: Dictionary = {}
var marked: Dictionary = {}
var _frame0 := 0
var _ff_on := false
var _slow_tw: Tween


func _initialize() -> void:
	TrackKeeper.reel_mode = true # every AI car in this footage drives under the keeper
	for arg in OS.get_cmdline_user_args():
		var kv := arg.split("=", true, 1)
		if kv.size() == 2:
			opts[kv[0]] = kv[1]
	DirAccess.make_dir_recursive_absolute(opts["footage"])
	fps = float(ProjectSettings.get_setting("editor/movie_writer/fps", 30))
	game = root.get_node("Game")
	game.set_setting("music_volume", 0.0) # the edit lays the music bed
	game.set_setting("quality", "high")
	game.set_setting("transmission", "auto")
	game.set(&"ai_drove", true) # no records, no race laps kept
	game.state_changed.connect(func(s: int, _o: int) -> void:
		reached[s] = int(reached.get(s, 0)) + 1
		_cue("%s_%d" % [str((game.State as Dictionary).find_key(s)).to_lower(), reached[s]]))
	_frame0 = Engine.get_process_frames()
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	_run.call_deferred()


func _run() -> void:
	await _until_state(&"MENU", 120.0)
	# the 16:9 ink thickness compensation for the taller 9:16 frame (the shader multiplies by
	# viewport height / 1080 itself; this keeps the lines from shouting at the phone aspect)
	main.post.ink_material.set_shader_parameter("thickness", 0.95)
	main.ui.set_ui_visible(false) # the whole reel is shot with the HUD hidden
	game.set_setting("fullscreen", false)
	game.set_setting("quality", "high")
	await _seconds(0.5)
	# the frame rate Movie Maker really records at
	var measured := roundf(1.0 / maxf(root.get_process_delta_time(), 1e-4))
	if absf(measured - fps) > 0.5:
		print("REEL footage runs at %.0f fps (setting said %.0f)" % [measured, fps])
		fps = measured
	match str(opts.get("only", "hanami")):
		"hanami":
			await _hanami()
		"momiji":
			await _momiji()
		"race":
			await _race()
		"liaison":
			await _liaison()
		_:
			printerr("REEL unknown only=%s (hanami|momiji|race|liaison)" % opts.get("only"))
	_finish()


func _finish() -> void:
	_ff(false)
	_cue("end")
	print("REEL done: %.1f s of footage, %d cues" % [_now(), cues.size()])
	game.request_quit()


# ---------------------------------------------------------------- the three takes

## Hanami Pass, in the order the edit uses it: the menu flyover (the logo shot), the whole-map
## drone, then a time trial with directed cuts at the curated landmarks.
func _hanami() -> void:
	# --- the title flyover: the menu car laps the Hanami loop on showoff autopilot
	await _seconds(1.0)
	_cue("flyover")
	await _seconds(14.0)
	_cue("flyover_end")
	# --- the whole-map drone: high above the valley, the car and the blossoms in one frame
	await _map_drone()
	# --- the Hanami time trial under directed cuts
	_mark()
	game.request_start("hanami", game.MODE_TIME_TRIAL)
	_ff(true)
	await _until_state(&"INTRO", 60.0)
	game.set(&"ai_drove", true)
	_cue("hanami_intro")
	_ff(false)
	await _seconds(1.2) # the intro swoop is not used by the cut; keep it brief
	_ff(true)
	await _until_state(&"COUNTDOWN", 60.0)
	var car := await _launch()
	# village / shrine: a slow orbit of the start (prog 0..107)
	_ff(true)
	await _until_progress(car, 5.0, "approach_village")
	_ff(false)
	_cine("drone", 1.0)
	_cue("hanami_shrine", car)
	await _seconds(7.0)
	# Senbon-torii tunnel: the car drives through the thousand gates (prog 200..300)
	_ff(true)
	await _until_progress(car, 170.0, "approach_torii")
	_ff(false)
	_cine_roadside(car, 1.0, 235.0)
	_cue("hanami_torii", car)
	await _seconds(6.5)
	# tarmac hairpin: the hay bales, sideways, in slow motion — the WHOLE pass from just before
	# the bales, not only the closest approach. Recording starts BEFORE the swerve engages so
	# the carve itself is what lands on tape (the old order recorded only the release, which is
	# how the pass was lost: the watchdog fast-forwarded a beached car past the bales).
	_ff(true)
	await _until_progress(car, 648.0, "approach_hay")
	_slowmo(SLOWMO, 0.4)
	_ff(false)
	_swerve(car, HANAMI_SWERVE)
	_cine_roadside(car, HANAMI_CUTS[2][2], HANAMI_CUTS[2][3])
	_cue("hanami_haybale", car)
	await _until_progress(car, 724.0, "hanami_haybale_pass")
	_cue("hanami_haybale_pass", car)
	_slowmo(1.0, 0.6)
	await _seconds(0.5)
	# the vermilion bridge from the air (prog 1709..1785) — car is held ~at the span's entry so
	# the crossing itself is what the drone records
	_ff(true)
	await _until_progress(car, 1700.0, "approach_bridge")
	_ff(false)
	_cine("drone", 1.0)
	_cue("hanami_bridge", car)
	await _seconds(7.0)
	# gravel hairpins: the drift towards the camera (prog 1869..2551)
	_ff(true)
	await _until_progress(car, 2235.0, "approach_gravel")
	_ff(false)
	_cine_roadside(car, 1.0, 2277.0)
	_cue("hanami_gravel", car)
	_watch_pass(car, "hanami_gravel", 2277.0, true)
	await _seconds(1.0)
	_cue("hanami_end", car)
	_ff(true)


## Momiji Valley at golden hour: the intro swoop, then directed cuts at the curated landmarks.
func _momiji() -> void:
	_ff(false)
	_mark()
	game.request_start("momiji", game.MODE_TIME_TRIAL)
	await _until_state(&"INTRO", 60.0)
	game.set(&"ai_drove", true)
	_cue("momiji_intro")
	await _seconds(6.5) # the golden-hour swoop, filmed whole
	_ff(true)
	await _until_state(&"COUNTDOWN", 60.0)
	var car := await _launch()
	# the village: the arch, the water well, the start grid (prog 0..100)
	_ff(true)
	await _until_progress(car, 0.0, "approach_village")
	_ff(false)
	_cine("drone", 1.0)
	_cue("momiji_village", car)
	await _seconds(6.0)
	# the great torii and the stone lanterns (prog 356)
	_ff(true)
	await _until_progress(car, 300.0, "approach_torii")
	_ff(false)
	_cine_roadside(car, 1.0, 356.0)
	_cue("momiji_torii", car)
	await _seconds(6.0)
	# the stone bridge, from the air (prog 732..790)
	_ff(true)
	await _until_progress(car, 690.0, "approach_bridge")
	_ff(false)
	_cine("drone", 1.0)
	_cue("momiji_bridge", car)
	await _seconds(6.5)
	# gravel hairpin C06: the slow-motion drift (prog 1074)
	_ff(true)
	await _until_progress(car, 1010.0, "approach_gravel")
	_ff(false)
	_cine_roadside(car, 1.0, 1074.0)
	_cue("momiji_gravel", car)
	_watch_pass(car, "momiji_gravel", 1074.0, true)
	await _seconds(1.0)
	_cue("momiji_end", car)
	_ff(true)


## A Hanami race: window 0 rides the launch unconditionally (off the grid every car is within
## metres of a rival, so the field bunches guaranteed wheel-to-wheel footage), windows 1+2 are
## fast-forwarded to a gap ahead and then gated on a clean close moment (rival ahead, all cars
## upright). Our car gets a showoff autopilot at 0.80 — mid-pack, between the pole car and the
## front car. In reel mode the rivals race with the calm upstream traffic rules (race_bot_plus
## delegates to RaceBot) under the track keeper, so the six bots race on the road: they do not
## fight each other off it.
func _race() -> void:
	_mark()
	game.request_start("hanami", game.MODE_RACE)
	await _until_state(&"INTRO", 60.0)
	game.set(&"ai_drove", true)
	_cue("race_intro")
	await _seconds(2.0)
	_ff(true)
	await _until_state(&"RACING", 90.0)
	var car: Car = game.player_car
	car.controlled_by_player = false
	car.always_automatic = true # the Hanami Drift mobile race integrates its own RACE logic
	_keep_on_road(car)
	_give_wheel(car, 0.80)
	_cue("race_wheel", car)
	# window 0 rides the launch: the field is metres apart off the grid, so this films
	# wheel-to-wheel racing without waiting for a moment that may never come
	await _until(func() -> bool: return float(main.race.elapsed) > 1.5 or not _racing(), 45.0)
	if _racing():
		await _race_window(car, "racemid0")
	else:
		print("REEL the race ended before window 0")
	for k in range(1, RACE_WINDOWS):
		if _over_budget():
			print("REEL over the %d min budget: stopping the race take" % int(BUDGET_MIN))
			break
		if not _racing():
			break
		var t0 := float(main.race.elapsed) + RACE_WINDOW_GAP_S
		await _until_rescue(car, func() -> bool:
			return not _racing() or (float(main.race.elapsed) > t0 and _race_moment(car)), 120.0, "racemid%d" % k)
		if not _racing():
			print("REEL the race ended before window %d" % k)
			break
		if not _race_moment(car):
			print("REEL no clean race moment for window %d" % k)
			continue
		await _race_window(car, "racemid%d" % k)
	_ff(false)
	_cue("race_end", car)


func _racing() -> bool:
	return main.race != null and int(game.state) == int(game.State.RACING)


## Our car at speed, a rival close ahead, and every car within sight upright.
func _race_moment(car: Car) -> bool:
	if not is_instance_valid(car) or main.race == null:
		return false
	if car.speed_kmh < 70.0 or _rival_ahead(car, 16.0) == null:
		return false
	return _all_upright(car, 90.0)


func _all_upright(car: Car, dist: float) -> bool:
	var cars: Array = [car]
	cars.append_array(main.rivals)
	for c: Variant in cars:
		if not is_instance_valid(c):
			continue
		var n := c as Node3D
		if n.global_position.distance_to(car.global_position) < dist and n.global_basis.y.dot(Vector3.UP) < 0.8:
			return false
	return true


## The open liaison (Hanami's finish stop -> Momiji's grid), summer, Natsu's leg. Fast-forward
## to the Momiji time control and film the service park — the parking lot the owner picked out in
## the screenshots: the parked rally cars, the tents, the TC board and the SS2 board — then the
## car sweeping past it, roadside. The park sits at s ≈ 1600-1665 (just before the final hairpin).
func _liaison() -> void:
	_mark()
	game.request_start("liaison", game.MODE_LIAISON)
	await _until_state(&"LIAISON", 60.0)
	game.set(&"ai_drove", true)
	_cue("liaison_start")
	var car: Car = game.player_car
	_keep_on_road(car)
	_give_wheel(car, 1.0)
	# the approach, unrendered, to just short of the time control
	_ff(true)
	await _until_progress(car, 1500.0, "liaison_approach")
	_ff(false)
	_cue("liaison_park_approach", car)
	# the service park from above — the parking lot place: parked rally cars (liveries 1-3),
	# the TC board, the SS2 "stage start" board, the tents, the flags. Stationary camera, slow
	# yaw sweep; the car is roadside now and sweeps past the lot mid-shot.
	await _park_drone()
	_cue("liaison_end", car)


## The service park, from the air: an orbit over the lot (TC board, parked cars, SS2 board).
## The park is a fixed place — the camera sweeps it, the car is not required (it laps through).
## Framed wide: the 9:16 frame is narrow, the three cars span ~28 m along the road.
func _park_drone() -> void:
	const CENTER := Vector3(1631.0, 40.0, 261.0)
	const RADIUS := 29.0
	const HEIGHT := 17.0
	const DUR := 6.5
	var cam := Camera3D.new()
	cam.name = "ParkingDrone"
	cam.fov = 60.0
	cam.near = 0.5
	cam.far = 4000.0
	main.add_child(cam)
	cam.make_current()
	_lift_visibility(main, 600.0)
	_cue("liaison_park")
	var t_elapsed := 0.0
	var a0 := 0.9
	var a1 := a0 + 1.7
	while t_elapsed < DUR:
		var d: float = root.get_process_delta_time() / maxf(Engine.time_scale, 0.001)
		t_elapsed += d
		var k := clampf(t_elapsed / DUR, 0.0, 1.0)
		var a := lerpf(a0, a1, smoothstep(0.0, 1.0, k))
		cam.global_position = CENTER + Vector3(cos(a) * RADIUS, HEIGHT, sin(a) * RADIUS)
		cam.look_at(CENTER + Vector3(0.0, -2.0, 0.0), Vector3.UP)
		await process_frame
	_cue("liaison_park_end")
	main.cine.stop()
	main.chase.make_current()
	cam.queue_free()


## One window of race shots (HUD hidden); a "<tag>_flip" cue marks a car rolling inside it.
func _race_window(car: Car, tag: String) -> void:
	_ff(false)
	main.ui.set_ui_visible(false)
	var track: Track = main.map.track
	_watch_flips(car, tag, int(15.0 * fps))
	_cue(tag + "_chase", car)
	await _seconds(2.4)
	var side := 1.0
	var rival := _rival_ahead(car, 30.0)
	if rival != null:
		# alongside on the side away from the rival, so it never blocks the shot
		var right := car.linear_velocity.normalized().cross(Vector3.UP)
		side = -1.0 if (rival.global_position - car.global_position).dot(right) > 0.0 else 1.0
	_cine("tracking", side)
	_cue(tag + "_tracking", car)
	await _seconds(3.2)
	_cine("front", -side)
	_slowmo(0.4, 0.3)
	_cue(tag + "_front", car)
	await _seconds(2.8)
	_slowmo(1.0, 0.4)
	await _seconds(0.4)
	_cine("drone", side)
	_cue(tag + "_drone", car)
	await _seconds(4.0)
	_cue(tag + "_end", car)
	main.cine.stop()
	main.chase.make_current()
	_ff(true)


func _watch_flips(car: Car, tag: String, frames: int) -> void:
	for i in frames:
		if not is_instance_valid(car):
			return
		if not _all_upright(car, 80.0):
			_cue(tag + "_flip", car)
			return
		await process_frame


## The hero car is AI-driven in every take: put it under the track keeper so it never leaves the
## tarmac (the rivals get one from the race director). Our car, any scene, always on the road.
func _keep_on_road(car: Car) -> void:
	if car.get_node_or_null(^"TrackKeeper") != null or main.map == null or main.map.track == null:
		return
	TrackKeeper.attach(car, main.map.track)


## Hands our car to upstream's autopilot (style with a small handicap): a plain RaceBot stayed
## in 1st gear. `speed_scale` 1.0 leapt to the lead and held it, so no rival ever came close.
func _give_wheel(car: Car, speed_scale: float = 1.0) -> void:
	car.controlled_by_player = false
	car.always_automatic = true
	var ap := Autopilot.new()
	ap.name = "Autopilot"
	ap.curve = main.map.track.to_curve()
	ap.style = &"showoff"
	ap.speed_scale = speed_scale
	car.add_child(ap)


## The nearest rival within `dist` metres in front of the car (along its direction of travel).
func _rival_ahead(car: Car, dist: float) -> Car:
	var best: Car = null
	var best_d := dist
	var fwd := car.linear_velocity
	for r: Variant in main.rivals:
		if not is_instance_valid(r):
			continue
		var to: Vector3 = (r as Car).global_position - car.global_position
		var d := to.length()
		if d < best_d and to.dot(fwd) > 0.0:
			best = r
			best_d = d
	return best


# ---------------------------------------------------------------- shots

## CineCamera cut with the lens opened up for the 9:16 frame.
func _cine(shot: String, side: float) -> void:
	var track: Track = main.map.track
	var car: Car = game.player_car
	main.cine.cut_to(car, track, shot, side, NAN)
	main.cine.fov = CINE_FOV
	main.ui.set_ui_visible(false)


## A roadside cut anchored at a measured corner (slow motion is applied separately).
func _cine_roadside(car: Car, side: float, anchor_progress: float) -> void:
	var track: Track = main.map.track
	main.cine.cut_to(car, track, "roadside", side, track.start_s + anchor_progress)
	main.cine.fov = 68.0 # tighter than the orbit shots: the anchor is the subject
	main.ui.set_ui_visible(false)


## Watches a slow-motion pass through `anchor` (footage progress in metres).
func _watch_pass(car: Car, tag: String, anchor: float, slow: bool) -> void:
	if slow:
		await _until_progress(car, anchor - 20.0, tag + "_approach")
		_slowmo(SLOWMO, 0.3)
		_cue(tag + "_slow", car)
	await _until_progress(car, anchor, tag + "_pass")
	_cue(tag + "_pass", car)
	if slow:
		await _until_progress(car, anchor + 22.0, tag + "_exit")
		_slowmo(1.0, 0.8)
		_cue(tag + "_fast", car)


## demo.gd's swerve: bends the autopilot's line out along a cosine bump while the car passes.
func _swerve(car: Car, s: Array) -> void:
	var track: Track = main.map.track
	var ap: Autopilot = car.get_node_or_null(^"Autopilot")
	if ap == null:
		return
	var peak: float = s[0]
	var half: float = s[1]
	var lead: float = s[2]
	var amount: float = s[3]
	await _until_progress(car, peak - half - lead, "swerve")
	var hint := -1
	var kicked := false
	var released := false
	while is_instance_valid(ap):
		hint = track.nearest(car.global_position, hint)
		var x := (track.progress_of(hint, car.global_position) + lead - peak) / half
		if x >= 1.0:
			break
		if not kicked and x > KICK_AT:
			if car.linear_velocity.length() < KICK_SPEED_MAX:
				Input.action_press(&"handbrake")
				kicked = true
				_cue("hanami_haybale_kick", car)
		if kicked and not released and x > KICK_RELEASE:
			Input.action_release(&"handbrake")
			released = true
		ap.lateral_offset = amount * 0.5 * (1.0 + cos(PI * clampf(x, -1.0, 1.0)))
		await physics_frame
	if not released:
		Input.action_release(&"handbrake")
	if is_instance_valid(ap):
		ap.lateral_offset = 0.0


## The whole-map shot: a custom high camera above the track's bounding box, slow yaw sweep, the
## blossoms and the valley in one frame. Trees and buildings stop culling for it.
func _map_drone() -> void:
	var track: Track = main.map.track
	var aabb := AABB()
	for i in track.count:
		var p := track.point(i)
		if i == 0:
			aabb = AABB(p, Vector3.ZERO)
		else:
			aabb = aabb.expand(p)
	var center := aabb.get_center()
	var span := maxf(aabb.size.x, aabb.size.z)
	var radius := clampf(span * 0.38, 250.0, 500.0)
	var alt := clampf(span * 0.62, MAP_DRONE_ALT_MIN, MAP_DRONE_ALT_MAX)
	_lift_visibility(main, MAP_DRONE_VIS)
	var cam := Camera3D.new()
	cam.name = "MapDrone"
	cam.fov = MAP_DRONE_FOV
	cam.near = 0.5
	cam.far = MAP_DRONE_FAR
	main.add_child(cam)
	cam.make_current()
	_cue("mapdrone")
	var a0 := 0.7
	var a1 := a0 + 0.9 # a wide, fast sweep: the frame must visibly travel, never linger
	var t := 0.0
	while t < MAP_DRONE_S:
		var d: float = root.get_process_delta_time() / maxf(Engine.time_scale, 0.001)
		t += d
		var a := lerpf(a0, a1, clampf(t / MAP_DRONE_S, 0.0, 1.0))
		cam.global_position = center + Vector3(cos(a) * radius, alt, sin(a) * radius)
		cam.look_at(center + Vector3(0.0, -25.0, 0.0), Vector3.UP)
		await process_frame
	_cue("mapdrone_end")
	main.cine.make_current()
	cam.queue_free()


## Raises the visibility range of every instanced tree / building in the subtree.
func _lift_visibility(node: Node, end_far: float) -> void:
	if node is GeometryInstance3D:
		var g := node as GeometryInstance3D
		g.visibility_range_end = maxf(g.visibility_range_end, end_far)
	for child in node.get_children():
		_lift_visibility(child, end_far)


func _slowmo(to: float, ramp: float) -> void:
	root.get_node("Sound").set_slowmo(to)
	if _slow_tw != null and _slow_tw.is_valid():
		_slow_tw.kill()
	_slow_tw = create_tween().set_ignore_time_scale(true)
	_slow_tw.tween_method(func(v: float) -> void: Engine.time_scale = v, Engine.time_scale, to, ramp)


## Fast-forward: no rendering, game time x FF_SCALE (the physics tick stays 1/120 s).
func _ff(on: bool) -> void:
	if on == _ff_on:
		return
	_ff_on = on
	if _slow_tw != null and _slow_tw.is_valid():
		_slow_tw.kill()
	root.get_node("Sound").set_slowmo(1.0)
	RenderingServer.render_loop_enabled = not on
	Engine.max_physics_steps_per_frame = 64 if on else 12
	Engine.time_scale = FF_SCALE if on else 1.0
	_cue("ff_on" if on else "ff_off")


# ---------------------------------------------------------------- waits (footage time)

func _now() -> float:
	return (Engine.get_process_frames() - _frame0) / fps


func _expired(frame0: int, ms0: int, timeout: float) -> bool:
	return Engine.get_process_frames() - frame0 > int(timeout * fps) \
			or Time.get_ticks_msec() - ms0 > int(WAIT_WALL_MIN * 60000.0)


func _over_budget() -> bool:
	return Time.get_ticks_msec() > int(BUDGET_MIN * 60000.0)


func _seconds(s: float) -> void:
	await create_timer(s, true, false, true).timeout


## Returns once the car reaches a lap progress (at once when the car is gone).
## No rescue: a fast-forward that teleports the car back to its last checkpoint zeroes its
## velocity and starves it of progress forever (the 2244-reset starvation this fixes).
func _until_progress(car: Car, progress: float, tag: String) -> void:
	var track: Track = main.map.track
	var hint := -1
	var start := Engine.get_process_frames()
	var ms0 := Time.get_ticks_msec()
	var p := 0.0
	while is_instance_valid(car):
		hint = track.nearest(car.global_position, hint)
		p = track.progress_of(hint, car.global_position)
		if p >= progress and p < progress + 250.0:
			return
		if _expired(start, ms0, 400.0):
			print("TIMEOUT waiting for progress %.0f (at %.0f)" % [progress, p])
			return
		await process_frame


## Waits until `cond` holds (footage time). No rescue: see _until_progress.
func _until_rescue(car: Car, cond: Callable, timeout: float, tag: String) -> void:
	var start := Engine.get_process_frames()
	var ms0 := Time.get_ticks_msec()
	while not cond.call():
		if _expired(start, ms0, timeout):
			print("TIMEOUT waiting for %s" % tag)
			return
		await process_frame


## Waits until `cond` holds, at most `timeout` seconds of footage (no rescue; the caller decides).
func _until(cond: Callable, timeout: float) -> void:
	var start := Engine.get_process_frames()
	var ms0 := Time.get_ticks_msec()
	while not cond.call():
		if _expired(start, ms0, timeout):
			print("TIMEOUT waiting for %s" % timeout)
			return
		await process_frame


func _mark() -> void:
	marked = reached.duplicate()


## Waits for the next entry into a state after the last _mark().
func _until_state(state_name: StringName, timeout: float) -> void:
	var s: int = game.State[state_name]
	var start := Engine.get_process_frames()
	var ms0 := Time.get_ticks_msec()
	while int(reached.get(s, 0)) <= int(marked.get(s, 0)):
		if _expired(start, ms0, timeout):
			print("TIMEOUT waiting for %s" % state_name)
			return
		await process_frame


# ---------------------------------------------------------------- cues and stills

func _cue(cue_name: String, car: Car = null) -> void:
	var t := _now()
	var cue := {"name": cue_name, "t": snappedf(t, 0.001)}
	if car != null and is_instance_valid(car) and main.map != null and main.map.track != null:
		var track: Track = main.map.track
		cue["progress"] = snappedf(track.progress_of(track.nearest(car.global_position), car.global_position), 0.1)
	cues.append(cue)
	print("CUE %8.3f %s" % [t, cue_name])
	# rewritten at every cue: a run stopped early still leaves the cues it reached
	var f := FileAccess.open("%s/cues.json" % opts["footage"], FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(cues, "  "))
		f.close()


## From COUNTDOWN: full throttle into GO, then upstream's showoff autopilot takes the car.
func _launch() -> Car:
	Input.action_press(&"throttle", 0.8)
	await _until_state(&"RACING", 30.0)
	Input.action_press(&"throttle", 1.0)
	await _seconds(1.0)
	Input.action_release(&"throttle")
	var car: Car = game.player_car
	car.controlled_by_player = false
	car.always_automatic = true
	_keep_on_road(car)
	var ap := Autopilot.new()
	ap.name = "Autopilot"
	ap.curve = main.map.track.to_curve()
	ap.style = &"showoff"
	car.add_child(ap)
	return car
