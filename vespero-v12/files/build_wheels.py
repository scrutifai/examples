# build_wheels.py  (W2)  Vespero V12 wheels.  blender -b -P build_wheels.py
# Axes per SPEC: car faces -Y, X = width, Z up. Wheel spins about X. +X local = outboard (right side);
# left wheels are mirrored so rims face outward.
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

PARTS = "/home/agent/team/parts"
OUT = os.path.join(PARTS, "wheels.blend")
TAU = 2 * math.pi
RAD = math.radians

FRONT = dict(tag="F", x=0.860, y=-1.350, z=0.343, R=0.343, W=0.255, rb=0.254, hw=0.1145,
             pitches=64, grooves=[(-0.034, 0.0065), (0.034, 0.0065)], gd=0.0075,
             concave=0.050, r_hub=0.075, Rd=0.200, cal_arc=40.0)
REAR = dict(tag="R", x=0.850, y=1.350, z=0.367, R=0.367, W=0.335, rb=0.2667, hw=0.1525,
            pitches=70, grooves=[(-0.046, 0.0075), (0.046, 0.0075)], gd=0.008,
            concave=0.080, r_hub=0.078, Rd=0.190, cal_arc=38.0)

# placeholder materials (W3 replaces by name)
MATS = {
    "Rubber": ((0.018, 0.018, 0.019), 0.0, 0.82),
    "Rim": ((0.30, 0.31, 0.33), 1.0, 0.25),
    "Chrome": ((0.92, 0.92, 0.92), 1.0, 0.04),
    "Black_Gloss": ((0.008, 0.008, 0.008), 0.0, 0.08),
    "Brake_Disc": ((0.42, 0.41, 0.40), 1.0, 0.42),
    "Caliper": ((0.95, 0.62, 0.02), 0.0, 0.28),
}


def make_mats():
    for n, (c, m, r) in MATS.items():
        M = bpy.data.materials.get(n) or bpy.data.materials.new(n)
        M.diffuse_color = (*c, 1.0)
        try:
            if not M.use_nodes:
                M.use_nodes = True
        except Exception:
            pass
        nt = M.node_tree
        if nt is None:
            continue
        b = next((nd for nd in nt.nodes if nd.type == 'BSDF_PRINCIPLED'), None)
        if b is None:
            b = nt.nodes.new('ShaderNodeBsdfPrincipled')
            out = next((nd for nd in nt.nodes if nd.type == 'OUTPUT_MATERIAL'), None) or nt.nodes.new('ShaderNodeOutputMaterial')
            nt.links.new(b.outputs[0], out.inputs[0])
        b.inputs['Base Color'].default_value = (*c, 1.0)
        b.inputs['Metallic'].default_value = m
        b.inputs['Roughness'].default_value = r


# ---------------------------------------------------------------- mesh helpers
def revolve(bm, prof, segs, mi, closed=True, a0=0.0, a1=TAU, cap=False):
    """Revolve (x, r) profile about X. Returns list of created verts."""
    full = abs((a1 - a0) - TAU) < 1e-9
    cols = segs if full else segs + 1
    rows = len(prof)
    axis_v = {}
    grid = []
    made = []
    for j in range(cols):
        a = a0 + (a1 - a0) * j / segs
        ca, sa = math.cos(a), math.sin(a)
        col = []
        for i, (x, r) in enumerate(prof):
            if r < 1e-7:
                if i not in axis_v:
                    axis_v[i] = bm.verts.new((x, 0.0, 0.0)); made.append(axis_v[i])
                col.append(axis_v[i])
            else:
                v = bm.verts.new((x, r * ca, r * sa)); made.append(v); col.append(v)
        grid.append(col)
    nrow = rows if closed else rows - 1
    for j in range(segs):
        j2 = (j + 1) % cols
        for i in range(nrow):
            i2 = (i + 1) % rows
            u = []
            for v in (grid[j][i], grid[j2][i], grid[j2][i2], grid[j][i2]):
                if v not in u:
                    u.append(v)
            if len(u) < 3:
                continue
            f = bm.faces.new(u); f.material_index = mi
    if cap and not full and closed:
        for j in (0, cols - 1):
            u = []
            for v in grid[j]:
                if v not in u:
                    u.append(v)
            f = bm.faces.new(u); f.material_index = mi
    return made


