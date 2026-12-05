extends SceneTree
## Sakura Rally: footage for the store video and raw screenshots (Game-development-3rd-party, MIT).
##
## Run by .github/workflows/sakura-rally-store.yml under Movie Maker (`--write-movie`, 30 fps):
## every main-loop iteration is one frame of footage and advances the game by exactly 1/30 s,
## so the footage is smooth however slowly the CI machine renders. Built on upstream's
## tools/video/demo.gd (MIT, Summer Engine): the same directed cinematic cuts (CineCamera shots
## at measured lap progress), the same slow motion and hay-bale swerve, plus a real race with
## the six rivals. The real game is driven: the title flyover, the Time Attack page, a Hanami
## race (an AI driver in the player's car, racing the rivals; HUD and touch controls), then
## Momiji and Hanami time trials with upstream's showoff autopilot.
##
## Stretches the edit never uses are fast-forwarded: rendering off and game time x FF_SCALE.
## Movie Maker still writes a frame per iteration (the last picture again); the cut skips them.
## Cues (footage seconds) go to <footage>/cues.json; stills=<dir> saves a JPEG at each still cue.
##
## The fixed timestep of Movie Maker makes the waits below count footage time, not wall time.

const FF_SCALE := 8.0
const SLOWMO := 0.3
## The player's AI driver in the race: a little faster than the quickest rival (0.88).
const RACE_PACE := 0.95
const RACE_HOLD_S := 5.0 # our car waits on the grid this long after GO
const RACE_WINDOWS := 3
const RACE_WINDOW_GAP_S := 20.0
## Real-time limits: software rendering takes seconds per frame, so a wait counted only in
## footage time could stall the run for hours (a stuck car). No wait outlasts WAIT_WALL_MIN
## minutes, and a drive is skipped once the whole run passes BUDGET_MIN minutes.
const WAIT_WALL_MIN := 20.0
const BUDGET_MIN := 200.0

## Directed cuts: [lap progress (m), shot, side (+1 right), anchor lap progress or NAN, slow
## motion through the anchor]. From demo.gd's CUTS (measured corners; the roadside camera sits
## on the inside of a bend).
const MOMIJI_CUTS := [
	[120.0, "drone", 1.0, NAN, false],
	[840.0, "tracking", 1.0, NAN, false], # onto gravel
	[990.0, "roadside", 1.0, 1087.9, true], # gravel hairpin, right-hander
]
const HANAMI_CUTS := [
	[560.0, "roadside", -1.0, 680.8, false], # tarmac left-hander, through the hay bales
	[720.0, "drone", 1.0, NAN, false],
	[2290.0, "roadside", 1.0, 2380.9, true], # gravel esses, right-hander
]
## demo.gd's designed run wide into the round hay bales at Hanami's tarmac hairpin.
const HANAMI_SWERVE := [672.0, 30.0, 4.0, 6.5]

var opts := {"footage": "/tmp/sakura_store"}
var main: Node
var game: Node
var mobile: Node
var reached: Dictionary = {}
var marked: Dictionary = {}
var cues: Array[Dictionary] = []
var fps := 30.0
var want_touch := false
var _frame0 := 0
var _ff_on := false
var _touch: TouchEnforcer
var _slow_tw: Tween


## Keeps the touch controls hidden in cinematic shots and shown in the chase-camera race.
class TouchEnforcer extends Node:
	var reel: Variant

	func _init() -> void:
		process_mode = Node.PROCESS_MODE_ALWAYS
		process_priority = 1 << 30

	func _process(_delta: float) -> void:
		var m: Node = reel.mobile
		if m == null:
			return
		var controls: Variant = m.get(&"controls")
		if controls == null:
			return
		var pad: Variant = controls.get(&"_pad")
		if pad is CanvasItem:
			(pad as CanvasItem).visible = bool(reel.want_touch) and bool(controls.get(&"active"))


func _initialize() -> void:
	for arg in OS.get_cmdline_user_args():
		var kv := arg.split("=", true, 1)
		if kv.size() == 2:
			opts[kv[0]] = kv[1]
	DirAccess.make_dir_recursive_absolute(opts["footage"])
	if opts.has("stills"):
		DirAccess.make_dir_recursive_absolute(opts["stills"])
	fps = float(ProjectSettings.get_setting("editor/movie_writer/fps", 30))
	game = root.get_node("Game")
	mobile = root.get_node_or_null("Mobile")
	game.set_setting("music_volume", 0.0) # the edit lays one continuous music bed
	game.set_setting("quality", "high")
	game.set(&"ai_drove", true) # no records, no race laps kept
	game.state_changed.connect(func(s: int, _o: int) -> void:
		reached[s] = int(reached.get(s, 0)) + 1
		_cue("%s_%d" % [str((game.State as Dictionary).find_key(s)).to_lower(), reached[s]]))
	root.close_requested.connect(func() -> void: print("WINDOW close requested at %.2f s" % _now()))
	_frame0 = Engine.get_process_frames()
	_touch = TouchEnforcer.new()
	_touch.reel = self
	root.add_child(_touch)
	main = load("res://scenes/main.tscn").instantiate()
	root.add_child(main)
	_run.call_deferred()


