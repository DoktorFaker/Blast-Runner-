# Original toy low-poly starships for Neon Blast Arena, built with the blender-object-bundle Workshop.
# usage: blender -b --factory-startup -P ships.py -- <model> <outdir> [headings] [frames]
import sys, math, os
sys.path.insert(0, "/home/user/doktorfaker/blender-object-bundle-fir-games-graphics-/skills/vehicle-modeling/scripts")
import bpy
import workshop as W

args = sys.argv[sys.argv.index("--") + 1:]
MODEL, OUT = args[0], args[1]
HEAD = int(args[2]) if len(args) > 2 else 16
FRAMES = int(args[3]) if len(args) > 3 else 2
RES = 192
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

PAL = {"twin": ("#c7cbd6", "#7dff7a", "#2b303c"), "twinB": ("#bfc4d0", "#7dff7a", "#262a35"),
       "dart": ("#e9e4da", "#ff7a3a", "#b8323a"), "pod": ("#d6d2c6", "#ffb040", "#e0a020"),
       "saucer": ("#d8d5cc", "#6ad0ff", "#9a9a9a"), "wedge": ("#cfd3dc", "#6ad0ff", "#8a90a0")}
HULL, GLOW, ACC = PAL[MODEL]
def M():
    return [("Hull", HULL), ("Dark", "#22262f"), ("Panel", "#3a4050"), ("Glow", GLOW), ("Acc", ACC), ("Glass", "#1c2a44")]
w = W.Workshop(M())
Z = 0.0   # ship centre height (the sprite floats; the game draws the shadow)
SCALE = 3.3

def hexplate(y, r=0.82):
    """Solid hexagonal wing panel: a closed slab (prism), a rim made of bars, struts across."""
    pts = [(math.cos(math.radians(30 + 60 * k)) * r, math.sin(math.radians(30 + 60 * k)) * r) for k in range(6)]
    w.prism([(z + Z, x) for x, z in pts], y - 0.03, y + 0.03, "Panel") if False else None
    m = w.mark()
    bm = w.bm
    top = [bm.verts.new((x, y + 0.035, z + Z)) for x, z in pts]
    bot = [bm.verts.new((x, y - 0.035, z + Z)) for x, z in pts]
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for k in range(6):
        bm.faces.new((top[k], bot[k], bot[(k + 1) % 6], top[(k + 1) % 6]))
    vs, fs = w.since(m); w.paint(fs, "Panel")
    for k in range(6):                                                                   # rim
        a, b = pts[k], pts[(k + 1) % 6]
        w.bar((a[0], y, a[1] + Z), (b[0], y, b[1] + Z), (0.08, 0.1), "Hull", chamfer=0.0, extra=0.04)
    for a in (0, 60, 120):                                                               # struts
        w.box((0, y + (0.05 if y > 0 else -0.05), Z), (2 * r * 0.86, 0.03, 0.05), "Dark", rot=(0, -a, 0))

if MODEL in ("twin", "twinB"):
    w.lathe([(-0.42, 0.0), (-0.36, 0.22), (-0.2, 0.37), (0.0, 0.42), (0.2, 0.37), (0.36, 0.22), (0.42, 0.0)], "Hull", sides=14, pos=(0, 0, Z))   # ball cockpit
    w.cylinder((0.38, 0, Z), 0.2, 0.1, "Glass", sides=8, rot=(0, 90, 0))                     # front window
    w.cylinder((-0.40, 0, Z), 0.12, 0.08, "Glow", sides=8, rot=(0, 90, 0))                   # rear engine
    w.box((0, 0, Z), (0.16, 1.7 if MODEL == "twin" else 1.5, 0.16), "Hull", chamfer=0.04)    # pylons
    if MODEL == "twin":
        hexplate(0.9); hexplate(-0.9)
    else:                                                                                    # swept dagger wings
        for s in (-1, 1):
            for up in (-1, 1):
                w.box((-0.05, s * 0.8, Z + up * 0.42), (1.25, 0.05, 0.22), "Panel", rot=(0, up * 38, 0))
                w.box((-0.05, s * 0.83, Z + up * 0.42), (1.2, 0.03, 0.05), "Dark", rot=(0, up * 38, 0))
            w.box((0, s * 0.8, Z), (0.22, 0.06, 0.35), "Hull")
    SCALE = 2.9
elif MODEL == "dart":
    w.tower([(-1.0, 0.26, 0.04, 1.5), (-0.2, 0.30, 0.05, 1.2), (0.6, 0.18, 0.04, 0.5), (1.15, 0.06, 0.01, 0.1)], "Hull", rot=(0, 90, 0), pos=(0, 0, Z))
    for s in (-1, 1):
        w.cylinder((-0.55, s * 0.62, Z), 0.17, 0.95, "Acc", sides=8, rot=(0, 90, 0))           # twin engines
        w.cylinder((-1.05, s * 0.62, Z), 0.12, 0.06, "Glow", sides=8, rot=(0, 90, 0))
        w.box((0.15, s * 0.35, Z + 0.12), (0.9, 0.12, 0.04), "Acc")                           # red stripes
        w.box((-0.9, s * 0.62, Z + 0.32), (0.35, 0.04, 0.3), "Hull", taper=0.6)               # fins
    w.box((0.15, 0, Z + 0.2), (0.5, 0.32, 0.16), "Glass", chamfer=0.06, taper=0.7)           # canopy
    SCALE = 3.0
