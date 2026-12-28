"""W3: builds /home/agent/team/parts/materials.blend with every SPEC material.
Run: blender -b -P build_materials.py [-- --paint F2A900]
PAINT COLOUR: change PAINT_HEX below (sRGB hex), pass --paint HEX, or edit the
RGB node labelled 'PAINT COLOUR' inside the Paint material."""
import bpy, math, sys, os

PAINT_HEX = "B4431E"        # <- body colour "Vespero Copper" (sRGB hex). Old yellow: F2A900
FLAKE_HEX = "E0703A"        # <- flake highlight colour
CARBON_TOW_MM = 5.0         # width of one carbon tow (2x2 twill)
GRILLE_CELL_MM = 14.0       # hex cell pitch of Grille_Mesh
OUT = "/home/agent/team/parts/materials.blend"

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if "--paint" in argv:
    PAINT_HEX = argv[argv.index("--paint") + 1].lstrip("#")
if "--flake" in argv:
    FLAKE_HEX = argv[argv.index("--flake") + 1].lstrip("#")

def s2l(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
def hexlin(h):
    return tuple(s2l(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)

bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- helpers
def node(nt, t, loc=(0, 0), label=None, **props):
    n = nt.nodes.new(t)
    n.location = loc
    if label:
        n.label = label
    for k, v in props.items():
        setattr(n, k, v)
    return n

def sock(s, v):
    try:
        s.default_value = v
    except TypeError:
        s.default_value = bool(v) if isinstance(v, (int, float)) else v

def inp(n, name, typ=None):
    for s in n.inputs:
        if s.name == name and (typ is None or s.type == typ) and s.enabled:
            return s
    for s in n.inputs:
        if s.name == name:
            return s
    raise KeyError(name)

def L(nt, a, b):
    nt.links.new(a, b)

def math_(nt, op, a, b=None, loc=(0, 0)):
    n = node(nt, "ShaderNodeMath", loc, operation=op)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L(nt, v, n.inputs[i])
    return n.outputs[0]

def vmath(nt, op, a, b=None, loc=(0, 0)):
    n = node(nt, "ShaderNodeVectorMath", loc, operation=op)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (tuple, list)):
            n.inputs[i].default_value = v
        else:
            L(nt, v, n.inputs[i])
    return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH", "DISTANCE") else n.outputs["Vector"]

def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_fake_user = True
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (500, 0))
    b = node(nt, "ShaderNodeBsdfPrincipled", (150, 0))
    L(nt, b.outputs[0], out.inputs["Surface"])
    return m, nt, b

def P(b, **kw):
    for k, v in kw.items():
        sock(inp(b, k.replace("_", " ")), v)

def noise_bump(nt, b, scale, strength, dist=0.0005, coat=False):
    tc = node(nt, "ShaderNodeTexCoord", (-900, -500))
    nz = node(nt, "ShaderNodeTexNoise", (-650, -500))
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6
    L(nt, tc.outputs["Object"], nz.inputs["Vector"])
    bp = node(nt, "ShaderNodeBump", (-300, -500))
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    L(nt, nz.outputs["Fac"], bp.inputs["Height"])
    L(nt, bp.outputs["Normal"], inp(b, "Normal"))
    return nz

def mix_rgb(nt, fac, a, b, loc=(0, 0)):
    n = node(nt, "ShaderNodeMix", loc, data_type="RGBA")
    L(nt, fac, n.inputs[0])
    inp(n, "A", "RGBA").default_value = a
    inp(n, "B", "RGBA").default_value = b
    return [o for o in n.outputs if o.type == "RGBA"][0]

def iface(g, name, io, typ, default=None):
    s = g.interface.new_socket(name, in_out=io, socket_type=typ)
    if default is not None:
        s.default_value = default
    return s