func _run() -> void:
	await _until_state(&"MENU", 120.0)
	if str(opts.get("only", "")) != "race":
		main.ui.set_ui_visible(false)
	# the Mobile layer picks phone defaults (Low, fullscreen) on a first launch: film on High,
	# the game's top setting (what the stills and video show is a real in-game setting)
	game.set_setting("fullscreen", false)
	game.set_setting("quality", "high")
	game.set_setting("music_volume", 0.0)
	await _seconds(0.5)
	# the frame rate Movie Maker really records at (the first CI run recorded 60 fps while the
	# project setting said 30): every cue time is footage frames / fps
	var measured := roundf(1.0 / maxf(root.get_process_delta_time(), 1e-4))
	if absf(measured - fps) > 0.5:
		print("REEL footage runs at %.0f fps (setting said %.0f)" % [measured, fps])
		fps = measured
	# a race-only take (only=race), spliced into the finished video by store_splice.py
	if str(opts.get("only", "")) == "race":
		await _hanami_race()
		_finish()
		return
	# --- the title flyover with no UI: the logo goes over it in the edit (and the loop point).
	# The UI went at MENU (see above), so the loop's tail may start up to a second before the cue.
	await _seconds(1.0)
	_cue("flyover")
	await _still("flyover_a", 2.0)
	await _still("flyover_b", 3.0)
	await _still("flyover_c", 2.5)
	_cue("flyover_end")
	main.ui.set_ui_visible(true)
	# --- the Time Attack page (a screenshot)
	main.ui.title._open_time_attack()
	await _until(func() -> bool: return str(game.menu_view) == "time_attack", 10.0)
	await _seconds(1.8)
	_cue("time_attack")
	await _still("time_attack", 0.0)

	for drive: Callable in [_hanami_race, _momiji_trial, _hanami_trial]:
		if _over_budget():
			print("REEL over the %d min budget: skipping %s" % [int(BUDGET_MIN), drive.get_method()])
			continue
		await drive.call()
		print("REEL %s done at %.1f s of footage, %.1f min" % [drive.get_method(), _now(), Time.get_ticks_msec() / 60000.0])

	_finish()


func _finish() -> void:
	_ff(false)
	_cue("end")
	print("REEL done: %.1f s of footage, %d cues" % [_now(), cues.size()])
	game.request_quit()


# ---------------------------------------------------------------- the three drives
# Only the windows the edit and the screenshots use are rendered; the rest is fast-forwarded.

## Hanami race, filmed in the middle of the race: the start is a scrum (cars roll in it through
## the first corners), so it is fast-forwarded with our car still on the grid. Once the field is
## away our car gets the wheel (a plain RaceBot, faster than the field), and each time it has
## caught a rival with every car around it upright, one window is filmed: the race's own chase
## camera behind it, alongside, a slow-motion pass from the front and a drone above them.
func _hanami_race() -> void:
	_mark()
	game.request_start("hanami", game.MODE_RACE)
	await _until(func() -> bool: return int(game.state) == int(game.State.INTRO) and main.race != null, 60.0)
	_cue("race_intro")
	game.set(&"ai_drove", true)
	await _still("race_intro", 1.5)
	await _seconds(1.0)
	_ff(true)
	await _until_state(&"RACING", 90.0)
	var car: Car = game.player_car
	car.controlled_by_player = false
	await _until(func() -> bool: return float(main.race.elapsed) > RACE_HOLD_S, 60.0)
	_take_wheel(car)
	_cue("race_wheel", car)
	for k in RACE_WINDOWS:
		if _over_budget():
			break
		var t0 := float(main.race.elapsed) + (0.0 if k == 0 else RACE_WINDOW_GAP_S)
		await _until(func() -> bool: return not _racing() or (float(main.race.elapsed) > t0 and _race_moment(car)), 400.0)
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


