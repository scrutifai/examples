# Vespero V12 body shell builder (W1).  Run: blender -b -P build_body.py
# Car faces -Y, width along X, Z up, meters.  Car's LEFT side = +X.
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

PARTS = '/home/agent/team/parts'
BLEND = os.path.join(PARTS, 'body.blend')
SOCKETS = os.path.join(PARTS, 'body_sockets.json')

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
print('[body] start')

# ---------------------------------------------------------------- materials (placeholders, SPEC names)
MAT_DEF = {
    'Paint':         dict(color=(0.32, 0.015, 0.008, 1), metallic=0.3, rough=0.25, coat=1.0),
    'Paint_Black':   dict(color=(0.012, 0.012, 0.014, 1), metallic=0.2, rough=0.3, coat=1.0),
    'Glass_Tinted':  dict(color=(0.35, 0.37, 0.40, 1), rough=0.02, trans=1.0),
    'Black_Plastic': dict(color=(0.018, 0.018, 0.018, 1), rough=0.6),
    'Grille_Mesh':   dict(color=(0.03, 0.03, 0.03, 1), metallic=0.6, rough=0.45),
    'Black_Gloss':   dict(color=(0.006, 0.006, 0.007, 1), rough=0.08, coat=1.0),
    'Carbon':        dict(color=(0.035, 0.035, 0.04, 1), rough=0.3, coat=1.0),
    'Interior':      dict(color=(0.05, 0.04, 0.035, 1), rough=0.75),
}