# ------------------------------------------------- pattern node groups (2D in, Fac/Height out)
def twill_group():
    g = bpy.data.node_groups.new("Twill_2x2", "ShaderNodeTree")
    iface(g, "Vector", "INPUT", "NodeSocketVector")
    iface(g, "Scale", "INPUT", "NodeSocketFloat", 200.0)
    iface(g, "Fac", "OUTPUT", "NodeSocketFloat")
    iface(g, "Height", "OUTPUT", "NodeSocketFloat")
    gi = node(g, "NodeGroupInput", (-1200, 0)); go = node(g, "NodeGroupOutput", (900, 0))
    sep = node(g, "ShaderNodeSeparateXYZ", (-1000, 0)); L(g, gi.outputs["Vector"], sep.inputs[0])
    x = math_(g, "MULTIPLY", sep.outputs[0], gi.outputs["Scale"], (-800, 100))
    y = math_(g, "MULTIPLY", sep.outputs[1], gi.outputs["Scale"], (-800, -100))
    ix, iy = math_(g, "FLOOR", x, loc=(-600, 200)), math_(g, "FLOOR", y, loc=(-600, 0))
    fx, fy = math_(g, "FRACT", x, loc=(-600, -200)), math_(g, "FRACT", y, loc=(-600, -400))
    k = math_(g, "FLOORED_MODULO", math_(g, "ADD", ix, iy, (-400, 100)), 4.0, (-200, 100))
    warp = math_(g, "LESS_THAN", k, 2.0, (0, 100))          # 1 = warp tow on top
    across = math_(g, "ADD", fy, math_(g, "MULTIPLY", warp, math_(g, "SUBTRACT", fx, fy, (-200, -300)), (0, -300)), (200, -300))
    h1 = math_(g, "SINE", math_(g, "MULTIPLY", across, math.pi, (400, -200)), loc=(550, -200))
    h2 = math_(g, "SINE", math_(g, "MULTIPLY", across, 14 * math.pi, (400, -400)), loc=(550, -400))
    h = math_(g, "MULTIPLY_ADD", h2, 0.12, (700, -300))
    L(g, h1, h.node.inputs[2])
    L(g, warp, go.inputs["Fac"]); L(g, h, go.inputs["Height"])
    return g

def hex_group():
    g = bpy.data.node_groups.new("Hex_Holes", "ShaderNodeTree")
    iface(g, "Vector", "INPUT", "NodeSocketVector")
    iface(g, "Scale", "INPUT", "NodeSocketFloat", 70.0)
    iface(g, "Fac", "OUTPUT", "NodeSocketFloat")      # 1 = solid, 0 = hole
    iface(g, "Height", "OUTPUT", "NodeSocketFloat")
    gi = node(g, "NodeGroupInput", (-1400, 0)); go = node(g, "NodeGroupOutput", (900, 0))
    r = (1.0, math.sqrt(3), 0.0); h = (0.5, math.sqrt(3) / 2, 0.0)
    sep = node(g, "ShaderNodeSeparateXYZ", (-1250, 0)); L(g, gi.outputs["Vector"], sep.inputs[0])
    cmb = node(g, "ShaderNodeCombineXYZ", (-1100, 0))
    L(g, sep.outputs[0], cmb.inputs[0]); L(g, sep.outputs[1], cmb.inputs[1])
    p = vmath(g, "SCALE", cmb.outputs[0], None, (-950, 0))
    L(g, gi.outputs["Scale"], p.node.inputs["Scale"])
    p = vmath(g, "ADD", p, (1000.0, 1000 * math.sqrt(3), 0.0), (-800, 0))
    a = vmath(g, "SUBTRACT", vmath(g, "MODULO", p, r, (-600, 150)), h, (-450, 150))
    b = vmath(g, "SUBTRACT", vmath(g, "MODULO", vmath(g, "SUBTRACT", p, h, (-750, -150)), r, (-600, -150)), h, (-450, -150))
    sel = math_(g, "LESS_THAN", vmath(g, "DOT_PRODUCT", a, a, (-300, 150)), vmath(g, "DOT_PRODUCT", b, b, (-300, -150)), (-150, 0))
    d = vmath(g, "SUBTRACT", a, b, (-150, -250))
    ds = vmath(g, "SCALE", d, None, (0, -250)); L(g, sel, ds.node.inputs["Scale"])
    gv = vmath(g, "ADD", b, ds, (150, -150))
    ab = vmath(g, "ABSOLUTE", gv, None, (300, -150))
    hd1 = vmath(g, "DOT_PRODUCT", ab, (0.5, math.sqrt(3) / 2, 0.0), (450, -50))
    sx = node(g, "ShaderNodeSeparateXYZ", (450, -250)); L(g, ab, sx.inputs[0])
    hd = math_(g, "MAXIMUM", hd1, sx.outputs[0], (600, -100))
    mr = node(g, "ShaderNodeMapRange", (750, 0)); L(g, hd, mr.inputs["Value"])
    mr.inputs["From Min"].default_value = 0.40; mr.inputs["From Max"].default_value = 0.44
    L(g, mr.outputs["Result"], go.inputs["Fac"]); L(g, mr.outputs["Result"], go.inputs["Height"])
    return g