## One window of race shots (UI hidden); a "<tag>_flip" cue marks a car rolling inside it.
func _race_window(car: Car, tag: String) -> void:
	_ff(false)
	main.ui.set_ui_visible(false)
	want_touch = false
	var track: Track = main.map.track
	_watch_flips(car, tag, int(11.5 * fps))
	_cue(tag + "_chase", car)
	await _still(tag + "_chase", 1.0)
	await _seconds(1.6)
	var side := 1.0
	var rival := _rival_ahead(car, 30.0)
	if rival != null:
		# alongside on the side away from the rival, so it never blocks the shot
		var right := car.linear_velocity.normalized().cross(Vector3.UP)
		side = -1.0 if (rival.global_position - car.global_position).dot(right) > 0.0 else 1.0
	main.cine.cut_to(car, track, "tracking", side, NAN)
	_cue(tag + "_tracking", car)
	await _seconds(2.4)
	main.cine.cut_to(car, track, "front", -side, NAN)
	_slowmo(0.4, 0.3)
	_cue(tag + "_front", car)
	await _seconds(2.8)
	_slowmo(1.0, 0.4)
	await _seconds(0.4)
	main.cine.cut_to(car, track, "drone", side, NAN)
	_cue(tag + "_drone", car)
	await _seconds(2.8)
	_cue(tag + "_end", car)
	main.cine.stop()
	main.chase.make_current()
	main.ui.set_ui_visible(true)
	_ff(true)


func _watch_flips(car: Car, tag: String, frames: int) -> void:
	for i in frames:
		if not is_instance_valid(car):
			return
		if not _all_upright(car, 80.0):
			_cue(tag + "_flip", car)
			return
		await process_frame


## Hands our car to a plain RaceBot (the rivals defend against it as against a player).
func _take_wheel(car: Car) -> void:
	var driver := RaceBot.new()
	driver.name = "RaceBot"
	driver.track = main.map.track
	driver.pace = RACE_PACE
	var rivals: Array = main.rivals
	if not rivals.is_empty():
		var rb: Node = (rivals[0] as Node).get_node_or_null(^"RaceBot")
		if rb != null:
			driver.field = rb.get(&"field")
	driver.phase = DriveHands.DECISION_TICKS - 1
	car.controlled_by_player = false
	car.add_child(driver)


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


## Momiji at golden hour: the intro swoop, then the showoff autopilot under directed cuts.
func _momiji_trial() -> void:
	main.ui.set_ui_visible(true)
	want_touch = false
	_mark()
	game.request_start("momiji", game.MODE_TIME_TRIAL)
	await _until_state(&"INTRO", 60.0)
	_ff(false)
	_cue("momiji_intro")
	game.set(&"ai_drove", true)
	await _still("momiji_intro", 1.6)
	await _seconds(0.8)
	_ff(true)
	await _until_state(&"COUNTDOWN", 60.0)
	var car := await _launch()
	await _until_progress(car, MOMIJI_CUTS[0][0] - 20.0)
	_ff(false)
	await _cut(car, MOMIJI_CUTS[0], "momiji_00", true)
	await _still("momiji_drone", 2.5)
	_ff(true)
	await _until_progress(car, MOMIJI_CUTS[2][0] - 20.0)
	_ff(false)
	await _cut(car, MOMIJI_CUTS[2], "momiji_02", false)
	await _watch_pass(car, "momiji_02", MOMIJI_CUTS[2][3], MOMIJI_CUTS[2][4])
	await _seconds(0.5)
	_cue("momiji_end", car)


## Hanami time trial: wide through the hay bales, the valley from above, slow motion through the
## gravel esses.
func _hanami_trial() -> void:
	main.ui.set_ui_visible(true)
	_mark()
	game.request_start("hanami", game.MODE_TIME_TRIAL)
	_ff(true)
	await _until_state(&"INTRO", 60.0)
	game.set(&"ai_drove", true)
	await _until_state(&"COUNTDOWN", 60.0)
	var car := await _launch()
	_swerve(car, HANAMI_SWERVE)
	_watch_smash(car)
	await _until_progress(car, HANAMI_CUTS[0][0] - 20.0)
	_ff(false)
	await _cut(car, HANAMI_CUTS[0], "hanami_00", true)
	_watch_pass(car, "hanami_00", HANAMI_CUTS[0][3], HANAMI_CUTS[0][4])
	await _cut(car, HANAMI_CUTS[1], "hanami_01", false)
	await _still("hanami_drone", 2.0)
	# the edit uses nothing after the drone shot; the third cut (HANAMI_CUTS[2]) once cost two hours
	# with the car stuck at the gravel stretch (progress 249) and rolled in its shot
	await _seconds(1.0)
	_cue("hanami_end", car)


