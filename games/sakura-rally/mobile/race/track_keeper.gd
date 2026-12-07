extends Node
## Sakura Rally: track keeper (Game-development-3rd-party, MIT).
##
## Keeps an AI-driven car on the tarmac, no matter what its driver does. Three stages:
##
##   quiet   well inside the road the car drives itself.
##   soft    over the outer stretch of the road an inward pull grows towards SOFT_FORCE and the
##           outward speed is capped, so the car arrives at the edge slow enough to turn back
##           on its own — no snap, no wall feel.
##   hard    at the edge (EDGE_MARGIN m of tarmac left) the car is clamped back inside the road
##           and the outward lateral speed is removed. It physically cannot reach the grass.
##
## Runs after the car integrates (priority PROCESS_PRIORITY). Velocities are shaped in place and
## the clamp only ever shifts the car back onto the road, so the car stays live: steering,
## throttle, drifts and the race order all behave exactly as they would without it. Made for AI
## cars (the reel's hero, the rivals); the player's own car is never put under a keeper.
##
## The hay-bale swerve (HANAMI_SWERVE) is capped by this too: "wide into the bales" becomes "wide
## into the bales on the tarmac".

const PROCESS_PRIORITY := 100
## The soft zone starts at this fraction of the usable half width.
## Filming mode: the reel sets this once at startup so the director puts every rival under a
## keeper too (normal races stay untouched). Static and process-wide by design: the reel and the
## restored scene tree are one process.
## Filming mode: the reel sets this once at startup so the director puts every rival under a
## keeper too (normal races stay untouched). Static and process-wide by design: the reel and the
## restored scene tree are one process. Also read by race_bot_plus.gd: in reel mode the rivals
## race with the calm upstream traffic rules (no attack, no defence, no slipstream tow), so the
## six-bot scene is six cars racing on the road, not fighting for it.
static var reel_mode := false

const SOFT_FRAC := 0.45
## Hard clamp this far inside the tarmac edge (m).
const EDGE_MARGIN := 1.2
## Inward pull at the edge, growing from 0 at the start of the soft zone (m/s²).
const SOFT_FORCE := 9.0
## Seconds to shed unwanted outward speed in the soft zone.
const SOFT_DAMP_S := 0.4
## Damping rate towards the outward-speed cap (per second).
const DAMP_RATE := 4.0

var car: Car
var track: Track
var _hint := -1


static func attach(p_car: Car, p_track: Track) -> Node:
	if p_car == null or not is_instance_valid(p_car) or p_track == null:
		return null
	var keeper: Node = load("res://mobile/race/track_keeper.gd").new()
	keeper.name = "TrackKeeper"
	keeper.car = p_car
	keeper.track = p_track
	keeper.process_physics_priority = PROCESS_PRIORITY
	p_car.add_child(keeper)
	return keeper


func _physics_process(delta: float) -> void:
	if not is_instance_valid(car) or track == null:
		queue_free()
		return
	var pos := car.global_position
	var i := track.nearest(pos, _hint, 24) if _hint >= 0 else track.nearest(pos)
	_hint = i
	var lat := track.lateral(i, pos)
	var room := maxf(track.half_width(i) - EDGE_MARGIN, 0.4)
	var a := absf(lat)
	if a <= room * SOFT_FRAC:
		return
	var right := track.right(i)
	var s := 1.0 if lat >= 0.0 else -1.0
	var v := car.linear_velocity
	var v_out := v.dot(right) * s
	if a <= room:
		var k := clampf((a - room * SOFT_FRAC) / maxf(room * (1.0 - SOFT_FRAC), 0.2), 0.0, 1.0)
		# inward pull, growing to SOFT_FORCE at the edge
		v -= right * s * SOFT_FORCE * k * delta
		# the allowed outward speed shrinks to 0 at the edge; shed anything above it
		var v_cap := (room - a) / SOFT_DAMP_S
		if v_out > v_cap:
			v -= right * s * (v_out - v_cap) * minf(1.0, DAMP_RATE * (0.4 + 0.6 * k) * delta)
		car.linear_velocity = v
		return
	# hard clamp: never past the edge — position back inside, outward speed gone
	var edge := track.position_at_abs(track.abs_s(i, pos), s * room)
	car.global_position = Vector3(edge.x, pos.y, edge.z)
	if v_out > 0.0:
		v -= right * s * v_out
		car.linear_velocity = v