elif MODEL == "pod":
    w.tower([(0.0, 0.34, 0.06, 0.40), (0.6, 0.32, 0.06, 0.36), (1.2, 0.16, 0.03, 0.2)], "Hull", rot=(0, 90, 0), pos=(0.1, 0, Z))   # nose
    w.box((0.45, 0, Z + 0.2), (0.4, 0.26, 0.14), "Glass", chamfer=0.05)                      # cockpit
    w.box((0.2, 0, Z + 0.05), (0.35, 0.3, 0.05), "Acc")                                       # yellow band
    w.box((-0.45, 0, Z), (0.9, 0.18, 0.18), "Dark", chamfer=0.03)                              # spine
    w.box((-0.75, 0, Z), (0.22, 1.35, 0.14), "Hull", chamfer=0.03)                             # crossbar
    for s in (-1, 1):
        w.cylinder((-0.55, s * 0.65, Z), 0.17, 1.45, "Hull", sides=10, rot=(0, 90, 0))        # engine pods
        w.cylinder((0.22, s * 0.65, Z), 0.13, 0.12, "Acc", sides=10, rot=(0, 90, 0))
        w.cylinder((-1.3, s * 0.65, Z), 0.12, 0.06, "Glow", sides=10, rot=(0, 90, 0))
        w.box((-0.55, s * 0.65, Z + 0.17), (0.9, 0.06, 0.04), "Dark")
    SCALE = 3.0
elif MODEL == "saucer":
    w.lathe([(-0.16, 0.95), (-0.04, 1.08), (0.10, 1.0), (0.20, 0.6), (0.24, 0.0)], "Hull", sides=20, pos=(-0.15, 0, Z))   # disc
    for s in (-1, 1):
        w.box((0.95, s * 0.3, Z), (0.75, 0.26, 0.16), "Hull", chamfer=0.05)                   # front prongs
    w.box((0.75, 0, Z), (0.3, 0.32, 0.12), "Dark")                                             # gap between prongs
    w.cylinder((0.35, -0.98, Z + 0.02), 0.13, 0.55, "Hull", sides=8, rot=(0, 90, 0))          # side cockpit tube
    w.cylinder((0.65, -0.98, Z + 0.02), 0.11, 0.06, "Glass", sides=8, rot=(0, 90, 0))
    w.cylinder((-0.3, 0.25, Z + 0.3), 0.18, 0.06, "Panel", sides=10)                           # dish
    w.box((-0.15, 0, Z + 0.25), (0.6, 0.12, 0.04), "Dark")
    pts = [(-0.15 + math.cos(math.radians(a)) * 1.0, math.sin(math.radians(a)) * 1.0, Z + 0.02) for a in range(130, 231, 10)]
    w.tube(pts, 0.06, "Glow", sides=6)                                                         # rear engine glow strip
    SCALE = 3.0
elif MODEL == "wedge":
    w.tower([(-1.2, 0.28, 0.03, 1.5), (-0.4, 0.26, 0.03, 1.05), (0.5, 0.2, 0.02, 0.5), (1.35, 0.08, 0.01, 0.06)], "Hull", rot=(0, 90, 0), pos=(0, 0, Z))
    w.tower([(-1.05, 0.18, 0.02, 0.9), (-0.2, 0.16, 0.02, 0.45), (0.5, 0.08, 0.01, 0.12)], "Panel", rot=(0, 90, 0), pos=(0, 0, Z + 0.2))   # upper deck
    w.box((-0.75, 0, Z + 0.42), (0.45, 0.42, 0.22), "Hull", chamfer=0.04)                      # superstructure
    w.box((-0.85, 0, Z + 0.62), (0.2, 0.55, 0.1), "Hull", chamfer=0.02)                        # bridge
    for s in (-1, 0, 1):
        w.cylinder((-1.25, s * 0.38, Z), 0.12, 0.08, "Glow", sides=8, rot=(0, 90, 0))          # three engines
    for k in range(4):
        w.box((-0.6 + k * 0.4, 0, Z + 0.15), (0.05, 1.2 - k * 0.25, 0.02), "Dark")             # deck lines
    SCALE = 3.2
ship, _ = w.build("SH_" + MODEL, "Ship")
W.material("Glow", GLOW, roughness=0.3, emission=7.0)
W.material("Hull", HULL, roughness=0.45, metal=0.35)
W.material("Glass", "#1c2a44", roughness=0.15, metal=0.2)

world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.1, 1); world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 4.5
sun.rotation_euler = (math.radians(40), 0, math.radians(25)); scene.collection.objects.link(sun)
rim = bpy.data.objects.new("Rim", bpy.data.lights.new("Rim", "SUN")); rim.data.energy = 1.4; rim.data.color = (0.55, 0.8, 1.0)
rim.rotation_euler = (math.radians(-60), 0, math.radians(200)); scene.collection.objects.link(rim)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scene.collection.objects.link(cam); scene.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = SCALE
el = math.radians(40)
cam.location = (0, -10 * math.cos(el), Z + 10 * math.sin(el)); cam.rotation_euler = (math.radians(90) - el, 0, 0)
scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 24; scene.cycles.use_denoising = False
scene.render.film_transparent = True; scene.render.resolution_x = scene.render.resolution_y = RES
scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
glow = bpy.data.materials["Glow"].node_tree.nodes["Principled BSDF"]
for d in range(HEAD):
    ship.rotation_euler = (0, 0, math.radians(d * 360 / HEAD))
    for f in range(FRAMES):
        glow.inputs["Emission Strength"].default_value = 7.0 if f == 0 else 11.0   # engine flicker
        scene.render.filepath = os.path.join(OUT, f"d{d}_f{f}.png")
        bpy.ops.render.render(write_still=True)
print("DONE")