def mat(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    d = MAT_DEF[name]
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    def s(k, v):
        if k in b.inputs:
            b.inputs[k].default_value = v
    s('Base Color', d['color']); s('Metallic', d.get('metallic', 0.0)); s('Roughness', d.get('rough', 0.5))
    if 'coat' in d:
        s('Coat Weight', d['coat']); s('Coat Roughness', 0.03)
    if 'trans' in d:
        s('Transmission Weight', d['trans']); s('IOR', 1.5)
    m.diffuse_color = d['color']
    return m

col = bpy.data.collections.new('Body')
scene.collection.children.link(col)

def new_obj(name, me, mats):
    o = bpy.data.objects.new(name, me)
    col.objects.link(o)
    for mn in mats:
        o.data.materials.append(mat(mn))
    return o

def bm_to_obj(bm, name, mats):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    return new_obj(name, me, mats)

# ---------------------------------------------------------------- loft table
# y, region, zb, wr, w, zm, ws, zs, wf, zf, zt [, greenhouse (wb, zbelt, wa, za, wi, zi)]
#  zb bottom | wr rocker half-width | w,zm side facet line | ws,zs shoulder crease
#  wf,zf ledge / fender inner edge | zt centerline top (H rows: computed V-hood)
# regions: N nose cap, H hood, C cabin, D rear deck, T tail cap
STA = [
    (-2.45, 'N', .165, .640, .740, .235, .745, .285, .600, .293, .305),
    (-2.41, 'H', .148, .760, .850, .270, .855, .330, .700, .340, .0),
    (-2.33, 'H', .145, .830, .915, .300, .915, .385, .730, .395, .0),
    (-2.20, 'H', .135, .860, .955, .330, .950, .455, .740, .468, .0),
    (-2.00, 'H', .128, .875, .975, .360, .970, .550, .745, .565, .0),
    (-1.75, 'H', .125, .880, .990, .400, .985, .680, .745, .695, .0),
    (-1.52, 'H', .125, .880, 1.00, .420, .990, .755, .745, .770, .0),
    (-1.35, 'H', .125, .880, 1.00, .430, .990, .770, .745, .785, .0),
    (-1.15, 'H', .125, .875, .995, .445, .985, .775, .760, .790, .0),
    (-0.92, 'C', .125, .870, .975, .470, .975, .778, .850, .790, .783, (.830, .790, .780, .790, .700, .782)),
    (-0.68, 'C', .125, .865, .965, .480, .968, .780, .860, .793, .890, (.845, .797, .735, .820, .670, .860)),
    (-0.42, 'C', .125, .865, .960, .500, .965, .785, .865, .800, .990, (.850, .805, .690, .925, .635, .955)),
    (-0.12, 'C', .125, .865, .955, .530, .965, .800, .870, .815, 1.090, (.855, .820, .655, 1.040, .605, 1.065)),
    ( 0.18, 'C', .125, .865, .950, .580, .968, .830, .875, .845, 1.106, (.860, .850, .650, 1.065, .600, 1.085)),
    ( 0.46, 'C', .125, .865, .945, .640, .975, .862, .885, .875, 1.090, (.870, .882, .655, 1.055, .605, 1.070)),
    ( 0.72, 'C', .125, .870, .960, .640, .975, .875, .890, .885, 1.020, (.870, .890, .700, .990, .630, 1.005)),
    ( 0.98, 'D', .125, .880, .985, .600, .955, .875, .870, .885, .900),
    ( 1.25, 'D', .125, .890, 1.015, .550, .940, .865, .850, .872, .855),
    ( 1.52, 'D', .125, .890, 1.015, .530, .930, .845, .835, .852, .820),
    ( 1.80, 'D', .135, .885, 1.000, .530, .915, .815, .820, .820, .790),
    ( 2.05, 'D', .170, .875, .975, .540, .890, .785, .800, .788, .765),
    ( 2.24, 'D', .235, .860, .945, .550, .860, .765, .780, .768, .750),
    ( 2.33, 'T', .300, .800, .885, .570, .830, .750, .760, .752, .745),
]
NP = 18
K_WS0, K_WS1 = 9, 12      # windscreen faces between stations 9..12, rows 14-16
K_SG0, K_SG1 = 10, 14     # side glass, rows 11-12
K_RW0, K_RW1 = 14, 15     # rear window, rows 14-16
CORNERS = [(9, 14), (12, 14), (10, 11), (10, 13), (14, 11), (14, 13), (14, 14), (15, 14)]
DY = {(14, 11): 0.12, (14, 12): 0.06}   # rake the side-window rear edge
RATIO = (1.0, .965, .93, .84, .52, .25, 0.0)
COVE = {9: .02, 10: .04, 11: .045, 12: .045, 13: .045, 14: .04, 15: .025}   # concave lower-door cove

def hood_center(y):   # straight wedge line nose -> windscreen base
    return .305 + (.800 - .305) * (y + 2.45) / 1.53

def profile(row, k=0):
    y, reg, zb, wr, w, zm, ws, zs, wf, zf, zt = row[:11]
    gh = row[11] if len(row) > 11 else None
    P = [(0.0, zb), (0.40 * wr, zb), (0.75 * wr, zb), (wr - 0.035, zb + 0.004)]
    z4 = zb + min(0.045, 0.25 * (zm - zb))
    P.append((wr, z4))                                               # 4 rocker
    P.append((wr + 0.5 * (w - wr) + 0.004 - COVE.get(k, 0.0), z4 + 0.55 * (zm - z4)))   # 5 lower facet / cove
    P.append((w, zm))                                                # 6 side facet crease
    P.append((w + 0.55 * (ws - w) + 0.003, zm + 0.55 * (zs - zm)))  # 7 upper facet
    P.append((ws, zs))                                               # 8 shoulder crease
    P.append((ws - 0.45 * (ws - wf), zs + 0.6 * (zf - zs) + 0.003))  # 9 shoulder top
    P.append((wf, zf))                                               # 10 ledge / fender inner edge
    if gh is None:
        if reg == 'H':
            wb, zbelt = wf - 0.025, zf - 0.022
            line = hood_center(y)
            zc = line + 0.35 * (zbelt - line)
        elif reg == 'N':
            wb, zbelt, zc = wf - 0.025, zf - 0.006, zt
        else:
            wb, zbelt, zc = wf - 0.03, zf - 0.008, zt
        for r in RATIO:
            P.append((wb * r, zc + (zbelt - zc) * r))
    else:
        wb, zbelt, wa, za, wi, zi = gh
        P += [(wb, zbelt), (0.5 * (wb + wa) + 0.008, 0.5 * (zbelt + za)), (wa, za), (wi, zi),
              (wi * 0.62, zi + 0.75 * (zt - zi)), (wi * 0.30, zi + 0.97 * (zt - zi)), (0.0, zt)]
    assert len(P) == NP
    return P

S = []
for k, row in enumerate(STA):
    y, reg, zb = row[0], row[1], row[2]
    P = profile(row, k)
    ztop = P[-1][1]
    pts = []
    for i, (x, z) in enumerate(P):
        f = (ztop - z) / (ztop - zb)
        dy = 0.05 * f if reg == 'N' else (-0.04 * f if reg == 'T' else 0.0)
        dy += DY.get((k, i), 0.0)
        pts.append(Vector((x, y + dy, z)))
    S.append(pts)
NK = len(S)

def is_window(k, i):
    if K_WS0 <= k < K_WS1 and 14 <= i <= 16: return 'ws'
    if K_SG0 <= k < K_SG1 and 11 <= i <= 12: return 'sg'
    if K_RW0 <= k < K_RW1 and 14 <= i <= 16: return 'rw'
    return None

def row_crease(k, i):
    reg = STA[k][1]
    if i in (6, 8): return 1.0
    if i == 4: return 0.8
    if i == 10: return 1.0
    if i == 11 and reg == 'H': return 0.8
    if i == 17 and reg == 'H': return 1.0
    if i == 17 and reg == 'D': return 0.7
    if i in (13, 14) and reg == 'C': return 0.9
    return 0.0

def build_shell():
    bm = bmesh.new()
    cl = bm.edges.layers.float.new('crease_edge')
    vl = bm.verts.layers.float.new('crease_vert')
    V = [[bm.verts.new(p) for p in pts] for pts in S]
    for (k, i) in CORNERS:
        V[k][i][vl] = 1.0
    for k in range(NK - 1):
        for i in range(NP - 1):
            if is_window(k, i):
                continue
            f = bm.faces.new((V[k][i], V[k + 1][i], V[k + 1][i + 1], V[k][i + 1]))
            f.material_index = 1 if i <= 2 else 0
    for i in range(8):
        bm.faces.new((V[0][i], V[0][i + 1], V[0][16 - i], V[0][17 - i]))
        bm.faces.new((V[-1][17 - i], V[-1][16 - i], V[-1][i + 1], V[-1][i]))
    def setc(e, c):
        e[cl] = c
        if c >= 0.99:
            e.smooth = False
    for k in range(NK - 1):
        for i in range(NP):
            e = bm.edges.get((V[k][i], V[k + 1][i]))
            if e:
                setc(e, min(row_crease(k, i), row_crease(k + 1, i)))
    for k in range(NK):
        for i in range(NP - 1):
            e = bm.edges.get((V[k][i], V[k][i + 1]))
            if not e: continue
            c = 0.0
            if k in (0, NK - 1): c = 1.0
            elif k == K_WS0 and 10 <= i <= 16: c = 0.9
            elif k == K_RW1 + 1 and 13 <= i <= 16: c = 0.7
            setc(e, c)
    for f in bm.faces:
        f.smooth = True
    o = bm_to_obj(bm, 'Body_Shell', ['Paint', 'Black_Plastic', 'Paint_Black', 'Black_Plastic'])
    m = o.modifiers.new('Mirror', 'MIRROR'); m.use_axis[0] = True; m.use_clip = True
    m.use_mirror_merge = True; m.merge_threshold = 0.0005
    m = o.modifiers.new('Solidify', 'SOLIDIFY'); m.thickness = 0.012; m.offset = -1.0
    m.use_rim = True; m.use_even_offset = True; m.use_quality_normals = True
    m.material_offset = 1; m.material_offset_rim = 0
    m.edge_crease_outer = 1.0; m.edge_crease_inner = 0.5; m.edge_crease_rim = 0.0
    m = o.modifiers.new('Subdivision', 'SUBSURF'); m.levels = 1; m.render_levels = 3
    m.use_creases = True; m.quality = 3
    return o

def build_glass():
    bm = bmesh.new()
    vl = bm.verts.layers.float.new('crease_vert')
    cache = {}
    def vv(k, i):
        if (k, i) not in cache:
            v = bm.verts.new(S[k][i])
            if (k, i) in CORNERS: v[vl] = 1.0
            cache[(k, i)] = v
        return cache[(k, i)]
    for k in range(NK - 1):
        for i in range(NP - 1):
            if is_window(k, i):
                f = bm.faces.new((vv(k, i), vv(k + 1, i), vv(k + 1, i + 1), vv(k, i + 1)))
                f.smooth = True
    o = bm_to_obj(bm, 'Body_Glass', ['Glass_Tinted'])
    m = o.modifiers.new('Mirror', 'MIRROR'); m.use_axis[0] = True; m.use_mirror_merge = True; m.merge_threshold = 0.0005
    m = o.modifiers.new('Subdivision', 'SUBSURF'); m.levels = 1; m.render_levels = 3; m.quality = 3
    m = o.modifiers.new('Inset', 'DISPLACE'); m.direction = 'NORMAL'; m.mid_level = 0.0; m.strength = -0.005
    m = o.modifiers.new('Thickness', 'SOLIDIFY'); m.thickness = 0.004; m.offset = -1.0
    return o

shell = build_shell()
glass = build_glass()
print('[body] shell + glass built')

# ---------------------------------------------------------------- generic geometry helpers
def ray(o, origin, direction):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg)
    ok, loc, nor, _ = oe.ray_cast(Vector(origin), Vector(direction).normalized())
    return (loc, nor) if ok else (None, None)

