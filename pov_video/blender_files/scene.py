# POV walk through K-pop's cultural landscape: a Seoul neon street at night, then Koreatown L.A. at sunset.
#   blender -b --python scene.py -- <seoul|la> <out_prefix> <start> <end> [preview_frame]
import bpy, math, random, sys, os
from mathutils import Vector, Euler

argv = sys.argv[sys.argv.index("--") + 1:]
PART, OUT, F0, F1 = argv[0], argv[1], int(argv[2]), int(argv[3])
PREVIEW = len(argv) > 4 and argv[4] not in ('step2', 'evens')
STEP = 2 if (len(argv) > 4 and argv[4] in ('step2', 'evens')) else 1
EVENS = len(argv) > 4 and argv[4] == 'evens'
HERE = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(HERE, "tex")
FONT_B = "/usr/share/fonts/truetype/nanum/NanumSquareB.ttf"
FONT_R = "/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf"
FPS = 24
R = random.Random(11 if PART == "seoul" else 23)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
font_b = bpy.data.fonts.load(FONT_B); font_r = bpy.data.fonts.load(FONT_R)

# ---------------------------------------------------------------- materials
_mats = {}
def nodes_of(m):
	m.use_nodes = True; nt = m.node_tree
	for n in list(nt.nodes): nt.nodes.remove(n)
	return nt, nt.nodes.new("ShaderNodeOutputMaterial")
def emit(color, strength=4.0):
	key = ("e", color, strength)
	if key in _mats: return _mats[key]
	m = bpy.data.materials.new(f"emit_{len(_mats)}"); nt, out = nodes_of(m)
	e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*color, 1); e.inputs["Strength"].default_value = strength
	nt.links.new(e.outputs[0], out.inputs[0]); _mats[key] = m; return m
def basic(color, rough=0.6, metal=0.0):
	key = ("b", color, rough, metal)
	if key in _mats: return _mats[key]
	m = bpy.data.materials.new(f"basic_{len(_mats)}"); nt, out = nodes_of(m)
	p = nt.nodes.new("ShaderNodeBsdfPrincipled"); p.inputs["Base Color"].default_value = (*color, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
	nt.links.new(p.outputs[0], out.inputs[0]); _mats[key] = m; return m
def image_mat(path, emit_path=None, strength=1.0, only_emit=False):
	key = ("i", path, emit_path, strength, only_emit)
	if key in _mats: return _mats[key]
	m = bpy.data.materials.new(f"img_{len(_mats)}"); nt, out = nodes_of(m)
	tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path)
	if only_emit:
		e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = strength
		nt.links.new(tex.outputs["Color"], e.inputs["Color"]); nt.links.new(e.outputs[0], out.inputs[0])
	else:
		p = nt.nodes.new("ShaderNodeBsdfPrincipled"); p.inputs["Roughness"].default_value = 0.85
		nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
		if emit_path:
			t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(emit_path)
			nt.links.new(t2.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = strength
		nt.links.new(p.outputs[0], out.inputs[0])
	_mats[key] = m; return m

# ---------------------------------------------------------------- geometry helpers
def link(o): bpy.context.collection.objects.link(o) if o.name not in bpy.context.collection.objects else None
def box(loc, size, mat, name="box"):
	bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
	o.scale = size; o.data.materials.append(mat); return o
def cyl(loc, r, h, mat, verts=12, name="cyl"):
	bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc); o = bpy.context.active_object; o.name = name
	o.data.materials.append(mat); return o