## From COUNTDOWN: full throttle into GO, then upstream's showoff autopilot takes the car.
func _launch() -> Car:
	Input.action_press(&"throttle", 0.8)
	await _until_state(&"RACING", 30.0)
	Input.action_press(&"throttle", 1.0)
	await _seconds(1.0)
	Input.action_release(&"throttle")
	var car: Car = game.player_car
	car.controlled_by_player = false
	var ap := Autopilot.new()
	ap.name = "Autopilot"
	ap.curve = main.map.track.to_curve()
	ap.style = &"showoff"
	car.add_child(ap)
	return car


# ---------------------------------------------------------------- shots

## Waits for the cut's lap progress, cuts the CineCamera there (HUD hidden) and watches the anchor.
func _cut(car: Car, c: Array, tag: String, first: bool) -> void:
	var track: Track = main.map.track
	await _until_progress(car, c[0])
	if first:
		main.ui.set_ui_visible(false)
	var anchor: float = c[3]
	main.cine.cut_to(car, track, c[1], c[2], NAN if is_nan(anchor) else track.start_s + anchor)
	_cue("%s_%s" % [tag, c[1]], car)


func _watch_pass(car: Car, tag: String, anchor: float, slow: bool) -> void:
	if slow:
		await _until_progress(car, anchor - 20.0)
		_slowmo(SLOWMO, 0.3)
		_cue(tag + "_slow", car)
	await _until_progress(car, anchor)
	_cue(tag + "_pass", car)
	_still(tag + "_pass", 0.0)
	if slow:
		await _until_progress(car, anchor + 22.0)
		_slowmo(1.0, 0.8)
		_cue(tag + "_fast", car)


func _watch_smash(car: Car) -> void:
	var map_id := str(main.map.route_id)
	var smashed := [false]
	main.map.soft_course.smashed.connect(func(_prop: String, _p: Vector3, _v: float, _loss: float) -> void:
		if not smashed[0] and is_instance_valid(car) and not _ff_on:
			smashed[0] = true
			_cue(map_id + "_smash", car)
			_still(map_id + "_smash", 0.4))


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
	await _until_progress(car, peak - half - lead)
	var hint := -1
	while is_instance_valid(ap):
		hint = track.nearest(car.global_position, hint)
		var x := (track.progress_of(hint, car.global_position) + lead - peak) / half
		if x >= 1.0:
			break
		ap.lateral_offset = amount * 0.5 * (1.0 + cos(PI * clampf(x, -1.0, 1.0)))
		await physics_frame
	if is_instance_valid(ap):
		ap.lateral_offset = 0.0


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


## True once a wait started at (frame0, ms0) is past `timeout` s of footage or WAIT_WALL_MIN.
func _expired(frame0: int, ms0: int, timeout: float) -> bool:
	return Engine.get_process_frames() - frame0 > int(timeout * fps) \
			or Time.get_ticks_msec() - ms0 > int(WAIT_WALL_MIN * 60000.0)


func _over_budget() -> bool:
	return Time.get_ticks_msec() > int(BUDGET_MIN * 60000.0)


func _seconds(s: float) -> void:
	await create_timer(s, true, false, true).timeout


## Returns once the car reaches a lap progress (at once when the car is gone).
func _until_progress(car: Car, progress: float) -> void:
	var track: Track = main.map.track
	var hint := -1
	var start := Engine.get_process_frames()
	var ms0 := Time.get_ticks_msec()
	while is_instance_valid(car):
		hint = track.nearest(car.global_position, hint)
		var p := track.progress_of(hint, car.global_position)
		if p >= progress and p < progress + 250.0:
			return
		if _expired(start, ms0, 400.0):
			print("TIMEOUT waiting for progress %.0f (at %.0f)" % [progress, p])
			return
		await process_frame


## Waits until `cond` holds, at most `timeout` seconds of footage.
func _until(cond: Callable, timeout: float) -> void:
	var start := Engine.get_process_frames()
	var ms0 := Time.get_ticks_msec()
	while not cond.call():
		if _expired(start, ms0, timeout):
			print("TIMEOUT waiting for %s" % cond)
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


## After `delay` seconds of footage, saves the frame (stills=<dir>) and cues it.
func _still(still_name: String, delay: float) -> void:
	if delay > 0.0:
		await _seconds(delay)
	if not opts.has("stills") or _ff_on:
		return
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	img.save_jpg("%s/%s.jpg" % [opts["stills"], still_name], 0.95)
	_cue("still_" + still_name)