def triplanar(nt, group, scale, loc=(-1400, 0), sharp=3):
    """Box-projects a 2D pattern group in object space, blending by normal. Returns (fac, height)."""
    x0, y0 = loc
    tc = node(nt, "ShaderNodeTexCoord", (x0, y0))
    sep = node(nt, "ShaderNodeSeparateXYZ", (x0 + 200, y0)); L(nt, tc.outputs["Object"], sep.inputs[0])
    w = vmath(nt, "ABSOLUTE", tc.outputs["Normal"], None, (x0 + 200, y0 - 300))
    for i in range(sharp):
        w = vmath(nt, "MULTIPLY", w, w, (x0 + 350 + 120 * i, y0 - 300))
    ws = node(nt, "ShaderNodeSeparateXYZ", (x0 + 800, y0 - 300)); L(nt, w, ws.inputs[0])
    projs = [(1, 2), (0, 2), (0, 1)]   # X-facing uses (Y,Z) ...
    facs, hts = [], []
    for i, (u, v) in enumerate(projs):
        c = node(nt, "ShaderNodeCombineXYZ", (x0 + 400, y0 + 200 - 200 * i))
        L(nt, sep.outputs[u], c.inputs[0]); L(nt, sep.outputs[v], c.inputs[1])
        gn = node(nt, "ShaderNodeGroup", (x0 + 600, y0 + 200 - 200 * i)); gn.node_tree = group
        gn.inputs["Scale"].default_value = scale
        L(nt, c.outputs[0], gn.inputs["Vector"])
        facs.append(math_(nt, "MULTIPLY", gn.outputs["Fac"], ws.outputs[i], (x0 + 850, y0 + 300 - 200 * i)))
        hts.append(math_(nt, "MULTIPLY", gn.outputs["Height"], ws.outputs[i], (x0 + 850, y0 + 200 - 200 * i)))
    tot = math_(nt, "ADD", math_(nt, "ADD", ws.outputs[0], ws.outputs[1], (x0 + 1000, y0 - 300)), ws.outputs[2], (x0 + 1150, y0 - 300))
    def blend(lst, yy):
        s = math_(nt, "ADD", math_(nt, "ADD", lst[0], lst[1], (x0 + 1000, yy)), lst[2], (x0 + 1150, yy))
        return math_(nt, "DIVIDE", s, tot, (x0 + 1300, yy))
    return blend(facs, y0 + 100), blend(hts, y0 - 100)

# ---------------------------------------------------------------- materials
TWILL = twill_group()
HEX = hex_group()