def sphere(loc, r, mat, seg=12, name="sph"):
	bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(6, seg // 2), radius=r, location=loc); o = bpy.context.active_object; o.name = name
	o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
def plane(loc, size, rot, mat, name="plane"):
	bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
	o.scale = (size[0], size[1], 1); o.data.materials.append(mat); return o
def text(body, loc, rot, size, mat, font=None, extrude=0.03, spacing=1.0, name="txt"):
	cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.font = font or font_b; cu.size = size; cu.extrude = extrude
	cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_line = spacing
	o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
	o.data.materials.append(mat); return o

NEON = [(1.0, 0.18, 0.55), (0.1, 0.85, 1.0), (1.0, 0.85, 0.2), (0.3, 1.0, 0.45), (0.75, 0.35, 1.0), (1.0, 0.35, 0.2), (1.0, 1.0, 1.0)]
WORDS = ["노래방", "PC방", "치킨", "카페", "편의점", "호프", "약국", "학원", "떡볶이", "코인노래방", "화장품", "K-POP", "고기", "분식", "당구장", "치과"]

# ---------------------------------------------------------------- world + render settings
def world_night():
	w = bpy.data.worlds.new("night"); sc.world = w; w.use_nodes = True; nt = w.node_tree
	bg = nt.nodes["Background"]; bg.inputs["Color"].default_value = (0.012, 0.014, 0.04, 1); bg.inputs["Strength"].default_value = 1.0
def world_sunset():
	w = bpy.data.worlds.new("sunset"); sc.world = w; w.use_nodes = True; nt = w.node_tree
	sky = nt.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(7); sky.sun_rotation = math.radians(185); sky.air_density = 1.6; sky.dust_density = 2.5
	nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs["Color"]); nt.nodes["Background"].inputs["Strength"].default_value = 0.35
def settings():
	r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = 960, 540; r.resolution_percentage = 100; r.fps = FPS
	c = sc.cycles; c.device = "CPU"; c.samples = 8; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.1
	c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 0; c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False
	c.use_light_tree = True; r.use_persistent_data = True
	sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
	# neon glow in the compositor
	sc.use_nodes = True; nt = sc.node_tree
	for n in list(nt.nodes): nt.nodes.remove(n)
	rl = nt.nodes.new("CompositorNodeRLayers"); gl = nt.nodes.new("CompositorNodeGlare"); gl.glare_type = "FOG_GLOW"; gl.quality = "LOW"; gl.threshold = 1.0 if PART == "seoul" else 1.6; gl.size = 7; gl.mix = -0.55
	comp = nt.nodes.new("CompositorNodeComposite"); nt.links.new(rl.outputs["Image"], gl.inputs["Image"]); nt.links.new(gl.outputs["Image"], comp.inputs["Image"])