def to3(axis, u, v, a):
    # axis 'x': poly (u,v)=(y,z) at x=a ; 'y': (x,z) at y=a ; 'z': (x,y) at z=a
    if axis == 'x': return Vector((a, u, v))
    if axis == 'y': return Vector((u, a, v))
    return Vector((u, v, a))

def prism(bm, poly, axis, a0, a1, mat_idx=0):
    """Closed prism: polygon in the plane normal to axis, extruded from a0 to a1."""
    b = [bm.verts.new(to3(axis, u, v, a0)) for (u, v) in poly]
    t = [bm.verts.new(to3(axis, u, v, a1)) for (u, v) in poly]
    fs = [bm.faces.new(b), bm.faces.new(t)]
    n = len(poly)
    for j in range(n):
        fs.append(bm.faces.new((b[j], b[(j + 1) % n], t[(j + 1) % n], t[j])))
    for f in fs:
        f.material_index = mat_idx; f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=fs)

def densify(poly, step=0.03, closed=True):
    out = []
    n = len(poly)
    for j in range(n if closed else n - 1):
        p, q = Vector(poly[j]), Vector(poly[(j + 1) % n])
        m = max(1, int((q - p).length / step))
        for s in range(m):
            out.append(tuple(p.lerp(q, s / m)))
    if not closed:
        out.append(tuple(poly[-1]))
    return out

def surface_hit(axis, sgn, u, v):
    """Surface coordinate along axis, ray coming from outside (sgn = +1 from +axis side)."""
    if axis == 'x':  origin, d = (sgn * 2.5, u, v), (-sgn, 0, 0)
    elif axis == 'y': origin, d = (u, sgn * 4.0, v), (0, -sgn, 0)
    else:            origin, d = (u, v, 3.0), (0, 0, -1)
    loc, nor = ray(shell, origin, d)
    if loc is None: return None, None
    return ({'x': loc.x, 'y': loc.y, 'z': loc.z}[axis], nor)

def offset_poly(poly, d):
    """Miter offset of a closed polygon, outward by d."""
    n = len(poly)
    area = sum(poly[j][0] * poly[(j + 1) % n][1] - poly[(j + 1) % n][0] * poly[j][1] for j in range(n))
    sg = 1 if area > 0 else -1
    out = []
    for j in range(n):
        p0, p1, p2 = Vector(poly[j - 1]), Vector(poly[j]), Vector(poly[(j + 1) % n])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((e1.y, -e1.x)) * sg, Vector((e2.y, -e2.x)) * sg
        m = n1 + n2
        k = d / max(0.3, (1 + n1.dot(n2)))
        out.append(tuple(p1 + m * k))
    return out

def recess(bm, poly, axis, sgn, depth, grow=0.006, floor_mat=0, wall_mat=0, floor_off=None, top_off=0.004, holes=None):
    """Open box behind a hole: walls follow the polygon from 4 mm under the outer
    surface down to a floor `depth` deeper.  Polygon grown slightly so the walls hide in the shell rim."""
    dp = densify(offset_poly(poly, grow))
    top, bot = [], []
    for (u, v) in dp:
        s, _ = surface_hit(axis, sgn, u, v)
        if s is None: s = sgn * 0.5
        top.append(bm.verts.new(to3(axis, u, v, s - sgn * top_off)))
        bot.append(bm.verts.new(to3(axis, u, v, s - sgn * depth)))
    n = len(dp)
    for j in range(n):
        f = bm.faces.new((top[j], top[(j + 1) % n], bot[(j + 1) % n], bot[j]))
        f.material_index = wall_mat; f.smooth = False
    if not holes:
        f = bm.faces.new(bot); f.material_index = floor_mat
    else:
        edges = [bm.edges.get((bot[j], bot[(j + 1) % n])) or bm.edges.new((bot[j], bot[(j + 1) % n])) for j in range(n)]
        for hp in holes:
            hv = []
            for (u, v) in densify(hp):
                sh, _ = surface_hit(axis, sgn, u, v)
                hv.append(bm.verts.new(to3(axis, u, v, (sh if sh is not None else sgn * 0.5) - sgn * depth)))
            edges += [bm.edges.new((hv[j], hv[(j + 1) % len(hv)])) for j in range(len(hv))]
        nrm = to3(axis, 0, 0, sgn)
        res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges, normal=nrm)
        for f in [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]:
            f.material_index = floor_mat
    if floor_off:   # secondary grille plane a bit behind the opening
        g = [bm.verts.new(to3(axis, u, v, ((top[j].co.x, top[j].co.y, top[j].co.z)[' xyz'.index(axis) - 1]) - sgn * floor_off))
             for j, (u, v) in enumerate(dp)]
        f = bm.faces.new(g); f.material_index = 1