# Paint: metallic orange-yellow with clearcoat and noise-driven flakes
m, nt, b = new_mat("Paint")
fr = node(nt, "NodeFrame", (-450, 350), label="PAINT COLOUR: edit this RGB node (or PAINT_HEX in build_materials.py)")
rgb = node(nt, "ShaderNodeRGB", (-400, 300), label="PAINT COLOUR"); rgb.parent = fr
rgb.outputs[0].default_value = hexlin(PAINT_HEX)
frgb = node(nt, "ShaderNodeRGB", (-400, 100), label="FLAKE COLOUR"); frgb.parent = fr
frgb.outputs[0].default_value = hexlin(FLAKE_HEX)
P(b, Metallic=0.8, Roughness=0.30, Coat_Weight=1.0, Coat_Roughness=0.03, Coat_IOR=1.5)
tc = node(nt, "ShaderNodeTexCoord", (-1100, -200))
vor = node(nt, "ShaderNodeTexVoronoi", (-900, -200), label="metal flakes")
vor.inputs["Scale"].default_value = 3000.0
L(nt, tc.outputs["Object"], vor.inputs["Vector"])
fl = vmath(nt, "SUBTRACT", vor.outputs["Color"], (0.5, 0.5, 0.5), (-700, -200))
fl = vmath(nt, "SCALE", fl, None, (-550, -200)); fl.node.inputs["Scale"].default_value = 0.10
geo = node(nt, "ShaderNodeNewGeometry", (-700, -450))
fn = vmath(nt, "NORMALIZE", vmath(nt, "ADD", fl, geo.outputs["Normal"], (-400, -300)), None, (-250, -300))
L(nt, fn, inp(b, "Normal"))            # flakes under the coat; Coat Normal stays smooth
# about 1 in 4 flakes takes the brighter flake colour
fsep = node(nt, "ShaderNodeSeparateColor", (-700, 50)); L(nt, vor.outputs["Color"], fsep.inputs[0])
fmr = node(nt, "ShaderNodeMapRange", (-550, 50)); L(nt, fsep.outputs[0], fmr.inputs["Value"])
fmr.inputs["From Min"].default_value = 0.75; fmr.inputs["From Max"].default_value = 0.76
fmr.inputs["To Max"].default_value = 0.85
pmix = node(nt, "ShaderNodeMix", (-200, 250), data_type="RGBA")
L(nt, fmr.outputs["Result"], pmix.inputs[0])
L(nt, rgb.outputs[0], inp(pmix, "A", "RGBA")); L(nt, frgb.outputs[0], inp(pmix, "B", "RGBA"))
L(nt, [o for o in pmix.outputs if o.type == "RGBA"][0], inp(b, "Base Color"))

# Paint_Black: gloss black, same clearcoat
m, nt, b = new_mat("Paint_Black")
P(b, Base_Color=(0.004, 0.004, 0.005, 1), Metallic=0.3, Roughness=0.3, Coat_Weight=1.0, Coat_Roughness=0.03)

for name, col in (("Glass", (0.80, 0.83, 0.83, 1)), ("Glass_Tinted", (0.12, 0.13, 0.14, 1))):
    m, nt, b = new_mat(name)
    P(b, Base_Color=col, Roughness=0.0, IOR=1.45, Transmission_Weight=1.0, Thin_Wall=True)

m, nt, b = new_mat("Chrome")
P(b, Base_Color=(0.90, 0.90, 0.92, 1), Metallic=1.0, Roughness=0.03)

m, nt, b = new_mat("Black_Plastic")
P(b, Base_Color=(0.018, 0.018, 0.019, 1), Roughness=0.55, Specular_IOR_Level=0.4)
noise_bump(nt, b, 900.0, 0.08)

m, nt, b = new_mat("Black_Gloss")
P(b, Base_Color=(0.008, 0.008, 0.009, 1), Roughness=0.08, Coat_Weight=1.0, Coat_Roughness=0.03)

# Carbon: procedural 2x2 twill, box-projected, clearcoated
m, nt, b = new_mat("Carbon")
fac, ht = triplanar(nt, TWILL, 1000.0 / CARBON_TOW_MM)
col = mix_rgb(nt, fac, (0.010, 0.010, 0.011, 1), (0.045, 0.045, 0.048, 1), (-50, 250))
L(nt, col, inp(b, "Base Color"))
rough = node(nt, "ShaderNodeMapRange", (-50, 100)); L(nt, fac, rough.inputs["Value"])
rough.inputs["To Min"].default_value = 0.45; rough.inputs["To Max"].default_value = 0.25
L(nt, rough.outputs["Result"], inp(b, "Roughness"))
bp = node(nt, "ShaderNodeBump", (-50, -150)); L(nt, ht, bp.inputs["Height"])
bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.0004
L(nt, bp.outputs["Normal"], inp(b, "Normal"))
P(b, Metallic=0.35, Coat_Weight=1.0, Coat_Roughness=0.02)

m, nt, b = new_mat("Rubber")
P(b, Base_Color=(0.035, 0.035, 0.037, 1), Roughness=0.8, Specular_IOR_Level=0.3)
noise_bump(nt, b, 600.0, 0.06)