# ---------------------------------------------------------------- SEOUL: neon street at night
def build_seoul():
	world_night()
	asphalt = basic((0.03, 0.03, 0.035), rough=0.22)
	plane((0, 120, 0), (13, 320, 1), (0, 0, 0), asphalt, "street")
	walls = [image_mat(os.path.join(TEX, f"facade_night_{i}.png"), os.path.join(TEX, f"facade_night_{i}_emit.png"), 0.3) for i in range(6)]
	dark = basic((0.03, 0.03, 0.04), 0.7)
	for side in (-1, 1):
		y = -12
		while y < 190:
			w = R.uniform(7, 11); h = R.uniform(10, 30); x = side * (6.5 + 5)
			box((x, y + w / 2, h / 2), (10, w - 0.4, h), R.choice(walls), "bldg")
			# glowing shop window on the ground floor
			for q in range(max(1, int((w - 1.2) // 2.6))):
				n_ = max(1, int((w - 1.2) // 2.6)); ww = (w - 1.2) / n_
				yq = y + 0.6 + ww * (q + 0.5)
				plane((side * 6.47, yq, 1.35), (2.3, ww - 0.3, 1), (0, math.radians(90), 0), emit(R.choice([(1, 0.62, 0.32), (0.55, 0.75, 1), (1, 0.45, 0.6), (1, 0.8, 0.45)]), R.uniform(0.06, 0.12)), "shopwin")
				for sh in (0.7, 1.4):  # shelves with lit goods inside the shop
					box((side * 6.6, yq, sh), (0.2, ww - 0.6, 0.06), emit(R.choice(NEON), 2.5), "shelf")
			# storefront sign above the shop
			word = R.choice(WORDS); col = R.choice(NEON)
			box((side * 6.35, y + w / 2, 3.75), (0.25, w - 1.0, 1.0), dark, "signbox")
			text(word, (side * 6.2, y + w / 2, 3.75), (math.radians(90), 0, math.radians(-90 * side)), 0.72, emit(col, 6), name="signtxt")
			# vertical blade sign sticking out over the street (stacked characters)
			if R.random() < 0.75:
				word2 = R.choice([wd for wd in WORDS if len(wd) <= 4 and wd.isascii() is False] or WORDS)
				n = len(word2); hh = 0.95 * n + 0.6; zc = R.uniform(5.2, max(5.4, h - hh / 2 - 1))
				col2 = R.choice(NEON); yb = y + R.uniform(1.0, w - 1.0)
				box((side * 5.9, yb, zc), (1.1, 0.22, hh), emit(tuple(v * 0.15 for v in col2), 1.0), "blade")
				text("\n".join(word2), (side * 5.9, yb - 0.13, zc), (math.radians(90), 0, 0), 0.8, emit(col2, 7), spacing=1.05, name="bladetxt")
			# small stacked panel signs on upper floors (Korean street "sign clutter")
			for k in range(R.randint(1, 3)):
				z = R.uniform(5.5, min(h - 1.5, 14)); wd = R.choice(WORDS); col3 = R.choice(NEON)
				py = y + w / 2 + R.uniform(-w / 5, w / 5)
				plane((side * 6.44, py, z), (1.1, min(w - 2, 0.75 * len(wd) + 1.2), 1), (0, math.radians(90), 0), emit(tuple(v * 0.12 for v in col3), 1), "panel")
				text(wd, (side * 6.38, py, z), (math.radians(90), 0, math.radians(-90 * side)), 0.62, emit(col3, 5), name="paneltxt")
			y += w
	# K-pop LED billboards (real photos)
	for (path, yc, side, z, wdt, ang) in [("billboard_bts.jpg", 46, -1, 11, 13, 0), ("billboard_dance.jpg", 92, 1, 12, 12, 0), ("billboard_psy.jpg", 138, -1, 10, 11, 0)]:
		img = bpy.data.images.load(os.path.join(TEX, path)); asp = img.size[0] / img.size[1]
		hgt = wdt / asp
		box((side * 6.25, yc, z), (0.4, wdt + 0.6, hgt + 0.6), basic((0.02, 0.02, 0.02), 0.5), "bbframe")
		plane((side * 6.02, yc, z), (wdt, hgt, 1), (math.radians(90), 0, math.radians(-90 * side)), image_mat(os.path.join(TEX, path), strength=2.6, only_emit=True), "billboard")
	# strings of lights across the street
	bulb = [emit((1, 0.85, 0.55), 12), emit((1, 0.4, 0.7), 12), emit((0.5, 0.9, 1), 12)]
	for yy in range(8, 180, 11):
		for k in range(15):
			u = k / 14; x = -5.8 + 11.6 * u; z = 7.2 - 1.1 * math.sin(math.pi * u)
			sphere((x, yy, z), 0.07, bulb[k % 3], seg=6, name="bulb")
	# street lamps
	pole = basic((0.08, 0.08, 0.09), 0.5)
	for yy in range(4, 180, 16):
		for side in (-1, 1):
			cyl((side * 5.6, yy, 2.4), 0.07, 4.8, pole, 8, "pole"); sphere((side * 5.6, yy, 4.9), 0.25, emit((1, 0.9, 0.7), 8), 10, "lamp")
	# people on the street (walking both ways)
	clothes = [(0.8, 0.1, 0.2), (0.1, 0.1, 0.12), (0.85, 0.85, 0.85), (0.15, 0.3, 0.7), (0.9, 0.6, 0.2), (0.4, 0.2, 0.6), (0.2, 0.5, 0.4)]
	skin = basic((0.75, 0.55, 0.42), 0.6); hair = basic((0.02, 0.02, 0.02), 0.6)
	people = []
	for i in range(70):
		x = R.choice([-1, 1]) * R.uniform(1.6, 5.2); y = R.uniform(6, 175); sc_h = R.uniform(0.92, 1.08)
		body = cyl((x, y, 1.0 * sc_h), 0.22, 1.05 * sc_h, basic(R.choice(clothes), 0.8), 10, "body")
		legs = cyl((x, y, 0.38 * sc_h), 0.16, 0.76 * sc_h, basic((0.06, 0.06, 0.08), 0.8), 8, "legs")
		head = sphere((x, y, 1.68 * sc_h), 0.13, skin, 10, "head"); hr = sphere((x, y - 0.02, 1.73 * sc_h), 0.135, hair, 10, "hair")
		people.append(([body, legs, head, hr], R.choice([-1, 1]) * R.uniform(0.6, 1.3), R.random() * 6))
	# N Seoul Tower on Namsan, glowing at the end of the street
	hill = sphere((0, 700, -40), 1, basic((0.01, 0.015, 0.012), 0.9), 24, "namsan"); hill.scale = (260, 120, 130)
	tw = basic((0.85, 0.85, 0.9), 0.4)
	cyl((0, 700, 150), 5, 110, tw, 16, "tower"); cyl((0, 700, 210), 16, 14, emit((0.95, 0.95, 1.0), 3.5), 24, "deck")
	cyl((0, 700, 222), 11, 10, emit((0.75, 0.3, 1.0), 4), 24, "deck2"); cyl((0, 700, 262), 1.2, 70, emit((1, 0.3, 0.3), 3), 8, "antenna")
	return people

# ---------------------------------------------------------------- LA: Koreatown at sunset
def build_la():
	world_sunset()
	sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.2; sun.color = (1, 0.72, 0.48); so = bpy.data.objects.new("sun", sun); bpy.context.collection.objects.link(so); so.rotation_euler = (math.radians(83), 0, math.radians(185 - 180))
	plane((0, 150, 0), (22, 360, 1), (0, 0, 0), basic((0.09, 0.09, 0.1), 0.6), "road")
	for side in (-1, 1): plane((side * 12.5, 150, 0.12), (5, 360, 1), (0, 0, 0), basic((0.55, 0.52, 0.5), 0.8), "sidewalk")
	yellow = emit((1, 0.8, 0.2), 0.6)
	for yy in range(0, 300, 6): plane((0, yy, 0.01), (0.18, 3, 1), (0, 0, 0), yellow, "lane")
	walls = [image_mat(os.path.join(TEX, f"facade_day_{i}.png")) for i in range(6)]
	signs = [("노래방  KARAOKE", (1, 0.2, 0.5)), ("한국 BBQ  고기", (1, 0.4, 0.1)), ("뉴욕제과  BAKERY", (0.1, 0.55, 1)), ("PC방  GAMING", (0.6, 0.3, 1)), ("순두부  TOFU HOUSE", (0.1, 0.7, 0.4)), ("한인마트  MARKET", (0.9, 0.1, 0.15)), ("K-POP  STORE", (1, 0.2, 0.6)), ("치킨  KOREAN FRIED CHICKEN", (1, 0.6, 0.0)), ("카페  CAFE", (0.4, 0.25, 0.15)), ("한의원  CLINIC", (0.2, 0.4, 0.8))]
	si = 0
	for side in (-1, 1):
		y = -10
		while y < 300:
			w = R.uniform(12, 20); h = R.uniform(7, 14)
			box((side * 22, y + w / 2, h / 2), (16, w - 0.5, h), R.choice(walls), "bldg")
			txt, col = signs[si % len(signs)]; si += 1
			box((side * 13.9, y + w / 2, h - 1.8), (0.3, w - 1.5, 2.3), basic((0.04, 0.05, 0.09), 0.5), "signboard")
			text(txt, (side * 13.7, y + w / 2, h - 1.8), (math.radians(90), 0, math.radians(-90 * side)), min(1.5, (w - 2.5) / (0.6 * len(txt) + 0.5)), emit(col, 3.0), name="signtxt")
			if R.random() < 0.6:
				kw = txt.split()[0]; hh = 0.95 * len(kw) + 0.7; yb = y + R.uniform(2, w - 2)
				box((side * 13.0, yb, 5.2), (1.4, 0.25, hh), basic((0.05, 0.05, 0.08), 0.5), "blade")
				text("\n".join(kw), (side * 13.0, yb - 0.15, 5.2), (math.radians(90), 0, 0), 0.85, emit(col, 3.5), spacing=1.05, name="bladetxt")
			y += w
	# palm trees
	trunk = basic((0.35, 0.25, 0.17), 0.9); leaf = basic((0.12, 0.3, 0.1), 0.7)
	for yy in range(5, 300, 14):
		for side in (-1, 1):
			x = side * R.uniform(11.2, 12.2); hgt = R.uniform(13, 19)
			t = cyl((x, yy, hgt / 2), 0.28, hgt, trunk, 8, "trunk")
			for k in range(9):
				a = k / 9 * 2 * math.pi + R.random() * 0.3; d = Vector((math.cos(a), math.sin(a), -0.35)).normalized()
				bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.55, radius2=0.02, depth=4.4, location=Vector((x, yy, hgt)) + d * 2.1)
				fr = bpy.context.active_object; fr.data.materials.append(leaf); fr.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); fr.scale = (1, 0.25, 1)
	# KOREATOWN banner across the street
	for sx in (-10.5, 10.5): cyl((sx, 64, 4), 0.25, 8, basic((0.15, 0.15, 0.17), 0.4), 10, "gatepole")
	box((0, 64, 7.4), (21, 0.35, 1.8), basic((0.05, 0.25, 0.16), 0.4), "banner")
	text("KOREATOWN  코리아타운", (0, 63.78, 7.4), (math.radians(90), 0, 0), 1.25, emit((1, 0.95, 0.85), 3.0), font=font_b, name="bannertxt")
	# KOREATOWN street sign
	cyl((7.8, 70, 2.5), 0.09, 5, basic((0.2, 0.2, 0.2), 0.5), 8, "signpole")
	box((7.8, 70, 5.3), (0.1, 3.6, 0.8), basic((0.05, 0.35, 0.2), 0.4), "streetsign")
	text("KOREATOWN", (7.73, 70, 5.3), (math.radians(90), 0, math.radians(90)), 0.45, basic((1, 1, 1), 0.4), font=font_r, name="ktown")
	text("코리아타운", (7.73, 70, 4.75), (math.radians(90), 0, math.radians(90)), 0.32, basic((1, 1, 1), 0.4), font=font_r, name="ktown2")
	box((7.8, 70, 4.75), (0.1, 2.6, 0.45), basic((0.05, 0.35, 0.2), 0.4), "streetsign2")
	# parked + moving cars
	cars = []
	for i in range(26):
		side = R.choice([-1, 1]); col = R.choice([(0.8, 0.8, 0.82), (0.05, 0.05, 0.06), (0.6, 0.05, 0.05), (0.1, 0.2, 0.45), (0.85, 0.85, 0.8)])
		y = R.uniform(10, 290); x = side * (8.6 if R.random() < 0.6 else 4.2)
		b = box((x, y, 0.62), (1.9, 4.4, 0.8), basic(col, 0.25, 0.6), "car"); top = box((x, y - 0.3, 1.27), (1.7, 2.2, 0.55), basic((0.06, 0.08, 0.1), 0.1, 0.2), "carglass")
		for wx in (-0.85, 0.85):
			for wy in (-1.4, 1.4): cyl((x + wx, y + wy, 0.33), 0.33, 0.3, basic((0.02, 0.02, 0.02), 0.8), 10, "wheel").rotation_euler = (0, math.radians(90), 0)
		moving = abs(x) < 6
		cars.append(([b, top], (6 if side > 0 else -6) if moving else 0))
	return cars

# ---------------------------------------------------------------- camera
def camera_path(part):
	cam_data = bpy.data.cameras.new("cam"); cam_data.lens = 22 if part == "seoul" else 24; cam_data.clip_end = 3000
	cam = bpy.data.objects.new("cam", cam_data); bpy.context.collection.objects.link(cam); sc.camera = cam
	return cam
def pose_at(part, t):
	if part == "seoul":
		ramp = min(1, t / 1.5); y = 2 + 1.9 * (t - 0.75 * (1 - ramp) * min(t, 1.5))
		x = 0.35 * math.sin(0.25 * t); z = 1.66 + 0.028 * math.sin(2 * math.pi * 1.85 * t)
		yaw = 0.0
		def bump(t0, t1, amt):
			if t0 <= t <= t1: return amt * math.sin(math.pi * (t - t0) / (t1 - t0)) ** 2
			return 0.0
		yaw += bump(4.5, 10.5, 55) + bump(11.5, 15.5, -40)
		pitch = 4 + bump(4.5, 10.5, 8) + (7 * min(1, (t - 16.5) / 2.5) if t > 16.5 else 0)
		return (x, y, z), (math.radians(90 + pitch), math.radians(0.6 * math.sin(2 * math.pi * 0.92 * t)), math.radians(yaw))
	else:
		y = 5 + 7.2 * t; x = 1.9 + 0.08 * math.sin(0.7 * t); z = 1.32 + 0.01 * math.sin(2 * math.pi * 3 * t)
		def bump(t0, t1, amt):
			if t0 <= t <= t1: return amt * math.sin(math.pi * (t - t0) / (t1 - t0)) ** 2
			return 0.0
		yaw = bump(0.8, 4.6, 32) + bump(5.4, 9.4, -36)
		return (x, y, z), (math.radians(91), 0, math.radians(yaw))

settings()
movers = build_seoul() if PART == "seoul" else build_la()
cam = camera_path(PART)
sc.frame_start, sc.frame_end = F0, F1

def update(frame):
	t = (frame - 1) / FPS
	loc, rot = pose_at(PART, t); cam.location = loc; cam.rotation_euler = rot
	if PART == "seoul":
		for objs, v, ph in movers:
			for o in objs:
				if "y0" not in o: o["y0"] = o.location.y; o["z0"] = o.location.z
				o.location.y = o["y0"] + v * t; o.location.z = o["z0"] + 0.025 * abs(math.sin(math.pi * 1.8 * t + ph))
	else:
		for objs, v in movers:
			for o in objs:
				if "y0" not in o: o["y0"] = o.location.y
				o.location.y = o["y0"] + v * t

if len(argv) > 4 and argv[4] == "save":
	# save an editable .blend with the camera animated as keyframes and all images/fonts packed inside
	for f in range(F0, F1 + 1):
		sc.frame_set(f); update(f); cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
	sc.render.resolution_x, sc.render.resolution_y = 1280, 720
	bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("SAVED", OUT); sys.exit(0)
if PREVIEW:
	frames = [int(f) for f in argv[4].split(",")]
else:
	frames = range(F0 + (1 if EVENS else 0), F1 + 1, STEP)
import time
for f in frames:
	sc.frame_set(f); update(f)
	sc.render.filepath = f"{OUT}{f:04d}.png"
	if os.path.exists(sc.render.filepath) and not PREVIEW: continue
	t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
print("DONE", flush=True)