def sweep(bm, n, r0, r1, frame, xsec, mi):
    """Sweep a closed cross-section along radius. frame(r) -> (P, e_lat, half_w, top_x, depth)."""
    rings = []
    for k in range(n + 1):
        r = r0 + (r1 - r0) * k / n
        P, el, w, top, depth = frame(r)
        ring = []
        for (s, inset, dz, bottom) in xsec:
            lat = s * w - (math.copysign(inset, s) if s != 0 else 0.0)
            x = (top - depth) if bottom else (top + dz)
            p = P + el * lat
            ring.append(bm.verts.new((x, p.y, p.z)))
        rings.append(ring)
    m = len(xsec)
    for k in range(n):
        for i in range(m):
            i2 = (i + 1) % m
            f = bm.faces.new([rings[k][i], rings[k + 1][i], rings[k + 1][i2], rings[k][i2]]); f.material_index = mi
    for ring in (rings[0], rings[-1]):
        f = bm.faces.new(ring); f.material_index = mi


def prism(bm, outline, x0, x1, mi):
    b = [bm.verts.new((x0, y, z)) for (y, z) in outline]
    t = [bm.verts.new((x1, y, z)) for (y, z) in outline]
    n = len(outline)
    for i in range(n):
        i2 = (i + 1) % n
        f = bm.faces.new([b[i], b[i2], t[i2], t[i]]); f.material_index = mi
    fb = bm.faces.new(list(reversed(b))); fb.material_index = mi
    ft = bm.faces.new(t); ft.material_index = mi
    ft.normal_update()
    sgn = 1.0 if ft.normal.x * (x1 - x0) > 0 else -1.0
    return ft, sgn


def xform(bm, verts, mat):
    bmesh.ops.transform(bm, matrix=mat, verts=verts)


def align_x_to(d, at):
    d = Vector(d).normalized()
    q = Vector((1, 0, 0)).rotation_difference(d)
    return Matrix.Translation(Vector(at)) @ q.to_matrix().to_4x4()


def catmull(points, n):
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = [Vector(p) for p in pts[i - 1:i + 3]]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            v = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out.append((v.x, v.y))
    out.append(tuple(points[-1]))
    return out


def finish(bm, name, mats, coll, loc, mirror, sharp_deg=35.0, bevel=None, parent=None):
    if mirror:
        for v in bm.verts:
            v.co.x = -v.co.x
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    thr = RAD(sharp_deg)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        if len(e.link_faces) != 2:
            e.smooth = False
        else:
            try:
                if e.calc_face_angle(0.0) > thr:
                    e.smooth = False
            except Exception:
                e.smooth = False
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(bpy.data.materials[m])
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if parent is not None:
        ob.parent = parent
        ob.location = (0, 0, 0)
    else:
        ob.location = loc
    if bevel:
        bv = ob.modifiers.new("Bevel", 'BEVEL')
        bv.width, bv.segments = bevel[0], bevel[1]
        bv.limit_method = 'ANGLE'
        bv.angle_limit = RAD(bevel[2])
        bv.use_clamp_overlap = True
    wn = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    wn.mode = 'FACE_AREA'
    return ob


def derived(P):
    hw, rb = P['hw'], P['rb']
    g = dict(x_lipf=hw - 0.007, r_lip=rb - 0.014)
    g['x_hub'] = g['x_lipf'] - P['concave']
    g['xm'] = g['x_hub'] - 0.035          # hub mounting face
    g['xd'] = g['xm'] - 0.034             # disc mid-plane
    return g