# ---------------------------------------------------------------- cutouts (one hidden cutter object)
FRONT = dict(y=-1.350, z=0.343, R=0.343, xin=0.70, a=0.20)
REAR = dict(y=1.350, z=0.367, R=0.367, xin=0.66, a=0.22)

def arch_poly(A, grow=0.0):
    R, zc, a = A['R'] + grow, A['z'], A['a'] + grow * 0.5
    s = R + 0.05
    top = R + 0.03
    return [(A['y'] - s, -zc - 0.06), (A['y'] - s, zc * 0 + 0.10 + zc), (A['y'] - a, zc + top),
            (A['y'] + a, zc + top), (A['y'] + s, 0.10 + zc), (A['y'] + s, -zc - 0.06)]

def hexagon(cx, cy, L, W):   # elongated pointed hexagon, long axis = 2nd coord
    return [(cx, cy - L / 2), (cx + W / 2, cy - L / 2 + W * 0.5), (cx + W / 2, cy + L / 2 - W * 0.5),
            (cx, cy + L / 2), (cx - W / 2, cy + L / 2 - W * 0.5), (cx - W / 2, cy - L / 2 + W * 0.5)]

def y_shape(c, arms, h):
    """Y-shaped outline: c center, arms = [(angle_deg, length)], h = half arm width (ccw polygon)."""
    arms = sorted(arms)
    c = Vector(c); pts = []
    for j, (ang, L) in enumerate(arms):
        d = Vector((math.cos(math.radians(ang)), math.sin(math.radians(ang))))
        n = Vector((-d.y, d.x))
        pts += [tuple(c + d * L - n * h), tuple(c + d * L + n * h)]
        ang2 = arms[(j + 1) % len(arms)][0]
        d2 = Vector((math.cos(math.radians(ang2)), math.sin(math.radians(ang2))))
        delta = math.radians((ang2 - ang) % 360)
        pts.append(tuple(c + (d + d2).normalized() * (h / math.sin(delta / 2))))
    return pts

SIDE_INTAKE = [(0.26, 0.40), (0.78, 0.40), (0.84, 0.62), (0.40, 0.62)]          # (y, z)
FENDER_SCOOP = hexagon(0.905, 1.02, 0.36, 0.085)                                  # (x, y) from above
HOOD_VENT = hexagon(0.30, -1.80, 0.34, 0.12)                                     # (x, y) from above
HL_CENTER = (0.755, -2.215)
HEADLIGHT = y_shape(HL_CENTER, [(232, 0.17), (300, 0.13), (78, 0.21)], 0.040)    # Y, (x, y) from above
NOSE_SLOT = [(-0.48, 0.212), (0.48, 0.212), (0.44, 0.262), (-0.44, 0.262)]       # (x, z) front fascia
NOSE_SIDE = [(0.55, 0.212), (0.72, 0.212), (0.70, 0.262), (0.57, 0.262)]
TL_DZ = -0.14
TAIL_LAMP = [(0.308, 0.779), (0.314, 0.803), (0.606, 0.806), (0.796, 0.840), (0.833, 0.830), (0.678, 0.792),
             (0.816, 0.752), (0.785, 0.740), (0.606, 0.776)]
TAIL_LAMP = [(x, z + TL_DZ) for (x, z) in TAIL_LAMP]                                 # (x, z) rear face
TAIL_STRIP = [(-0.31, 0.785 + TL_DZ), (0.31, 0.785 + TL_DZ), (0.31, 0.797 + TL_DZ), (-0.31, 0.797 + TL_DZ)]
TAIL_BAND = [(-0.845, 0.62), (-0.815, 0.585), (0.815, 0.585), (0.845, 0.62), (0.845, 0.68), (0.815, 0.715), (-0.815, 0.715), (-0.845, 0.68)]
LOUVRE = [(-0.40, 1.22), (0.40, 1.22), (0.46, 1.40), (0.46, 1.80), (0.40, 1.98), (-0.40, 1.98), (-0.46, 1.80), (-0.46, 1.40)]
EXHAUST = [(-0.125, 0.40), (-0.09, 0.35), (0.09, 0.35), (0.125, 0.40), (0.09, 0.45), (-0.09, 0.45)]

def mirror_x(poly):   # for polygons whose first coord is x
    return [(-u, v) for (u, v) in reversed(poly)]

cut_bm = bmesh.new()
for A in (FRONT, REAR):
    for sx in (1, -1):
        prism(cut_bm, arch_poly(A), 'x', sx * A['xin'], sx * 1.5, 0)
for sx in (1, -1):
    prism(cut_bm, SIDE_INTAKE, 'x', sx * 0.70, sx * 1.4, 1)
for poly in (FENDER_SCOOP, mirror_x(FENDER_SCOOP)):
    prism(cut_bm, poly, 'z', 0.80, 1.6, 1)
for poly in (HOOD_VENT, mirror_x(HOOD_VENT)):
    prism(cut_bm, poly, 'z', 0.40, 1.6, 1)
for poly in (HEADLIGHT, mirror_x(HEADLIGHT)):
    prism(cut_bm, poly, 'z', 0.30, 1.6, 1)
for poly in (NOSE_SLOT, NOSE_SIDE, mirror_x(NOSE_SIDE)):
    prism(cut_bm, poly, 'y', -2.9, -2.25, 1)