# Rim: satin graphite, lightly brushed
m, nt, b = new_mat("Rim")
P(b, Base_Color=(0.10, 0.105, 0.11, 1), Metallic=1.0, Roughness=0.28, Anisotropic=0.4, Coat_Weight=0.3, Coat_Roughness=0.1)
tg = node(nt, "ShaderNodeTangent", (-300, -300), direction_type="RADIAL", axis="X")
L(nt, tg.outputs[0], inp(b, "Tangent"))

# Brake_Disc: turned steel, anisotropic around the axle (X)
m, nt, b = new_mat("Brake_Disc")
P(b, Base_Color=(0.42, 0.42, 0.43, 1), Metallic=1.0, Roughness=0.22, Anisotropic=0.85)
tg = node(nt, "ShaderNodeTangent", (-300, -300), direction_type="RADIAL", axis="X")
L(nt, tg.outputs[0], inp(b, "Tangent"))
nz = node(nt, "ShaderNodeTexNoise", (-500, 100)); nz.inputs["Scale"].default_value = 60
mr = node(nt, "ShaderNodeMapRange", (-300, 100)); L(nt, nz.outputs["Fac"], mr.inputs["Value"])
mr.inputs["To Min"].default_value = 0.18; mr.inputs["To Max"].default_value = 0.32
L(nt, mr.outputs["Result"], inp(b, "Roughness"))

m, nt, b = new_mat("Caliper")
P(b, Base_Color=(0.78, 0.30, 0.0, 1), Roughness=0.25, Coat_Weight=1.0, Coat_Roughness=0.04)   # yellow, contrast to copper

m, nt, b = new_mat("Head_Light_Lens")
P(b, Base_Color=(1, 1, 1, 1), Roughness=0.02, IOR=1.49, Transmission_Weight=1.0, Thin_Wall=True)

m, nt, b = new_mat("Tail_Light_Lens")
P(b, Base_Color=(0.85, 0.02, 0.015, 1), Roughness=0.04, IOR=1.49, Transmission_Weight=1.0, Thin_Wall=True)

m, nt, b = new_mat("Head_Light_Emit")
P(b, Base_Color=(1, 1, 1, 1), Emission_Color=(1.0, 0.97, 0.93, 1), Emission_Strength=15.0, Roughness=0.3)

m, nt, b = new_mat("Tail_Light_Emit")
P(b, Base_Color=(0.6, 0.01, 0.01, 1), Emission_Color=(1.0, 0.02, 0.01, 1), Emission_Strength=25.0, Roughness=0.3)

# Grille_Mesh: black with procedural hex holes (alpha) and edge bump
m, nt, b = new_mat("Grille_Mesh")
fac, ht = triplanar(nt, HEX, 1000.0 / GRILLE_CELL_MM, sharp=4)
L(nt, fac, inp(b, "Alpha"))
P(b, Base_Color=(0.012, 0.012, 0.013, 1), Roughness=0.4, Metallic=0.2)
bp = node(nt, "ShaderNodeBump", (-50, -150)); L(nt, ht, bp.inputs["Height"])
bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.001
L(nt, bp.outputs["Normal"], inp(b, "Normal"))
try:
    m.surface_render_method = "DITHERED"
except Exception:
    pass

# Interior: cognac leather (D11, #6B3A22) with a slight sheen and fine grain
m, nt, b = new_mat("Interior")
P(b, Base_Color=hexlin("6B3A22"), Roughness=0.5, Specular_IOR_Level=0.45,
  Sheen_Weight=0.25, Sheen_Roughness=0.35, Sheen_Tint=(1.0, 0.85, 0.7, 1))
noise_bump(nt, b, 900.0, 0.12)

# ---------------------------------------------------------------- check and save
SPEC = ["Paint", "Paint_Black", "Glass", "Glass_Tinted", "Chrome", "Black_Plastic", "Black_Gloss",
        "Carbon", "Rubber", "Rim", "Brake_Disc", "Caliper", "Head_Light_Lens", "Head_Light_Emit",
        "Tail_Light_Lens", "Tail_Light_Emit", "Grille_Mesh", "Interior"]
missing = [n for n in SPEC if n not in bpy.data.materials]
assert not missing, missing
for n in SPEC:
    bpy.data.materials[n].use_fake_user = True
bpy.data.materials["Paint"].diffuse_color = hexlin(PAINT_HEX)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT, len(SPEC), "materials, paint", PAINT_HEX, "flake", FLAKE_HEX)