# ---------------------------------------------------------------- tire
def build_tire(P):
    bm = bmesh.new()
    R, W, rb, hw = P['R'], P['W'], P['rb'], P['hw']
    h = R - rb
    te = W / 2 - 0.024
    ctrl = [(hw - 0.004, rb + 0.002), (hw - 0.004, rb + 0.011), (hw + 0.001, rb + 0.018),
            (hw + 0.006, rb + 0.022), (hw + 0.012, rb + 0.026), (hw + 0.009, rb + 0.033),
            (W / 2 - 0.001, rb + 0.55 * h), (W / 2 - 0.003, rb + 0.78 * h),
            (W / 2 - 0.009, R - 0.010), (te, R - 0.004)]
    side = catmull(ctrl, 5)
    recs = []  # x, r, kind, latw, vabs, interval

    def latw_of(r):
        return min(max((r - (R - 0.022)) / 0.018, 0.0), 1.0)
    for (x, r) in side:
        recs.append((-x, r, 'side', latw_of(r), te, None))
    iv = []
    start = -te
    for (c, g) in P['grooves']:
        iv.append((start, c - g, 'land')); iv.append((c - g, c + g, 'groove')); start = c + g
    iv.append((start, te, 'land'))
    gd = P['gd']
    for idx, (a, b, k) in enumerate(iv):
        if k == 'groove':
            n = max(2, int(math.ceil((b - a - 0.0014) / 0.004)))
            for q in range(n + 1):
                v = a + 0.0007 + (b - a - 0.0014) * q / n
                recs.append((v, R - 0.004 * (v / te) ** 2, 'groove', 0.0, abs(v), (a, b)))
        else:
            kind = 'shoulder' if idx in (0, len(iv) - 1) else 'rib'
            n = max(2, int(math.ceil((b - a) / 0.006)))
            for q in range(n + 1):
                v = a + (b - a) * q / n
                if abs(abs(v) - te) < 1e-9:
                    continue
                recs.append((v, R - 0.004 * (v / te) ** 2, kind, 1.0 if kind == 'shoulder' else 0.0, abs(v), (a, b)))
    for (x, r) in reversed(side):
        recs.append((x, r, 'side', latw_of(r), te, None))
    nrows = len(recs)
    normals = []
    for i in range(nrows):
        a = recs[i - 1]; b = recs[(i + 1) % nrows]
        tx, tr = b[0] - a[0], b[1] - a[1]
        L = math.hypot(tx, tr) or 1.0
        normals.append((-tr / L, tx / L))
    F = [0.0, 0.02, 0.11, 0.20, 0.22, 0.42, 0.61, 0.80]
    GC = (1, 2, 3)
    pitches = P['pitches']
    pa = TAU / pitches
    ncols = pitches * len(F)
    grid = []
    for p in range(pitches):
        for k, f in enumerate(F):
            ing = k in GC
            col = []
            for i, (x, r, kind, lw, va, ab) in enumerate(recs):
                d = 0.0
                if kind == 'groove':
                    d = gd
                elif ing:
                    if kind in ('shoulder', 'side') and lw > 0:
                        d = gd * lw
                    elif kind == 'rib':
                        a, b = ab; wd = b - a
                        if (p % 2 == 0 and x <= a + 0.45 * wd) or (p % 2 == 1 and x >= b - 0.45 * wd):
                            d = gd * 0.7
                ang = (p + f) * pa + 0.6 * pa * (va / te) ** 1.4
                nx, nr = normals[i]
                xx = x - nx * d; rr = r - nr * d
                col.append(bm.verts.new((xx, rr * math.cos(ang), rr * math.sin(ang))))
            grid.append(col)
    for j in range(ncols):
        j2 = (j + 1) % ncols
        for i in range(nrows):
            i2 = (i + 1) % nrows
            bm.faces.new([grid[j][i], grid[j2][i], grid[j2][i2], grid[j][i2]])
    return bm