prism(cut_bm, EXHAUST, 'y', 2.10, 2.9, 1)
# one band cutter only: the lamps and the strip lie inside it, and overlapping cutter
# volumes would cancel each other in the Manifold boolean
prism(cut_bm, TAIL_BAND, 'y', 2.20, 2.9, 1)
prism(cut_bm, LOUVRE, 'z', 0.60, 1.6, 1)
cutter = bm_to_obj(cut_bm, 'Body_Cutter', ['Paint', 'Black_Plastic'])
cutter.display_type = 'WIRE'; cutter.hide_render = True

bmod = shell.modifiers.new('Cutouts', 'BOOLEAN')
bmod.operation = 'DIFFERENCE'; bmod.object = cutter
bmod.solver = 'EXACT'
bmod.material_mode = 'TRANSFER'
bmod.use_self = True   # cutters overlap (tail strip meets the lamps)

# ---------------------------------------------------------------- parts that need the uncut surface
bmod.show_viewport = False
bpy.context.view_layer.update()

# arch liners: follow the arch outline 4 mm outside the cut, from x_in to just inside the skin
lbm = bmesh.new()
for A in (FRONT, REAR):
    ap = arch_poly(A, 0.004)
    poly = densify([(ap[1][0], 0.115)] + ap[1:-1] + [(ap[-2][0], 0.115)], 0.025, closed=False)
    for sx in (1, -1):
        inner, outer = [], []
        for (yy, zz) in poly:
            s, _ = surface_hit('x', sx, yy, zz)
            xo = abs(s) - 0.018 if s is not None else 0.85
            xo = max(xo, A['xin'] + 0.05)
            inner.append(lbm.verts.new((sx * A['xin'], yy, zz)))
            outer.append(lbm.verts.new((sx * xo, yy, zz)))
        for j in range(len(poly) - 1):
            f = lbm.faces.new((inner[j], inner[j + 1], outer[j + 1], outer[j])); f.smooth = False
        lbm.faces.new(inner)
liners = bm_to_obj(lbm, 'Body_ArchLiners', ['Black_Plastic'])

# intakes / recesses (Black_Plastic walls, Grille_Mesh floors)
ibm = bmesh.new()
for sx in (1, -1):
    recess(ibm, SIDE_INTAKE, 'x', sx, 0.16, floor_mat=1)
for poly in (FENDER_SCOOP, mirror_x(FENDER_SCOOP)):
    recess(ibm, poly, 'z', 1, 0.07, floor_mat=1)
for poly in (HOOD_VENT, mirror_x(HOOD_VENT)):
    recess(ibm, poly, 'z', 1, 0.035, floor_mat=1)
for poly in (HEADLIGHT, mirror_x(HEADLIGHT)):
    recess(ibm, poly, 'z', 1, 0.07, floor_mat=0)          # W2 headlight unit sits in here
for poly in (NOSE_SLOT, NOSE_SIDE, mirror_x(NOSE_SIDE)):
    recess(ibm, poly, 'y', -1, 0.035, floor_mat=1)    # hex mesh grille 35 mm behind the opening
recess(ibm, EXHAUST, 'y', 1, 0.18, floor_mat=0)
BAND_DEPTH = 0.015
recess(ibm, TAIL_BAND, 'y', 1, BAND_DEPTH, grow=0.003, floor_mat=3,
       holes=[offset_poly(TAIL_LAMP, 0.003), offset_poly(mirror_x(TAIL_LAMP), 0.003), offset_poly(TAIL_STRIP, 0.002)])
for poly in (TAIL_LAMP, mirror_x(TAIL_LAMP)):
    recess(ibm, poly, 'y', 1, 0.04, grow=0.003, floor_mat=0, top_off=BAND_DEPTH)
recess(ibm, TAIL_STRIP, 'y', 1, 0.022, grow=0.002, floor_mat=0, top_off=BAND_DEPTH)
recess(ibm, LOUVRE, 'z', 1, 0.10, floor_mat=0)

# glass engine cover with a hexagon carbon lattice underneath
ebm = bmesh.new()
EB = offset_poly(LOUVRE, 0.004)
def half_width(poly, y):
    xs = []
    for j in range(len(poly)):
        (x0, y0), (x1, y1) = poly[j], poly[(j + 1) % len(poly)]
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1:
            xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return max(xs) if xs else 0.0
ymin, ymax = min(p[1] for p in EB) + 1e-4, max(p[1] for p in EB) - 1e-4
grid = []
for jr in range(19):
    yy = ymin + (ymax - ymin) * jr / 18
    hw = half_width(EB, yy)
    row = []
    for ic in range(21):
        xx = hw * (-1 + 2 * ic / 20)
        sz, _ = surface_hit('z', 1, xx, yy)
        row.append(ebm.verts.new((xx, yy, (sz if sz is not None else 0.8) - 0.003)))
    grid.append(row)
for jr in range(18):
    for ic in range(20):
        f = ebm.faces.new((grid[jr][ic], grid[jr][ic + 1], grid[jr + 1][ic + 1], grid[jr + 1][ic])); f.smooth = True
def inside(poly, p):
    n = len(poly); sg = 0
    for j in range(n):
        a, b = Vector(poly[j]), Vector(poly[(j + 1) % n])
        c = (b - a).x * (p[1] - a.y) - (b - a).y * (p[0] - a.x)
        if c != 0:
            if sg == 0: sg = 1 if c > 0 else -1
            elif (c > 0) != (sg > 0): return False
    return True
