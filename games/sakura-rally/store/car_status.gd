## Sakura Rally -> HANAMI DRIFT: footage for the "car status" cut (16:9, 1920x1080, 30 fps).
## (Game-development-3rd-party, MIT)
##
## Run by .github/workflows/sakura-rally-car-status.yml under Movie Maker (`--write-movie`, 30 fps,
## window override 1920x1080). One take, `only=car`, the Hanami map in spring — the car, and
## nothing else:
##
##   car  our car on a Hanami time trial under upstream's showoff autopilot (keeper on, HUD off,
##        slow-mo for the hay-bale carve), three custom cameras and one CineCamera shot:
##          car_tire     a low, close side camera hugging the rear wheels (starts underway)
##          car_orbit    a 360° orbit around the car at 1.7 m, ten seconds
##          car_torii    the Senbon-torii gates, through the vermilion arches
##          car_flyover  the menu swoop over the village (the scenery opener)
##          car_drift    the hay-bale hairpin rush-by, in slow motion (roadside, side -1)
##
## Cues (footage seconds) go to <footage>/cues.json; the cut reads them. Landscape frame, so the
## car always owns the width of the frame. Every AI car drives under a track keeper; our car
## always stays on the road.
##
## The fixed timestep of Movie Maker makes the waits below count footage time, not wall time.

extends SceneTree

const TrackKeeper := preload("res://mobile/race/track_keeper.gd")
const FF_SCALE := 8.0
const SLOWMO := 0.3
const WAIT_WALL_MIN := 20.0
## landscape lens: wide enough to own the road, tight enough to keep the car big
const TIRE_FOV := 48.0
const ORBIT_FOV := 56.0
const DRONE_FOV := 52.0
const ROADSIDE_FOV := 58.0
const ORBIT_RADIUS := 6.0
const ORBIT_HEIGHT := 1.55
const ORBIT_DUR := 9.0

const HANAMI_SWERVE := [691.0, 24.0, 3.0, 11.0]
const KICK_AT := -0.6
const KICK_RELEASE := 0.3
const KICK_SPEED_MAX := 30.0
const HAY_PROGRESS := 648.0

var opts := {"footage": "/tmp/sakura_car"}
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
	TrackKeeper.reel_mode = true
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
	main.post.ink_material.set_shader_parameter("thickness", 1.0)
	main.ui.set_ui_visible(false)
	game.set_setting("fullscreen", false)
	game.set_setting("quality", "high")
	await _seconds(0.5)
	var measured := roundf(1.0 / maxf(root.get_process_delta_time(), 1e-4))
	if absf(measured - fps) > 0.5:
		print("CAR footage runs at %.0f fps (setting said %.0f)" % [measured, fps])
		fps = measured
	# --- shot 0, the flyover: the menu swoop over the village and the gantry (the scenery opener)
	await _seconds(1.0)
	_cue("car_flyover")
	await _seconds(9.0)
	await _car()
	_finish()


func _finish() -> void:
	_ff(false)
	_cue("end")
	print("CAR done: %.1f s of footage, %d cues" % [_now(), cues.size()])
	game.request_quit()


# ---------------------------------------------------------------- the take

func _car() -> void:
	# --- Hanami time trial: the car is launched, then handed to the showoff autopilot.
	# No fast-forward anywhere: movie frames == process frames, so cues seek exactly.
	_mark()
	game.request_start("hanami", game.MODE_TIME_TRIAL)
	await _until_state(&"INTRO", 60.0)
	game.set(&"ai_drove", true)
	_cue("car_intro")
	await _seconds(0.5)
	await _until_state(&"COUNTDOWN", 60.0)
	var car := await _launch()
	# --- shot 1, the tire: reach speed first, then slow-mo while the wheel fills the frame
	await _until_progress(car, 45.0, "approach_tire")
	_slowmo(0.35, 0.4)
	_tire_cam(car)
	_cue("car_tire", car)
	await _seconds(6.0)
	_slowmo(1.0, 0.5)
	var track: Track = main.map.track
	# --- shot 2, the Senbon-torii gates: the car through the thousand vermilion arches (prog ~200..300)
	await _until_progress(car, 150.0, "approach_torii")
	main.cine.cut_to(car, track, "roadside", 1.0, track.start_s + 235.0)
	main.cine.fov = ROADSIDE_FOV
	main.ui.set_ui_visible(false)
	_cue("car_torii", car)
	await _seconds(5.0)
	# --- shot 3, the full 360° orbit (prog ~320..600)
	await _until_progress(car, 320.0, "approach_orbit")
	_orbit_cam(car, ORBIT_DUR)
	_cue("car_orbit", car)
	await _seconds(ORBIT_DUR + 0.5)
	# --- shot 4, the hay-bale hairpin: sideways, in slow motion (prog ~648..730)
	await _until_progress(car, HAY_PROGRESS, "approach_hay")
	_slowmo(SLOWMO, 0.4)
	main.cine.make_current()
	main.cine.cut_to(car, track, "roadside", -1.0, track.start_s + 680.8)
	main.cine.fov = ROADSIDE_FOV
	main.ui.set_ui_visible(false)
	_cue("car_drift", car)
	await _until_progress(car, 726.0, "car_drift_pass")
	_cue("car_drift_pass", car)
	_slowmo(1.0, 0.6)
	await _seconds(0.8)
	_cue("car_end", car)