# ---------------------------------------------------------------- rim
def build_rim(P):
    bm = bmesh.new()
    RIM, CHR, BLK = 0, 1, 2
    rb, hw = P['rb'], P['hw']
    g = derived(P)
    x_lipf, r_lip, x_hub, xm = g['x_lipf'], g['r_lip'], g['x_hub'], g['xm']
    r_hub = P['r_hub']
    lip = [(-hw - 0.006, rb + 0.012), (-hw - 0.003, rb + 0.016), (-hw + 0.003, rb + 0.011),
           (-hw + 0.003, rb), (-hw + 0.018, rb), (-hw + 0.035, rb - 0.010), (hw - 0.035, rb - 0.010),
           (hw - 0.018, rb), (hw - 0.003, rb), (hw - 0.003, rb + 0.011), (hw - 0.001, rb + 0.0155),
           (hw + 0.003, rb + 0.016), (hw + 0.006, rb + 0.013), (hw + 0.007, rb + 0.003),
           (hw + 0.006, rb - 0.002), (hw + 0.003, rb - 0.004), (hw - 0.004, rb - 0.006),
           (hw - 0.006, rb - 0.009), (hw - 0.007, rb - 0.012), (hw - 0.007, rb - 0.016),
           (hw - 0.016, rb - 0.018), (-hw - 0.006, rb - 0.018)]
    revolve(bm, lip, 192, RIM)

    def top(r):
        t = min(max((r - r_hub) / (r_lip - r_hub), 0.0), 1.0)
        return x_hub - 0.001 + (x_lipf - x_hub + 0.001) * t ** 1.5, t
    c = 0.0042
    xsec = [(-1, 0, 0, True), (-1, 0, -c, False), (-1, c, 0, False), (-0.5, 0, 0, False),
            (0.5, 0, 0, False), (1, c, 0, False), (1, 0, -c, False), (1, 0, 0, True)]
    sc = rb / 0.254
    o0, o1 = 0.0090, 0.034 * sc
    r_split = r_hub + 0.02
    twist = RAD(7.0)
    for k in range(5):
        phi = RAD(90 + 72 * k)
        for sg in (-1, 1):
            def fr(r, phi=phi, sg=sg):
                xt, t = top(r)
                u = min(max((r - r_split) / (r_lip - r_split), 0.0), 1.0)
                off = sg * (o0 + (o1 - o0) * math.sin(u * math.pi / 2))
                th = phi + off / r + twist * t * t
                el = Vector((0, -math.sin(th), math.cos(th)))
                Pc = Vector((0, r * math.cos(th), r * math.sin(th)))
                w = 0.0135 + 0.004 * max(0.0, 1 - (r - r_hub) / 0.03) + 0.0050 * max(0.0, (r - (r_lip - 0.035)) / 0.035) ** 2
                depth = 0.028 + 0.016 * t
                return Pc, el, w, xt, depth
            sweep(bm, 56, r_hub - 0.020, r_lip + 0.007, fr, xsec, RIM)
    # hub
    hub = [(x_hub, 0.034), (x_hub, 0.082), (x_hub - 0.0025, 0.091), (x_hub - 0.008, 0.097), (xm, 0.099), (xm, 0.034)]
    revolve(bm, hub, 96, RIM)
    # lug nuts
    pcd = 0.0575
    for k in range(5):
        a = RAD(90 + 72 * k + 36)
        off = Vector((0, pcd * math.cos(a), pcd * math.sin(a)))
        vs = []
        vs += revolve(bm, [(x_hub - 0.001, 0), (x_hub - 0.001, 0.0108), (x_hub + 0.0025, 0.0108), (x_hub + 0.0025, 0)], 32, CHR)
        vs += revolve(bm, [(x_hub + 0.0025, 0), (x_hub + 0.0025, 0.0102), (x_hub + 0.0135, 0.0102), (x_hub + 0.0135, 0)], 6, CHR, a0=a)
        vs += revolve(bm, [(x_hub + 0.0135, 0), (x_hub + 0.0135, 0.0084), (x_hub + 0.016, 0.0077), (x_hub + 0.018, 0.0058),
                           (x_hub + 0.0193, 0.0032), (x_hub + 0.0197, 0)], 32, CHR)
        bmesh.ops.translate(bm, verts=vs, vec=off)
    # center cap (no logo) + plain hex medallion
    revolve(bm, [(x_hub - 0.004, 0), (x_hub - 0.004, 0.0355), (x_hub + 0.002, 0.0355), (x_hub + 0.0065, 0.0315),
                 (x_hub + 0.0095, 0.023), (x_hub + 0.0112, 0.011), (x_hub + 0.0117, 0)], 64, BLK)
    revolve(bm, [(x_hub + 0.007, 0), (x_hub + 0.007, 0.0125), (x_hub + 0.0132, 0.0125), (x_hub + 0.0132, 0)], 6, CHR, a0=RAD(90))
    # valve stem between spoke pairs
    a = RAD(90 + 36)
    base = Vector((x_lipf - 0.004, (r_lip + 0.002) * math.cos(a), (r_lip + 0.002) * math.sin(a)))
    dr = Vector((0.0, math.cos(a), math.sin(a)))
    d = (Vector((1, 0, 0)) * 0.9 + dr * 0.45).normalized()
    vs = revolve(bm, [(0, 0), (0, 0.0042), (0.005, 0.0042), (0.005, 0.0030), (0.015, 0.0030), (0.015, 0)], 24, CHR)
    vs += revolve(bm, [(0.015, 0), (0.015, 0.0036), (0.024, 0.0036), (0.0245, 0.0030), (0.0248, 0)], 24, BLK)
    xform(bm, vs, align_x_to(d, base))
    return bm