D = 0.105; R = D / math.sqrt(3); T = 0.007
inner_poly = offset_poly(LOUVRE, -0.02)
for jr in range(-12, 13):
    for ic in range(-10, 11):
        cx = ic * D + (jr % 2) * D / 2
        cy = 1.60 + jr * D * 0.866
        ok = all(inside(inner_poly, (cx + R * math.cos(math.radians(90 + 60 * k)), cy + R * math.sin(math.radians(90 + 60 * k)))) for k in range(6))
        if not ok: continue
        sz, _ = surface_hit('z', 1, cx, cy)
        zt_ = (sz if sz is not None else 0.8) - 0.007; zb_ = zt_ - 0.035
        ring = []
        for k in range(6):
            a = math.radians(90 + 60 * k)
            co, ci = Vector((math.cos(a), math.sin(a))) * R, Vector((math.cos(a), math.sin(a))) * (R - T / 0.866)
            ring.append([ebm.verts.new((cx + co.x, cy + co.y, zt_)), ebm.verts.new((cx + ci.x, cy + ci.y, zt_)),
                         ebm.verts.new((cx + co.x, cy + co.y, zb_)), ebm.verts.new((cx + ci.x, cy + ci.y, zb_))])
        for k in range(6):
            a, b = ring[k], ring[(k + 1) % 6]
            for q in ((a[0], b[0], b[1], a[1]), (a[1], b[1], b[3], a[3]), (b[0], a[0], a[2], b[2])):
                f = ebm.faces.new(q); f.material_index = 1
engine_cover = bm_to_obj(ebm, 'Body_EngineCover', ['Glass_Tinted', 'Carbon'])
m = engine_cover.modifiers.new('Thickness', 'SOLIDIFY'); m.thickness = 0.005; m.offset = -1.0

intakes = bm_to_obj(ibm, 'Body_Intakes', ['Black_Plastic', 'Grille_Mesh', 'Paint_Black', 'Black_Gloss'])

# arch flares: faceted band standing 22 mm proud at the arch edge, flush 75 mm outward
def offset_open(path, d, center):
    out = []
    n = len(path)
    for j in range(n):
        p = Vector(path[j])
        segs = []
        if j > 0: segs.append(p - Vector(path[j - 1]))
        if j < n - 1: segs.append(Vector(path[j + 1]) - p)
        nm = Vector((0, 0))
        for e in segs:
            e = e.normalized(); nn = Vector((e.y, -e.x))
            if nn.dot(p - Vector(center)) < 0: nn = -nn
            nm += nn
        nm.normalize()
        k = d / max(0.5, abs(nm.dot(Vector((segs[0].normalized().y, -segs[0].normalized().x)))))
        out.append(tuple(p + nm * k))
    return out

fbm = bmesh.new()
for A in (FRONT, REAR):
    ap = arch_poly(A)
    path = [(ap[1][0], 0.20)] + ap[1:-1] + [(ap[-2][0], 0.20)]
    path = densify(path, 0.03, closed=False)
    n = len(path)
    ctr = (A['y'], A['z'])
    p1 = offset_open(path, 0.012, ctr)
    unit = offset_open(path, 1.0, ctr)          # per-point offset direction (miter scaled)
    def at(j, d):
        return (path[j][0] + (unit[j][0] - path[j][0]) * d, path[j][1] + (unit[j][1] - path[j][1]) * d)
    for sx in (1, -1):
        s0s = []
        dmax = []
        for j in range(n):
            s0, _ = surface_hit('x', sx, *path[j]); s0 = s0 if s0 is not None else sx * 0.95
            s0s.append(s0)
            best = 0.012
            for d in (0.075, 0.065, 0.055, 0.045, 0.035, 0.025, 0.018):
                h, _ = surface_hit('x', sx, *at(j, d))
                if h is not None and abs(abs(h) - abs(s0)) < 0.03:
                    best = d; break
            dmax.append(best)
        # smooth the flare width along the arch: moving minimum, then moving average
        dmin = [min(dmax[max(0, j - 3):j + 4]) for j in range(n)]
        dsm = [sum(dmin[max(0, j - 2):j + 3]) / len(dmin[max(0, j - 2):j + 3]) for j in range(n)]
        rows = [[], [], [], []]
        for j in range(n):
            s0 = s0s[j]
            s1, _ = surface_hit('x', sx, *p1[j]); s1 = s1 if s1 is not None else s0
            q = at(j, max(dsm[j], 0.018))
            s2, _ = surface_hit('x', sx, *q); s2 = s2 if s2 is not None else s0
            rows[0].append(fbm.verts.new((s0 - sx * 0.006, path[j][0], path[j][1])))
            rows[1].append(fbm.verts.new((s0 + sx * 0.022, path[j][0], path[j][1])))
            rows[2].append(fbm.verts.new((s1 + sx * 0.020, p1[j][0], p1[j][1])))
            rows[3].append(fbm.verts.new((s2 - sx * 0.002, q[0], q[1])))
        for r in range(3):
            for j in range(n - 1):
                f = fbm.faces.new((rows[r][j], rows[r][j + 1], rows[r + 1][j + 1], rows[r + 1][j]))
                f.smooth = False
flares = bm_to_obj(fbm, 'Body_ArchFlares', ['Paint'])

# sockets (surface of the uncut shell)
sockets = {'_note': 'W1 body sockets. Meters, car faces -Y, LEFT = +X. location = point on the outer '
                    'skin (center of the opening for recesses), normal = outward surface normal.'}
def put(name, axis, sgn, u, v, extra=None):
    s, nor = surface_hit(axis, sgn, u, v)
    if s is None:
        print('[body] socket miss', name); return
    loc = to3(axis, u, v, s)
    d = {'location': [round(c, 4) for c in loc], 'normal': [round(c, 4) for c in nor]}
    if extra: d.update(extra)
    sockets[name] = d
