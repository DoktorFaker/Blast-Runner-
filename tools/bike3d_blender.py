# Light cycle, toy low-poly, built with the blender-object-bundle Workshop. Renders 8 headings x 3 wheel frames.
import sys, math, os
sys.path.insert(0, "/home/user/doktorfaker/blender-object-bundle-fir-games-graphics-/skills/vehicle-modeling/scripts")
import bpy
import workshop as W
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/bike"
GLOW = sys.argv[sys.argv.index("--") + 2] if "--" in sys.argv else "#3ee8ff"
RES = 192
os.makedirs(OUT, exist_ok=True)

# ---- clean scene ----
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---- numbers ----
L, WB = 2.6, 1.9          # length, wheelbase
RW, TW = 0.44, 0.34       # wheel radius, tire width
BODY, DARK, GLOWC = "#3a4258", "#14171f", GLOW

def mats():
    return [("Body", BODY), ("Dark", DARK), ("Glow", GLOWC), ("Visor", GLOWC), ("Trim", "#3a4256")]

def glow_mats():
    W.material("Glow", GLOWC, roughness=0.3, emission=6.0)
    W.material("Visor", GLOWC, roughness=0.2, emission=3.0)
    W.material("Body", BODY, roughness=0.35, metal=0.6)
    W.material("Trim", "#3a4256", roughness=0.3, metal=0.8)

root = bpy.data.objects.new("CY_root", None); scene.collection.objects.link(root)

# ---- frame + fairing ----
w = W.Workshop(mats())
w.box((0, 0, 0.36), (1.7, 0.30, 0.24), "Dark", chamfer=0.05, segments=4)                 # chassis spine
w.box((0, 0, 0.66), (2.25, 0.46, 0.34), "Body", chamfer=0.12, segments=6, taper=0.85)    # main fairing
w.box((-0.95, 0, 0.70), (0.80, 0.50, 0.40), "Body", chamfer=0.14, segments=3)            # rear wheel cowl
w.box((0.95, 0, 0.66), (0.80, 0.48, 0.34), "Body", chamfer=0.14, segments=3)             # front wheel cowl
w.box((0.05, 0, 0.88), (0.55, 0.34, 0.12), "Trim", chamfer=0.04)                         # seat / tank
for s in (-1, 1):                                                                         # glowing side lines
    w.box((0.0, s * 0.235, 0.58), (2.0, 0.02, 0.04), "Glow", segments=4)
    w.box((-0.45, s * 0.24, 0.74), (0.7, 0.02, 0.03), "Glow")
    w.box((0.55, s * 0.24, 0.74), (0.6, 0.02, 0.03), "Glow")
w.box((1.32, 0, 0.62), (0.08, 0.30, 0.10), "Glow")                                       # headlight
w.box((-1.33, 0, 0.66), (0.06, 0.30, 0.08), "Glow")                                      # tail light
frame, _ = w.build("CY_frame", "Cycle"); frame.parent = root

# ---- rider ----
r = W.Workshop(mats())
r.box((-0.05, 0, 1.18), (0.42, 0.40, 0.55), "Dark", chamfer=0.1, rot=(0, 38, 0))          # torso leaning forward
r.lathe([(-0.2, 0.0), (-0.16, 0.16), (0.0, 0.2), (0.14, 0.17), (0.2, 0.0)], "Body", sides=10, pos=(0.32, 0, 1.46))   # helmet
r.box((0.47, 0, 1.46), (0.08, 0.30, 0.10), "Visor")                                       # visor
for s in (-1, 1):
    r.tube([(0.1, s * 0.2, 1.32), (0.45, s * 0.24, 1.08), (0.72, s * 0.22, 0.98)], 0.07, "Dark", smooth=3)   # arms
    r.tube([(-0.25, s * 0.18, 0.98), (0.12, s * 0.27, 0.78), (0.0, s * 0.27, 0.52)], 0.09, "Dark", smooth=3)  # legs
    r.box((-0.05, s * 0.27, 1.18), (0.3, 0.02, 0.04), "Glow", rot=(0, 38, 0))             # suit line
rider, _ = r.build("CY_rider", "Cycle"); rider.parent = root

# ---- wheels: separate objects so they spin ----
wheels = []
for name, x in (("CY_wheel_rear", -WB / 2), ("CY_wheel_front", WB / 2)):
    k = W.Workshop(mats())
    k.lathe([(-TW / 2, RW * 0.55), (-TW / 2, RW), (TW / 2, RW), (TW / 2, RW * 0.55)], "Dark", sides=20, rot=(90, 0, 0))   # tire
    for sy in (-1, 1):                                                                                          # glowing hoops on both sides
        pts = [(math.cos(2 * math.pi * i / 24) * RW * 0.80, sy * (TW / 2 + 0.015), math.sin(2 * math.pi * i / 24) * RW * 0.80) for i in range(25)]
        k.tube(pts, 0.045, "Glow", sides=6)
    k.cylinder((0, 0, 0), RW * 0.55, TW * 0.6, "Trim", sides=12, rot=(90, 0, 0))                                   # hub
    for a in range(0, 360, 60):                                                                                   # spokes (show rotation)
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        k.box((ca * RW * 0.34, 0, sa * RW * 0.34), (RW * 0.36, TW * 0.7, 0.05), "Dark", rot=(0, -a, 0))
    o, _ = k.build(name, "Cycle", pos=(x, 0, RW)); o.parent = root
    wheels.append(o)

glow_mats()

# ---- light + camera (game view: from the front-below edge of the screen, looking down ~40 deg) ----
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.06, 0.1, 1); world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN")); sun.data.energy = 5.0
sun.rotation_euler = (math.radians(45), 0, math.radians(30)); scene.collection.objects.link(sun)
rim = bpy.data.objects.new("Rim", bpy.data.lights.new("Rim", "SUN")); rim.data.energy = 1.2; rim.data.color = (0.5, 0.8, 1.0)
rim.rotation_euler = (math.radians(-60), 0, math.radians(200)); scene.collection.objects.link(rim)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); scene.collection.objects.link(cam); scene.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 3.3
el = math.radians(40)
cam.location = (0, -10 * math.cos(el), 0.7 + 10 * math.sin(el))
cam.rotation_euler = (math.radians(90) - el, 0, 0)

scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = RES
scene.render.image_settings.file_format = "PNG"; scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"

# ---- 8 headings x 3 wheel frames ----
for d in range(16):
    root.rotation_euler = (0, 0, math.radians(d * 22.5))      # 0 = facing screen-right, 90 = facing away (screen-up)
    for f in range(4):
        for wh in wheels:
            wh.rotation_euler = (0, math.radians(f * 15), 0)
        scene.render.filepath = os.path.join(OUT, f"d{d}_f{f}.png")
        bpy.ops.render.render(write_still=True)
print("DONE")