# ---------------------------------------------------------------- custom cameras

## Low, close, on the rear wheels: behind-right of the car, bumper height. Rigidly attached to
## the car (re-parented, world pose set once) so it can never drift or look at a degenerate point.
func _tire_cam(car: Car) -> void:
	var cam := Camera3D.new()
	cam.name = "TireCam"
	cam.fov = TIRE_FOV
	cam.near = 0.08
	cam.far = 400.0
	var vd := car.linear_velocity
	if vd.length_squared() < 1.0:
		vd = -car.global_transform.basis.z
	vd = vd.normalized()
	var right := vd.cross(Vector3.UP).normalized()
	var cp := car.global_position
	var cam_world := cp - vd * 2.0 + right * 1.78 + Vector3(0.0, 0.42, 0.0)
	var tgt_world := cp - vd * 1.30 + right * 0.82 + Vector3(0.0, 0.22, 0.0)
	car.add_child(cam)
	cam.global_position = cam_world
	cam.look_at(tgt_world, Vector3.UP)
	cam.make_current()
	main.ui.set_ui_visible(false)


## One full turn around the car, nose-to-tail, at walking height — the "360" shot.
func _orbit_cam(car: Car, dur: float) -> void:
	var cam := Camera3D.new()
	cam.name = "OrbitCam"
	cam.fov = ORBIT_FOV
	cam.near = 0.3
	cam.far = 800.0
	main.add_child(cam)
	cam.make_current()
	main.ui.set_ui_visible(false)
	var fwd := car.linear_velocity
	var a0 := atan2(-fwd.x, -fwd.z) if fwd.length_squared() > 1.0 else 0.0 # start dead astern
	var t := 0.0
	while t < dur and is_instance_valid(car):
		var d: float = root.get_process_delta_time() / maxf(Engine.time_scale, 0.001)
		t += d
		var k := clampf(t / dur, 0.0, 1.0)
		var a := a0 + TAU * smoothstep(0.0, 1.0, k)
		var cp := car.global_position
		cam.global_position = cp + Vector3(sin(a) * ORBIT_RADIUS, ORBIT_HEIGHT, cos(a) * ORBIT_RADIUS)
		cam.look_at(cp + Vector3(0.0, 0.8, 0.0), Vector3.UP)
		await process_frame
	main.cine.make_current() # hand back to cine; the next shot cuts there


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
				_cue("car_drift_kick", car)
		if kicked and not released and x > KICK_RELEASE:
			Input.action_release(&"handbrake")
			released = true
		ap.lateral_offset = amount * 0.5 * (1.0 + cos(PI * clampf(x, -1.0, 1.0)))
		await physics_frame
	if not released:
		Input.action_release(&"handbrake")
	if is_instance_valid(ap):
		ap.lateral_offset = 0.0


func _cue_t(cue_name: String) -> float:
	for i in range(cues.size() - 1, -1, -1):
		if cues[i]["name"] == cue_name:
			return float(cues[i]["t"])
	return 0.0


# ---------------------------------------------------------------- waits (footage time)

func _now() -> float:
	return (Engine.get_process_frames() - _frame0) / fps


func _expired(frame0: int, ms0: int, timeout: float) -> bool:
	return Engine.get_process_frames() - frame0 > int(timeout * fps) \
			or Time.get_ticks_msec() - ms0 > int(WAIT_WALL_MIN * 60000.0)


func _seconds(s: float) -> void:
	await create_timer(s, true, false, true).timeout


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


func _until_state(state_name: StringName, timeout: float) -> void:
	var s: int = game.State[state_name]
	var start := Engine.get_process_frames()
	var ms0 := Time.get_ticks_msec()
	while int(reached.get(s, 0)) <= int(marked.get(s, 0)):
		if _expired(start, ms0, timeout):
			print("TIMEOUT waiting for %s" % state_name)
			return
		await process_frame


# ---------------------------------------------------------------- cues

func _cue(cue_name: String, car: Car = null) -> void:
	var t := _now()
	var cue := {"name": cue_name, "t": snappedf(t, 0.001)}
	if car != null and is_instance_valid(car) and main.map != null and main.map.track != null:
		var track: Track = main.map.track
		cue["progress"] = snappedf(track.progress_of(track.nearest(car.global_position), car.global_position), 0.1)
	cues.append(cue)
	print("CUE %8.3f %s" % [t, cue_name])
	var f := FileAccess.open("%s/cues.json" % opts["footage"], FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(cues, "  "))
		f.close()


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


func _keep_on_road(car: Car) -> void:
	if car.get_node_or_null(^"TrackKeeper") != null or main.map == null or main.map.track == null:
		return
	TrackKeeper.attach(car, main.map.track)


func _slowmo(to: float, ramp: float) -> void:
	root.get_node("Sound").set_slowmo(to)
	if _slow_tw != null and _slow_tw.is_valid():
		_slow_tw.kill()
	_slow_tw = create_tween().set_ignore_time_scale(true)
	_slow_tw.tween_method(func(v: float) -> void: Engine.time_scale = v, Engine.time_scale, to, ramp)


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