# ---------------------------------------------------------------- brake disc
def build_disc(P, coll):
    g = derived(P)
    xd, xm = g['xd'], g['xm']
    Rd = P['Rd']; Ri = Rd - 0.072
    # plates (boolean-drilled)
    bp = bmesh.new()
    for (x0, x1) in ((xd + 0.006, xd + 0.015), (xd - 0.015, xd - 0.006)):
        revolve(bp, [(x0, Ri), (x1, Ri), (x1, Rd - 0.0015), (x1 - 0.0015, Rd), (x0 + 0.0015, Rd), (x0, Rd - 0.0015)], 192, 0)
    bmesh.ops.recalc_face_normals(bp, faces=bp.faces[:])
    mp = bpy.data.meshes.new("tmp_plates"); bp.to_mesh(mp); bp.free()
    op = bpy.data.objects.new("tmp_plates", mp); coll.objects.link(op)
    bc = bmesh.new()
    for gi in range(12):
        for q, rr in enumerate((Ri + 0.018, Ri + 0.036, Ri + 0.054)):
            a = RAD(gi * 30 + q * 7.5)
            vs = revolve(bc, [(xd - 0.03, 0), (xd - 0.03, 0.0034), (xd + 0.03, 0.0034), (xd + 0.03, 0)], 16, 0)
            bmesh.ops.translate(bc, verts=vs, vec=(0, rr * math.cos(a), rr * math.sin(a)))
    bmesh.ops.recalc_face_normals(bc, faces=bc.faces[:])
    mc = bpy.data.meshes.new("tmp_cut"); bc.to_mesh(mc); bc.free()
    oc = bpy.data.objects.new("tmp_cut", mc); coll.objects.link(oc)
    mod = op.modifiers.new("drill", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'; mod.object = oc
    for s in ('MANIFOLD', 'EXACT'):
        try:
            mod.solver = s; break
        except Exception:
            pass
    oc.hide_render = True; oc.hide_viewport = True
    dg = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(op.evaluated_get(dg))
    bm = bmesh.new(); bm.from_mesh(me2)
    for o in (op, oc):
        bpy.data.objects.remove(o)
    for m in (mp, mc, me2):
        bpy.data.meshes.remove(m)
    for f in bm.faces:
        f.material_index = 0
    # curved vanes between plates
    rect = [(-1, 0, 0, True), (-1, 0, 0, False), (1, 0, 0, False), (1, 0, 0, True)]
    for k in range(40):
        b0 = TAU * k / 40
        def fr(r, b0=b0):
            th = b0 + 0.55 * (r - Ri) / (Rd - Ri)
            return (Vector((0, r * math.cos(th), r * math.sin(th))), Vector((0, -math.sin(th), math.cos(th))),
                    0.0018, xd + 0.007, 0.014)
        sweep(bm, 6, Ri + 0.004, Rd - 0.002, fr, rect, 0)
    # hat (bell)
    hat = [(xm, 0.036), (xm, 0.087), (xm - 0.002, 0.092), (xm - 0.005, 0.094), (xd + 0.017, 0.094),
           (xd + 0.017, Ri + 0.010), (xd + 0.012, Ri + 0.010), (xd + 0.012, 0.090), (xm - 0.005, 0.090), (xm - 0.005, 0.036)]
    revolve(bm, hat, 96, 1)
    # floating bobbins
    for k in range(10):
        a = TAU * k / 10 + 0.1
        vs = revolve(bm, [(xd + 0.004, 0), (xd + 0.004, 0.0055), (xd + 0.0195, 0.0055), (xd + 0.0205, 0.004), (xd + 0.0205, 0)], 20, 2)
        bmesh.ops.translate(bm, verts=vs, vec=(0, (Ri + 0.004) * math.cos(a), (Ri + 0.004) * math.sin(a)))
    return bm


# ---------------------------------------------------------------- caliper
def build_caliper(P):
    bm = bmesh.new()
    CAL, CHR, BLK = 0, 1, 2
    g = derived(P)
    xd = g['xd']
    Rd = P['Rd']
    R1, R2 = Rd - 0.060, Rd + 0.024
    rm = 0.5 * (R1 + R2)
    ac = RAD(45.0)                       # rear-top (+Y, +Z)
    half = RAD(P['cal_arc']) / 2
    s1, s2 = (ac - half) * rm, (ac + half) * rm   # arc-length coords at rm
    rr = 0.016

    def rrect(sa, sb, ra, rb_, rad, n=8):
        pts = []
        corners = [(sb - rad, rb_ - rad, 0.0), (sa + rad, rb_ - rad, 90.0), (sa + rad, ra + rad, 180.0), (sb - rad, ra + rad, 270.0)]
        for (cs, cr, a0) in corners:
            for q in range(n + 1):
                a = RAD(a0 + 90.0 * q / n)
                pts.append((cs + rad * math.cos(a), cr + rad * math.sin(a)))
        out = []
        for (s, r) in pts:
            th = s / rm
            out.append((r * math.cos(th), r * math.sin(th)))
        return out
    # densify arcs: rrect corners give arcs; straight segments along s need extra points to follow the circle
    def rrect_dense(sa, sb, ra, rb_, rad):
        base = []
        corners = [(sb - rad, rb_ - rad, 0.0), (sa + rad, rb_ - rad, 90.0), (sa + rad, ra + rad, 180.0), (sb - rad, ra + rad, 270.0)]
        for ci, (cs, cr, a0) in enumerate(corners):
            for q in range(9):
                a = RAD(a0 + 90.0 * q / 8)
                base.append((cs + rad * math.cos(a), cr + rad * math.sin(a)))
            if ci in (0, 2):   # top edge (after corner0 going to corner1) / bottom edge
                ns = 16
                s_from = cs + rad * math.cos(RAD(a0 + 90)); s_to = corners[ci + 1][0] + rad * math.cos(RAD(a0 + 90))
                r_at = cr + rad * math.sin(RAD(a0 + 90))
                for q in range(1, ns):
                    base.append((s_from + (s_to - s_from) * q / ns, r_at))
        return [(r * math.cos(s / rm), r * math.sin(s / rm)) for (s, r) in base]

    # outboard body
    ol = rrect_dense(s1, s2, R1, R2, rr)
    ft, sg = prism(bm, ol, xd + 0.0165, xd + 0.0385, CAL)
    bmesh.ops.inset_region(bm, faces=[ft], thickness=0.0045, depth=sg * 0.0035, use_even_offset=True)
    bmesh.ops.inset_region(bm, faces=[ft], thickness=0.0055, depth=0.0, use_even_offset=True)
    bmesh.ops.inset_region(bm, faces=[ft], thickness=0.0008, depth=-sg * 0.0012, use_even_offset=True)
    # inboard body (thicker)
    il = rrect_dense(s1 - 0.004, s2 + 0.004, R1 - 0.002, R2, rr)
    ft2, sg2 = prism(bm, il, xd - 0.0165, xd - 0.044, CAL)
    bmesh.ops.inset_region(bm, faces=[ft2], thickness=0.005, depth=sg2 * 0.004, use_even_offset=True)
    # bridges over the disc edge
    for (sa, sb) in ((s1 + 0.004, s1 + 0.020), ((s1 + s2) / 2 - 0.005, (s1 + s2) / 2 + 0.005), (s2 - 0.020, s2 - 0.004)):
        revolve(bm, [(xd - 0.030, Rd + 0.004), (xd + 0.030, Rd + 0.004), (xd + 0.030, R2 - 0.0005), (xd - 0.030, R2 - 0.0005)],
                8, CAL, a0=sa / rm, a1=sb / rm, cap=True)
    # pad pins across the windows + pad backing plates
    for sm in ((s1 + 0.020 + (s1 + s2) / 2 - 0.005) / 2, ((s1 + s2) / 2 + 0.005 + s2 - 0.020) / 2):
        th = sm / rm
        vs = revolve(bm, [(xd - 0.030, 0), (xd - 0.030, 0.0022), (xd + 0.030, 0.0022), (xd + 0.030, 0)], 16, CHR)
        bmesh.ops.translate(bm, verts=vs, vec=(0, (Rd + 0.012) * math.cos(th), (Rd + 0.012) * math.sin(th)))
    for (x0, x1) in ((xd + 0.0152, xd + 0.0175), (xd - 0.0175, xd - 0.0152)):
        revolve(bm, [(x0, R1 + 0.006), (x1, R1 + 0.006), (x1, Rd + 0.003), (x0, Rd + 0.003)], 12, BLK,
                a0=(s1 + 0.006) / rm, a1=(s2 - 0.006) / rm, cap=True)
    # bleed nipples on top edge
    for sm in (s1 + 0.028, s2 - 0.028):
        th = sm / rm
        dr = Vector((0, math.cos(th), math.sin(th)))
        vs = revolve(bm, [(0, 0), (0, 0.0042), (0.004, 0.0042), (0.004, 0)], 6, CHR)
        vs += revolve(bm, [(0.004, 0), (0.004, 0.0026), (0.010, 0.0026), (0.0105, 0.0018), (0.0105, 0)], 16, CHR)
        xform(bm, vs, align_x_to(dr, Vector((xd - 0.030, 0, 0)) + dr * (R2 - 0.002)))
    return bm


# ---------------------------------------------------------------- main
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make_mats()
    coll = bpy.data.collections.new("Wheels")
    bpy.context.scene.collection.children.link(coll)
    for P in (FRONT, REAR):
        for sidev, lab in ((1, 'L'), (-1, 'R')):   # car faces -Y, so +X is the car's LEFT
            name = "Wheel_%s%s" % (P['tag'], lab)
            loc = (sidev * P['x'], P['y'], P['z'])
            mir = sidev < 0
            emp = bpy.data.objects.new(name, None)
            emp.empty_display_type = 'CIRCLE'
            emp.empty_display_size = P['R']
            emp.rotation_mode = 'XYZ'
            coll.objects.link(emp)
            emp.location = loc
            # circle empty lies in XY by default; children are unaffected (identity rotation kept)
            print("building", name, flush=True)
            finish(build_tire(P), name + "_Tire", ['Rubber'], coll, loc, mir, 40.0, None, emp)
            finish(build_rim(P), name + "_Rim", ['Rim', 'Chrome', 'Black_Gloss'], coll, loc, mir, 32.0, (0.0008, 2, 30.0), emp)
            finish(build_disc(P, coll), name + "_Disc", ['Brake_Disc', 'Black_Gloss', 'Chrome'], coll, loc, mir, 35.0, (0.0005, 1, 30.0), emp)
            finish(build_caliper(P), name + "_Caliper", ['Caliper', 'Chrome', 'Black_Gloss'], coll, loc, mir, 30.0, (0.0022, 3, 30.0), None)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("saved", OUT, flush=True)


main()