def centroid(poly):
    return (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
for side, sx in (('L', 1), ('R', -1)):
    hp = HEADLIGHT if sx == 1 else mirror_x(HEADLIGHT)
    put('headlight_' + side, 'z', 1, sx * HL_CENTER[0], HL_CENTER[1], {'shape': 'Y', 'recess_outline_xy': [[round(a, 4), round(b, 4)] for a, b in hp], 'recess_depth': 0.07})
    tp = TAIL_LAMP if sx == 1 else mirror_x(TAIL_LAMP)
    put('taillight_' + side, 'y', 1, *centroid(tp), {'shape': 'Y-arrow (W2 outline, z shifted %.2f)' % TL_DZ, 'recess_outline_xz': [[round(a, 4), round(b, 4)] for a, b in tp], 'recess_depth': 0.04})
    put('mirror_' + side, 'z', 1, sx * 0.905, -0.66)
    put('wing_mount_' + side, 'z', 1, sx * 0.50, 2.08)
    put('side_intake_' + side, 'x', sx, *centroid(SIDE_INTAKE), {'outline_yz': [list(p) for p in SIDE_INTAKE]})
put('tailstrip', 'y', 1, 0.0, 0.791 + TL_DZ, {'recess_outline_xz': [list(p) for p in TAIL_STRIP], 'recess_depth': 0.02})
put('exhaust', 'y', 1, 0.0, 0.40, {'cutout_outline_xz': [list(p) for p in EXHAUST], 'cutout_depth': 0.18})
put('nose_tip', 'y', -1, 0.0, 0.25)
edge = []
for j in range(-9, 10):
    x = j * 0.1
    sz, _ = surface_hit('z', 1, x, 2.315)
    if sz is not None and abs(x) <= STA[-1][6] + 0.005:
        edge.append([round(x, 3), 2.315, round(sz, 4)])
sockets['deck_edge'] = {'points': edge, '_note': 'top of the rear deck 15 mm ahead of the tail edge (y=2.33); the tail face drops vertically behind it'}
with open(SOCKETS, 'w') as fh:
    json.dump(sockets, fh, indent=2)
print('[body] sockets written')

bmod.show_viewport = True
bpy.context.view_layer.update()

# ---------------------------------------------------------------- underbody
ubm = bmesh.new()
half = [(0.0, -2.30), (0.78, -2.30), (0.78, -1.82), (0.62, -1.82), (0.62, -0.86), (0.84, -0.86),
        (0.84, 0.84), (0.60, 0.84), (0.60, 1.86), (0.80, 1.86), (0.80, 2.02), (0.0, 2.02)]
pts = half + [(-x, y) for (x, y) in reversed(half[1:-1])]
ubm.faces.new([ubm.verts.new((x, y, 0.118)) for (x, y) in reversed(pts)])
under = bm_to_obj(ubm, 'Body_Underbody', ['Black_Plastic'])


# ---------------------------------------------------------------- carbon parts
def extrude_profile(bm, prof_xz, y0, y1, mat_idx=0, mirror=True):
    """Closed profile in (x, z) extruded along y; mirrored to -x."""
    for sx in ((1, -1) if mirror else (1,)):
        pr = [(sx * x, z) for (x, z) in prof_xz]
        if sx < 0: pr = pr[::-1]
        prism(bm, pr, 'y', y0, y1, mat_idx)

cbm = bmesh.new()
# front splitter: flat blade following the nose plan, 15 mm thick
sp_half = [(0.0, -2.48), (0.55, -2.47), (0.74, -2.44), (0.85, -2.37), (0.90, -2.24), (0.90, -2.02),
           (0.80, -1.98), (0.0, -1.98)]
sp = sp_half + [(-x, y) for (x, y) in reversed(sp_half[1:-1])]
prism(cbm, sp[::-1], 'z', 0.102, 0.112, 0)
for sx in (1, -1):     # end fences
    fence = [(-2.38, 0.112), (-2.17, 0.112), (-2.17, 0.135), (-2.31, 0.172), (-2.38, 0.172)]
    prism(cbm, fence, 'x', sx * 0.885, sx * 0.897, 0)
splitter = bm_to_obj(cbm, 'Body_Splitter', ['Carbon'])

cbm = bmesh.new()   # side skirts between the arch flares
extrude_profile(cbm, [(0.835, 0.128), (0.950, 0.112), (0.960, 0.124), (0.942, 0.196), (0.850, 0.205)], -0.86, 0.84)
skirts = bm_to_obj(cbm, 'Body_SideSkirts', ['Carbon'])

cbm = bmesh.new()   # rear diffuser: ramp + vertical fins + end plates
def dz(y):
    return 0.112 + (y - 1.86) * (0.16 / 0.50)
ramp = [(-0.66, 1.86), (0.66, 1.86), (0.66, 2.37), (-0.66, 2.37)]
vs = [cbm.verts.new((x, y, dz(y))) for (x, y) in ramp]
vt = [cbm.verts.new((x, y, dz(y) + 0.012)) for (x, y) in ramp]
for q in ((0, 1, 2, 3),):
    cbm.faces.new([vs[i] for i in q[::-1]]); cbm.faces.new([vt[i] for i in q])
for j in range(4):
    cbm.faces.new((vs[j], vs[(j + 1) % 4], vt[(j + 1) % 4], vt[j]))
for fx in (-0.66, -0.42, -0.21, 0.0, 0.21, 0.42, 0.66):
    th = 0.012 if abs(fx) > 0.6 else 0.007
    fin = [(1.95, dz(1.95)), (2.37, dz(2.37) - 0.0), (2.37, dz(2.37) - 0.11), (2.10, dz(2.10) - 0.05)]
    fin = [(yy, zz) for (yy, zz) in fin]
    # fin polygon in (y, z) extruded along x
    prism(cbm, fin, 'x', fx - th / 2, fx + th / 2, 0)
prism(cbm, [(-0.80, 0.266), (0.80, 0.266), (0.80, 0.302), (-0.80, 0.302)], 'y', 2.262, 2.336, 0)   # lower bumper lip
diffuser = bm_to_obj(cbm, 'Body_Diffuser', ['Carbon'])

# ---------------------------------------------------------------- interior
nbm = bmesh.new()
def box(bm, c, size, mat_idx=0, rot_x=0.0):
    M = Matrix.Translation(c) @ Matrix.Rotation(rot_x, 4, 'X') @ Matrix.Diagonal((size[0], size[1], size[2], 1))
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    for f in {f for v in r['verts'] for f in v.link_faces}:
        f.material_index = mat_idx
box(nbm, (0, -0.15, 0.155), (1.50, 1.55, 0.03), 0)            # floor
box(nbm, (0, 0.62, 0.50), (1.36, 0.04, 0.70), 0)              # firewall behind seats (clear of the side intakes)
box(nbm, (0, -0.10, 0.30), (0.24, 1.40, 0.26), 1)             # center tunnel / console
box(nbm, (0, -0.72, 0.64), (1.50, 0.22, 0.16), 1, math.radians(-12))   # dash
for sx in (1, -1):
    box(nbm, (sx * 0.76, -0.33, 0.45), (0.04, 1.14, 0.60), 0)  # door cards / tub sides
    box(nbm, (sx * 0.36, 0.08, 0.24), (0.48, 0.52, 0.12), 0)   # seat cushion
    box(nbm, (sx * 0.36, 0.40, 0.55), (0.48, 0.12, 0.62), 0, math.radians(-22))   # seat back
    box(nbm, (sx * 0.36, 0.47, 0.90), (0.26, 0.10, 0.14), 0, math.radians(-22))   # headrest
    for bx in (0.585, 0.135):   # cushion + backrest bolsters on both sides of each seat
        box(nbm, (sx * bx, 0.06, 0.31), (0.07, 0.50, 0.10), 0)
        box(nbm, (sx * bx, 0.42, 0.60), (0.07, 0.14, 0.52), 0, math.radians(-22))
SW = Matrix.Translation((0.36, -0.48, 0.62)) @ Matrix.Rotation(math.radians(-68), 4, 'X')
ring = []
for a in range(36):
    ta = 2 * math.pi * a / 36
    ring.append([nbm.verts.new(SW @ Vector(((0.175 + 0.016 * math.cos(2 * math.pi * b / 8)) * math.cos(ta),
                                            (0.175 + 0.016 * math.cos(2 * math.pi * b / 8)) * math.sin(ta),
                                            0.016 * math.sin(2 * math.pi * b / 8)))) for b in range(8)])
for a in range(36):
    for b in range(8):
        f = nbm.faces.new((ring[a][b], ring[(a + 1) % 36][b], ring[(a + 1) % 36][(b + 1) % 8], ring[a][(b + 1) % 8]))
        f.material_index = 1; f.smooth = True
bmesh.ops.create_cone(nbm, cap_ends=True, segments=6, radius1=0.05, radius2=0.04, depth=0.04, matrix=SW)   # hex hub
for ang in (0, 120, 240):   # spokes
    box(nbm, SW @ Vector((0.11 * math.cos(math.radians(ang - 90)), 0.11 * math.sin(math.radians(ang - 90)), 0)), (0.03, 0.03, 0.02), 1)
box(nbm, (0.36, -0.60, 0.58), (0.05, 0.22, 0.05), 1, math.radians(-22))   # steering column
interior = bm_to_obj(nbm, 'Body_Interior', ['Interior', 'Black_Plastic'])
bv = interior.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.015; bv.segments = 2; bv.limit_method = 'ANGLE'

# ---------------------------------------------------------------- panel gaps (thin dark tubes just under the skin)
bmod.show_viewport = False
bpy.context.view_layer.update()
GAPS = []
def gap_line(pts2d, axis, sgn):
    out = []
    for (u, v) in densify(pts2d, 0.02, closed=False):
        sh, nor = surface_hit(axis, sgn, u, v)
        if sh is None: continue
        q = to3(axis, u, v, sh) - Vector(nor) * 0.0012
        out.append(q)
    if len(out) > 1: GAPS.append(out)
for sx in (1, -1):
    # door: front edge behind the front flare, bottom above the sill, rear edge ahead of the intake
    gap_line([(-0.84, 0.22), (-0.84, 0.74)], 'x', sx)
    gap_line([(-0.84, 0.22), (0.16, 0.22)], 'x', sx)
    gap_line([(0.16, 0.22), (0.24, 0.80)], 'x', sx)
    # front hood panel edges (along the fender step) and engine cover edges
    gap_line([(sx * 0.60, -2.05), (sx * 0.70, -1.92), (sx * 0.70, -0.98)], 'z', 1)   # stays clear of the headlight recess
    gap_line([(sx * 0.80, 0.98), (sx * 0.78, 2.18)], 'z', 1)
gap_line([(-0.60, -2.05), (0.60, -2.05)], 'z', 1)
gap_line([(-0.80, 2.18), (0.78, 2.18)], 'z', 1)
gap_line([(-0.80, 0.98), (0.80, 0.98)], 'z', 1)
bmod.show_viewport = True
bpy.context.view_layer.update()
cu = bpy.data.curves.new('Body_PanelGaps', 'CURVE'); cu.dimensions = '3D'
cu.bevel_depth = 0.0016; cu.bevel_resolution = 1
for line in GAPS:
    sp_ = cu.splines.new('POLY'); sp_.points.add(len(line) - 1)
    for j, q in enumerate(line):
        sp_.points[j].co = (q.x, q.y, q.z, 1)
gaps = bpy.data.objects.new('Body_PanelGaps', cu); col.objects.link(gaps)
gaps.data.materials.append(mat('Black_Plastic'))
print('[body] M3 parts built')

# ---------------------------------------------------------------- freeze (D10)
# The cut has to come after the subdivision (cutting the cage would wreck the surface), so the
# shell is baked here: Mirror > Solidify > Subdivision (level 3) > Boolean (Manifold solver),
# applied into a static mesh.  body.blend then has no booleans and no cutter objects.
BAKE_LEVEL = 3
sub = shell.modifiers['Subdivision']; sub.levels = BAKE_LEVEL; sub.render_levels = BAKE_LEVEL
bmod.solver = 'MANIFOLD'
bmod.show_viewport = True
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
baked = bpy.data.meshes.new_from_object(shell.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
old = shell.data
shell.modifiers.clear()
shell.data = baked
bpy.data.meshes.remove(old)
baked.name = 'Body_Shell'
cme_ = cutter.data
bpy.data.objects.remove(cutter); bpy.data.meshes.remove(cme_)
print('[body] shell baked: %d faces, materials %s' % (len(baked.polygons), [m.name for m in baked.materials]))
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print('[body] saved', BLEND)
