# build_details.py  (W2)  Vespero V12 details: lights, mirrors, wing, exhaust.  blender -b -P build_details.py
# SPEC axes: car faces -Y, +X = car LEFT, Z up. Parts are built for the left side and mirrored for the right.
import bpy, bmesh, math, os, json
from mathutils import Vector, Matrix

PARTS = "/home/agent/team/parts"
OUT = os.path.join(PARTS, "details.blend")
SOCK = os.path.join(PARTS, "body_sockets.json")
TAU = 2 * math.pi
RAD = math.radians

DEFAULT_SOCKETS = {
    "headlight_L": {"location": [0.70, -2.12, 0.485], "normal": [0.011, -0.446, 0.895]},
    "taillight_L": {"location": [0.62, 2.316, 0.84], "normal": [0.0, 0.987, -0.158]},
    "mirror_L": {"location": [0.91, -0.66, 0.788], "normal": [0.093, -0.036, 0.995]},
    "wing_mount_L": {"location": [0.55, 2.05, 0.95], "normal": [0.0, 0.027, 1.0]},
    "exhaust": {"location": [0.0, 2.246, 0.40], "normal": [0.0, 0.987, -0.158]},
}

MATS = {  # placeholders, W3 swaps by name
    "Head_Light_Lens": dict(c=(0.9, 0.92, 0.95), rough=0.02, trans=1.0),
    "Head_Light_Emit": dict(c=(1, 1, 1), emit=(0.85, 0.92, 1.0), es=12.0),
    "Tail_Light_Lens": dict(c=(0.6, 0.02, 0.02), rough=0.05, trans=1.0),
    "Tail_Light_Emit": dict(c=(1, 0.02, 0.01), emit=(1.0, 0.02, 0.01), es=10.0),
    "Paint": dict(c=(0.456, 0.056, 0.013), metal=0.6, rough=0.3),
    "Black_Plastic": dict(c=(0.02, 0.02, 0.02), rough=0.55),
    "Black_Gloss": dict(c=(0.008, 0.008, 0.008), rough=0.08),
    "Chrome": dict(c=(0.92, 0.92, 0.92), metal=1.0, rough=0.04),
    "Carbon": dict(c=(0.035, 0.035, 0.04), rough=0.18),
}


def make_mats():
    for n, d in MATS.items():
        M = bpy.data.materials.get(n) or bpy.data.materials.new(n)
        M.diffuse_color = (*d['c'], 1.0)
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
            continue
        b.inputs['Base Color'].default_value = (*d['c'], 1.0)
        b.inputs['Metallic'].default_value = d.get('metal', 0.0)
        b.inputs['Roughness'].default_value = d.get('rough', 0.4)
        if 'trans' in d:
            b.inputs['Transmission Weight'].default_value = d['trans']
        if 'emit' in d:
            b.inputs['Emission Color'].default_value = (*d['emit'], 1.0)
            b.inputs['Emission Strength'].default_value = d['es']


def load_sockets():
    s = dict(DEFAULT_SOCKETS)
    try:
        with open(SOCK) as f:
            s.update(json.load(f))
        print("sockets from", SOCK, flush=True)
    except Exception as e:
        print("using default sockets:", e, flush=True)
    return s


# ---------------------------------------------------------------- helpers
def revolve(bm, prof, segs, mi, a0=0.0):
    """Revolve closed (x, r) profile about X (full turn)."""
    rows = len(prof)
    axis_v = {}
    grid = []
    made = []
    for j in range(segs):
        a = a0 + TAU * j / segs
        ca, sa = math.cos(a), math.sin(a)
        col = []
        for i, (x, r) in enumerate(prof):
            if r < 1e-7:
                if i not in axis_v:
                    axis_v[i] = bm.verts.new((x, 0, 0)); made.append(axis_v[i])
                col.append(axis_v[i])
            else:
                v = bm.verts.new((x, r * ca, r * sa)); made.append(v); col.append(v)
        grid.append(col)
    for j in range(segs):
        j2 = (j + 1) % segs
        for i in range(rows):
            i2 = (i + 1) % rows
            u = []
            for v in (grid[j][i], grid[j2][i], grid[j2][i2], grid[j][i2]):
                if v not in u:
                    u.append(v)
            if len(u) >= 3:
                f = bm.faces.new(u); f.material_index = mi
    return made


def rev_local(bm, prof, segs, mi, ca, cb, a0=0.0):
    """Revolve about the local w axis (profile x = w), centered at (a, b) = (ca, cb)."""
    vs = revolve(bm, prof, segs, mi, a0)
    m = Matrix(((0, 1, 0, ca), (0, 0, 1, cb), (1, 0, 0, 0), (0, 0, 0, 1)))
    bmesh.ops.transform(bm, matrix=m, verts=vs)
    return vs


def prism_w(bm, outline, w0, w1, mi):
    """Extrude an (a, b) outline along local w. Returns (top_face, sign so +depth goes outward)."""
    b = [bm.verts.new((a, bb, w0)) for (a, bb) in outline]
    t = [bm.verts.new((a, bb, w1)) for (a, bb) in outline]
    n = len(outline)
    for i in range(n):
        i2 = (i + 1) % n
        f = bm.faces.new([b[i], b[i2], t[i2], t[i]]); f.material_index = mi
    fb = bm.faces.new(list(reversed(b))); fb.material_index = mi
    ft = bm.faces.new(t); ft.material_index = mi
    ft.normal_update()
    return ft, (1.0 if ft.normal.z * (w1 - w0) > 0 else -1.0), b + t


def prism_x(bm, outline, x0, x1, mi):
    """Extrude a (y, z) outline along X."""
    b = [bm.verts.new((x0, y, z)) for (y, z) in outline]
    t = [bm.verts.new((x1, y, z)) for (y, z) in outline]
    n = len(outline)
    for i in range(n):
        i2 = (i + 1) % n
        f = bm.faces.new([b[i], b[i2], t[i2], t[i]]); f.material_index = mi
    fb = bm.faces.new(list(reversed(b))); fb.material_index = mi
    ft = bm.faces.new(t); ft.material_index = mi
    return ft, fb


def bar(bm, p0, p1, width, w0, w1, mi, taper=1.0):
    """Flat bar in the (a, b) plane from p0 to p1, pointed ends (LED strip)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = (p1 - p0).normalized()
    nrm = Vector((-d.y, d.x))
    h0, h1 = width / 2, width / 2 * taper
    tip = min(h0, h1)
    ol = [p0 - d * tip * 0.6, p0 + nrm * h0, p1 + nrm * h1, p1 + d * tip * 0.6, p1 - nrm * h1, p0 - nrm * h0]
    return prism_w(bm, [(v.x, v.y) for v in ol], w0, w1, mi)


def offset_poly(poly, dist):
    """Inset (dist>0) a convex-ish CCW/CW polygon by moving edges along their inward normals."""
    n = len(poly)
    P = [Vector(p) for p in poly]
    area = sum(P[i].x * P[(i + 1) % n].y - P[(i + 1) % n].x * P[i].y for i in range(n))
    s = 1.0 if area > 0 else -1.0
    lines = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        d = (b - a).normalized()
        inward = Vector((-d.y, d.x)) * s
        lines.append((a + inward * dist, d))
    out = []
    for i in range(n):
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        den = d1.x * d2.y - d1.y * d2.x
        if abs(den) < 1e-9:
            out.append(p2)
            continue
        t = ((p2.x - p1.x) * d2.y - (p2.y - p1.y) * d2.x) / den
        out.append(p1 + d1 * t)
    return [(v.x, v.y) for v in out]


def frame(n, up_hint):
    """Local frame: U ~ +X (outboard on the left side), N = surface normal, V completes it."""
    N = Vector(n).normalized()
    U = Vector((1, 0, 0)); U = (U - N * U.dot(N)).normalized()
    V = N.cross(U)
    if V.dot(Vector(up_hint)) < 0:
        V = -V
    return U, V, N


def to_world(bm, U, V, N):
    m = Matrix(((U.x, V.x, N.x, 0), (U.y, V.y, N.y, 0), (U.z, V.z, N.z, 0), (0, 0, 0, 1)))
    bmesh.ops.transform(bm, matrix=m, verts=bm.verts[:])


def finish(bm, name, mats, coll, loc, sharp_deg=35.0, bevel=None, mirror=False):
    bm = bm.copy() if mirror else bm
    if mirror:
        for v in bm.verts:
            v.co.x = -v.co.x
        loc = (-loc[0], loc[1], loc[2])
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
    if mirror:
        bm.free()
    for m in mats:
        me.materials.append(bpy.data.materials[m])
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = loc
    if bevel:
        bv = ob.modifiers.new("Bevel", 'BEVEL')
        bv.width, bv.segments = bevel[0], bevel[1]
        bv.limit_method = 'ANGLE'
        bv.angle_limit = RAD(bevel[2] if len(bevel) > 2 else 30.0)
        bv.use_clamp_overlap = True
    wn = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    return ob


def both(bm, name, mats, coll, loc, **kw):
    """Left object (+X) from bm, right object mirrored."""
    finish(bm, name.replace("#", "R"), mats, coll, loc, mirror=True, **kw)
    finish(bm, name.replace("#", "L"), mats, coll, loc, mirror=False, **kw)
    bm.free()


# ---------------------------------------------------------------- headlights
def surface_fit(trees, O, U, V, N, outline):
    """Quadratic fit w(a, b) of the body skin just outside a recess outline (local coords)."""
    import numpy as np
    rows, rhs = [], []
    for d in (0.010, 0.020, 0.032):
        for (a, b) in offset_poly(outline, -d):
            h = ray_first(trees, ["Body_Shell"], O + U * a + V * b + N * 0.3, -N, 1.0)
            if h is None:
                continue
            w = (h[0] - O).dot(N)
            if abs(w) < 0.06:
                rows.append([1, a, b, a * a, a * b, b * b]); rhs.append(w)
    if len(rows) < 8:
        print("surface fit: not enough samples (%d)" % len(rows), flush=True)
        return lambda a, b: 0.0
    c = np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0]
    print("surface fit: %d samples, w range %.4f..%.4f" % (len(rows), min(rhs), max(rhs)), flush=True)
    return lambda a, b: float(c[0] + c[1] * a + c[2] * b + c[3] * a * a + c[4] * a * b + c[5] * b * b)


def warp(bm, fit):
    for v in bm.verts:
        v.co.z += fit(v.co.x, v.co.y)


def headlight(S, coll, trees=None):
    s = S["headlight_L"]
    O = Vector(s["location"])
    U, V, N = frame(s["normal"], (0, 1, 0))      # V points rearward along the hood slope
    rq = s.get("recess_outline_xy", [[0.47, -2.31], [0.83, -2.25], [0.9, -2.03], [0.57, -2.0]])
    loc2 = []
    for (x, y) in rq:   # W1's recess outline projected onto the socket plane
        z = O.z - (N.x * (x - O.x) + N.y * (y - O.y)) / N.z
        P = Vector((x, y, z)) - O
        loc2.append((P.dot(U), P.dot(V)))
    depth = s.get("recess_depth", 0.09)
    L = lambda A, B, t: Vector(A).lerp(Vector(B), t)
    leds = []      # (p0, p1, width)
    projs = []     # (a, b, radius)
    if len(loc2) == 9:
        # Y-shaped recess: stem top = pts 0-1, inner arm tips 3-4, outer arm tips 6-7, crotch 5
        ol = offset_poly(loc2, 0.003)
        q = [Vector(p) for p in ol]
        F = (q[2] + q[5] + q[8]) / 3
        St = (q[0] + q[1]) / 2
        # LED Y along the centre lines, one projector at each of the three ends (no bright outline ring)
        Aa = (q[3] + q[4]) / 2; Bb = (q[6] + q[7]) / 2
        for (tgt, t) in ((St, 0.62), (Aa, 0.52), (Bb, 0.52)):
            leds.append((tuple(F), tuple(L(F, tgt, t)), 0.0075))
        half = min((q[0] - q[1]).length, (q[2] - q[8]).length) / 2
        rr = max(0.012, min(0.021, half - 0.017))
        for (tgt, t, k) in ((St, 0.80, 1.0), (Aa, 0.78, 0.85), (Bb, 0.78, 0.85)):
            c = L(F, tgt, t); projs.append((c.x, c.y, rr * k))
    else:
        quad = loc2
        q = [Vector(p) for p in offset_poly(quad, 0.003)]
        def cut(i, c):
            p, a_, b_ = q[i], q[i - 1], q[(i + 1) % 4]
            return [p + (a_ - p).normalized() * c, p + (b_ - p).normalized() * c]
        ol = [tuple(q[0])] + [tuple(v) for v in cut(1, 0.05)] + [tuple(q[2])] + [tuple(v) for v in cut(3, 0.06)]
        cen = sum(q, Vector((0, 0))) / 4
        yc = tuple(L(cen, (q[0] + q[1]) / 2, 0.15))
        for p1 in (L(cen, q[0], 0.78), L(cen, q[1], 0.70), L(cen, (q[2] + q[3]) / 2, 0.78)):
            leds.append((yc, tuple(p1), 0.0085))
        inner = offset_poly(ol, 0.017)
        leds.append((inner[0], inner[1], 0.006))
        pj1 = L(cen, q[3], 0.48); pj2 = L(cen, q[2], 0.50)
        projs = [(pj1.x, pj1.y, 0.028), (pj2.x, pj2.y, 0.024)]
    fit = surface_fit(trees, O, U, V, N, ol) if trees else (lambda a, b: 0.0)
    # housing: black bezel with a deep pocket, top 1 mm under the skin
    hb = bmesh.new()
    ft, sg, _ = prism_w(hb, ol, -depth + 0.004, -0.001, 0)
    bmesh.ops.inset_region(hb, faces=[ft], thickness=0.006, depth=0.0, use_even_offset=True)
    bmesh.ops.inset_region(hb, faces=[ft], thickness=0.0012, depth=-sg * min(0.040, depth - 0.012), use_even_offset=True)
    # chrome reflector cups + projector lenses inside the pocket
    for (ca, cb, rr) in projs:
        rev_local(hb, [(-0.036, 0), (-0.036, rr * 0.45), (-0.029, rr * 0.8), (-0.022, rr), (-0.0205, rr), (-0.0205, rr * 0.86),
                       (-0.027, rr * 0.7), (-0.032, rr * 0.42), (-0.032, 0)], 40, 1, ca, cb)
        rev_local(hb, [(-0.031, 0), (-0.031, rr * 0.55), (-0.025, rr * 0.52), (-0.0225, rr * 0.35), (-0.021, 0)], 32, 2, ca, cb)
    warp(hb, fit)
    to_world(hb, U, V, N)
    both(hb, "Details_HeadLight_#_Housing", ["Black_Gloss", "Chrome", "Black_Gloss"], coll, tuple(O), bevel=(0.001, 2, 30))
    eb = bmesh.new()
    for (p0, p1, wd) in leds:
        bar(eb, tuple(p0), tuple(p1), wd, -0.019, -0.0145, 0, taper=1.0)
    warp(eb, fit)
    to_world(eb, U, V, N)
    both(eb, "Details_HeadLight_#_LED", ["Head_Light_Emit"], coll, tuple(O))
    lb = bmesh.new()
    ft, sg, _ = prism_w(lb, offset_poly(ol, 0.0065), -0.013, -0.0035, 0)
    bmesh.ops.inset_region(lb, faces=[ft], thickness=0.0012, depth=sg * 0.0008, use_even_offset=True)   # face ~2.5 mm under skin
    warp(lb, fit)
    to_world(lb, U, V, N)
    both(lb, "Details_HeadLight_#_Lens", ["Head_Light_Lens"], coll, tuple(O), bevel=(0.0008, 2, 25))


# ---------------------------------------------------------------- taillights + rear strip
Y_TAIL = [(-0.255, -0.011), (-0.250, 0.013), (0.035, 0.016), (0.220, 0.050), (0.256, 0.040),
          (0.105, 0.002), (0.240, -0.038), (0.210, -0.050), (0.035, -0.014)]


def hull2d(pts):
    P = sorted(set((round(a, 6), round(b, 6)) for (a, b) in pts))
    if len(P) < 3:
        return P
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def proj_outline(pts_xz, O, U, V, N):
    """World (x, z) outline points on a near-vertical face -> local (a, b) on the socket plane."""
    out = []
    for (x, z) in pts_xz:
        y = O.y - (N.x * (x - O.x) + N.z * (z - O.z)) / N.y
        P = Vector((x, y, z)) - O
        out.append((P.dot(U), P.dot(V)))
    return out


def taillight(S, coll):
    s = S["taillight_L"]
    O = Vector(s["location"])
    U, V, N = frame(s["normal"], (0, 0, 1))      # V points up
    if "recess_outline_xz" in s:                 # W1 cut a recess: fill it
        ol = offset_poly(proj_outline(s["recess_outline_xz"], O, U, V, N), 0.002)
        depth = s.get("recess_depth", 0.04)
        wsh = 0.0
    else:                                        # surface-mounted on the flat area
        fa = s.get("flat_area_xz", [[0.3, 0.74], [0.84, 0.84]])
        O = Vector(((fa[0][0] + fa[1][0]) / 2, O.y, (fa[0][1] + fa[1][1]) / 2))
        sx = (abs(fa[1][0] - fa[0][0]) - 0.02) / 0.511
        ol = [(a * sx, b) for (a, b) in Y_TAIL]
        depth = 0.0
        wsh = 0.024
    # bounding box of the lamp in local coords, used to lay out the glowing Y
    a0 = min(p[0] for p in ol); a1 = max(p[0] for p in ol)
    b0 = min(p[1] for p in ol); b1 = max(p[1] for p in ol)
    A = lambda t: a0 + (a1 - a0) * t
    B = lambda t: b0 + (b1 - b0) * t
    hb = bmesh.new()
    # housing fills the convex hull (covers any hull-shaped body cut); the red lens keeps the Y outline
    ft, sg, _ = prism_w(hb, hull2d(ol), -max(depth, 0.03) + 0.004 + wsh, 0.002 + wsh, 0)
    bmesh.ops.inset_region(hb, faces=[ft], thickness=0.005, depth=0.0, use_even_offset=True)
    bmesh.ops.inset_region(hb, faces=[ft], thickness=0.001, depth=-sg * 0.022, use_even_offset=True)
    to_world(hb, U, V, N)
    both(hb, "Details_TailLight_#_Housing", ["Black_Gloss"], coll, tuple(O), bevel=(0.001, 2, 30))
    # glowing Y: stem along the inboard part, fork at ~60 % toward the outboard end
    eb = bmesh.new()
    fork = (A(0.58), B(0.50))
    wl0, wl1 = -0.012 + wsh, -0.005 + wsh
    bar(eb, (A(0.03), B(0.50)), fork, 0.010, wl0, wl1, 0, taper=1.0)
    bar(eb, fork, (A(0.95), B(0.86)), 0.010, wl0, wl1, 0, taper=0.65)
    bar(eb, fork, (A(0.90), B(0.14)), 0.010, wl0, wl1, 0, taper=0.65)
    # secondary thin glow lines parallel to the fork arms (layered look)
    bar(eb, (A(0.66), B(0.66)), (A(0.86), B(0.88)), 0.003, wl0, wl1, 0, taper=0.5)
    bar(eb, (A(0.66), B(0.34)), (A(0.82), B(0.12)), 0.003, wl0, wl1, 0, taper=0.5)
    to_world(eb, U, V, N)
    both(eb, "Details_TailLight_#_Emit", ["Tail_Light_Emit"], coll, tuple(O))
    lb = bmesh.new()
    ft, sg, _ = prism_w(lb, offset_poly(ol, 0.0055), -0.018 + wsh, 0.0 + wsh, 0)
    bmesh.ops.inset_region(lb, faces=[ft], thickness=0.004, depth=sg * 0.003, use_even_offset=True)
    to_world(lb, U, V, N)
    both(lb, "Details_TailLight_#_Lens", ["Tail_Light_Lens"], coll, tuple(O), bevel=(0.0007, 2, 25))
    # thin strip across the rear joining both lamps
    st = S.get("tailstrip")
    if st and "recess_outline_xz" in st:
        C = Vector(st["location"]); U2, V2, N2 = frame(st["normal"], (0, 0, 1))
        sol = offset_poly(proj_outline(st["recess_outline_xz"], C, U2, V2, N2), 0.001)
        sd = st.get("recess_depth", 0.02); sw = 0.0
    else:
        C = Vector((0.0, O.y, O.z + B(0.5) * V.z)); U2, V2, N2 = U, V, N
        ins = O.x + A(0.0) * U.x + 0.01
        sol = [(-ins, -0.007), (ins, -0.007), (ins, 0.007), (-ins, 0.007)]
        sd = 0.0; sw = 0.012
    smin = min(p[1] for p in sol); smax = max(p[1] for p in sol); smid = (smin + smax) / 2
    sa = max(abs(p[0]) for p in sol)
    for nm, mat, poly, w0, w1, bev in (
            ("Details_TailStrip_Housing", "Black_Gloss", sol, -max(sd, 0.015) + 0.003 + sw, -0.001 + sw, (0.0005, 1, 30)),
            ("Details_TailStrip_Emit", "Tail_Light_Emit", [(-sa + 0.006, smid - 0.003), (sa - 0.006, smid - 0.003), (sa - 0.006, smid + 0.003), (-sa + 0.006, smid + 0.003)],
             -0.0072 + sw, -0.0052 + sw, None),
            ("Details_TailStrip_Lens", "Tail_Light_Lens", offset_poly(sol, 0.0008), -0.0045 + sw, -0.0015 + sw, (0.0004, 1, 30))):
        sb = bmesh.new()
        ft, sg, _ = prism_w(sb, poly, w0, w1, 0)
        if nm.endswith("Housing"):
            bmesh.ops.inset_region(sb, faces=[ft], thickness=0.0015, depth=-sg * 0.006, use_even_offset=True)
        to_world(sb, U2, V2, N2)
        finish(sb, nm, [mat], coll, tuple(C), bevel=bev)
        sb.free()


# ---------------------------------------------------------------- mirrors
def mirror(S, coll):
    s = S["mirror_L"]
    O = Vector(s["location"])
    pc = Vector((0.175, 0.045, 0.100))         # pod center relative to socket
    a, bz = 0.095, 0.040                        # half width (x), half height (z)
    yf, yr = -0.075, 0.040                      # nose / mirror face (relative to pod center)
    pb = bmesh.new()
    # angular wedge section (x outboard, z up): flat top that drops outboard, sharp outer edge, cut-under belly
    sec = [(-1.00, -0.55), (-0.92, 0.95), (0.55, 1.00), (1.00, 0.30), (0.88, -0.55), (0.35, -1.00), (-0.70, -1.00)]
    # stations along y (nose -> face): (t, scale x, scale z, z drop)
    stn = [(0.00, 0.30, 0.38, 0.012), (0.10, 0.55, 0.62, 0.008), (0.30, 0.82, 0.86, 0.004), (0.60, 0.97, 0.98, 0.001), (1.00, 1.00, 1.00, 0.0)]
    rings = []
    for (t, fx, fz, dz) in stn:
        y = yf + (yr - yf) * t
        ring = []
        for (sx_, sz_) in sec:
            x = a * fx * sx_
            z = bz * fz * sz_ - 0.12 * x + dz
            ring.append(pb.verts.new((pc.x + x, pc.y + y, pc.z + z)))
        rings.append(ring)
    NP = len(sec)
    for k in range(len(stn) - 1):
        for q in range(NP):
            q2 = (q + 1) % NP
            pb.faces.new([rings[k][q], rings[k + 1][q], rings[k + 1][q2], rings[k][q2]])
    nose = pb.faces.new(list(reversed(rings[0])))
    back = pb.faces.new(rings[-1])
    back.normal_update()
    sg = 1.0 if back.normal.y > 0 else -1.0
    bmesh.ops.inset_region(pb, faces=[back], thickness=0.0055, depth=0.0, use_even_offset=True)
    bmesh.ops.inset_region(pb, faces=[back], thickness=0.0015, depth=-sg * 0.007, use_even_offset=True)
    back.material_index = 1
    both(pb, "Details_Mirror_#_Housing", ["Paint", "Chrome"], coll, tuple(O), sharp_deg=28, bevel=(0.0025, 3, 25))
    # stalk: angular blade from the door top to the pod underside
    sb = bmesh.new()
    p0 = Vector((0.0, 0.010, -0.012)); p1 = Vector((pc.x - 0.040, pc.y + 0.000, pc.z - 0.012))
    d = (p1 - p0).normalized()
    cdir = Vector((0, 1, 0)); cdir = (cdir - d * cdir.dot(d)).normalized()
    tdir = d.cross(cdir).normalized()
    sec = [(-0.5, 0), (-0.3, 0.5), (0.35, 0.5), (0.5, 0), (0.35, -0.5), (-0.3, -0.5)]
    rr = []
    for (p, chord, th) in ((p0, 0.070, 0.016), (p1, 0.042, 0.011)):
        rr.append([sb.verts.new(p + cdir * (u * chord) + tdir * (v * th)) for (u, v) in sec])
    m = len(sec)
    for i in range(m):
        i2 = (i + 1) % m
        sb.faces.new([rr[0][i], rr[1][i], rr[1][i2], rr[0][i2]])
    sb.faces.new(rr[0]); sb.faces.new(list(reversed(rr[1])))
    both(sb, "Details_Mirror_#_Stalk", ["Black_Plastic"], coll, tuple(O), bevel=(0.0015, 2, 30))


# ---------------------------------------------------------------- rear spoiler (D9: low integrated blade)
def deck_edge_points(S):
    de = S.get("deck_edge")
    pts = []
    if de:
        raw = de.get("points", de) if isinstance(de, dict) else de
        for p in raw:
            if isinstance(p, (list, tuple)) and len(p) == 3:
                pts.append(tuple(float(v) for v in p))
    if not pts:   # fallback measured from body.blend 19:17
        pts = [(x / 10.0, 2.315, 0.746 + 0.012 * (abs(x) / 8.0) ** 2) for x in range(-8, 9)]
    pts.sort()
    return pts


def spoiler(S, coll):
    pts = deck_edge_points(S)
    xmax = min(0.82, max(abs(p[0]) for p in pts) - 0.02)
    def edge_at(x):
        for k in range(len(pts) - 1):
            (x0, y0, z0), (x1, y1, z1) = pts[k], pts[k + 1]
            if x0 <= x <= x1:
                t = (x - x0) / (x1 - x0) if x1 > x0 else 0.0
                return y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
        p = pts[0] if x < pts[0][0] else pts[-1]
        return p[1], p[2]
    slope = 0.065          # deck rises toward the front by ~6.5 cm per m
    chord = 0.17
    H = 0.050              # proud height at the trailing edge
    TE = 0.016             # deck_edge points sit 15 mm ahead of the tail face; end flush with it
    def section(x, grow=0.0):
        ye, ze = edge_at(x)
        zd = lambda y: ze + (ye - y) * slope
        sec = []
        n = 10
        # upper surface LE -> TE (kick-up curve)
        for k in range(n + 1):
            s_ = k / n
            y = ye - chord + (chord + TE) * s_
            sec.append((y, zd(y) + 0.004 + (H - 0.004 + grow) * s_ ** 1.7))
        sec.append((ye + TE, ze + H - 0.016))          # trailing edge face bottom
        sec.append((ye + TE - 0.016, ze - 0.004))              # underside back onto the deck (embedded)
        sec.append((ye - chord + 0.004, zd(ye - chord) - 0.004))
        sec.append((ye - chord - 0.004 - grow, zd(ye - chord) - 0.002))
        return sec
    xs = [-xmax + 2 * xmax * k / 24 for k in range(25)]
    bb = bmesh.new()
    rings = [[bb.verts.new((x, y, z)) for (y, z) in section(x)] for x in xs]
    m = len(rings[0])
    for k in range(len(xs) - 1):
        for i in range(m):
            i2 = (i + 1) % m
            bb.faces.new([rings[k][i], rings[k + 1][i], rings[k + 1][i2], rings[k][i2]])
    bb.faces.new(rings[0]); bb.faces.new(list(reversed(rings[-1])))
    finish(bb, "Details_Spoiler_Blade", ["Carbon"], coll, (0, 0, 0), sharp_deg=25, bevel=(0.0012, 2, 25))
    bb.free()
    # small angular end caps
    eb = bmesh.new()
    ye, ze = edge_at(xmax)
    zd = lambda y: ze + (ye - y) * slope
    cap = [(ye - chord - 0.010, zd(ye - chord) - 0.004), (ye - chord + 0.030, zd(ye - chord) + 0.014),
           (ye + TE - 0.004, ze + H + 0.010), (ye + TE + 0.003, ze + H + 0.004), (ye + TE + 0.001, ze + H - 0.022), (ye + TE - 0.020, ze - 0.006)]
    prism_x(eb, cap, xmax - 0.002, xmax + 0.007, 0)
    both(eb, "Details_Spoiler_EndCap_#", ["Carbon"], coll, (0, 0, 0), bevel=(0.0012, 2, 30))


# ---------------------------------------------------------------- exhaust
def exhaust(S, coll):
    s = S["exhaust"]
    O = Vector(s["location"])
    U, V, N = frame(s["normal"], (0, 0, 1))
    co = s.get("cutout_outline_xz", [[-0.17, 0.4], [-0.12, 0.34], [0.12, 0.34], [0.17, 0.4], [0.12, 0.46], [-0.12, 0.46]])
    ol = offset_poly([(x - O.x, z - O.z) for (x, z) in co], 0.002)
    cd = s.get("cutout_depth", 0.18)
    sb = bmesh.new()
    ft, sg, _ = prism_w(sb, ol, -cd + 0.005, 0.010, 0)
    bmesh.ops.inset_region(sb, faces=[ft], thickness=0.004, depth=sg * 0.003, use_even_offset=True)
    bmesh.ops.inset_region(sb, faces=[ft], thickness=0.007, depth=0.0, use_even_offset=True)
    bmesh.ops.inset_region(sb, faces=[ft], thickness=0.001, depth=-sg * 0.016, use_even_offset=True)
    to_world(sb, U, V, N)
    finish(sb, "Details_Exhaust_Surround", ["Black_Gloss"], coll, tuple(O), bevel=(0.0012, 2, 30))
    sb.free()
    tb = bmesh.new()
    hh = max(abs(p[1]) for p in ol)
    R = min(0.045, hh - 0.016)
    sp = 1.732 * R + 0.007
    for ca in (-sp, 0.0, sp):
        # chrome hex tip with rolled lip
        rev_local(tb, [(-0.20, R - 0.004), (0.010, R - 0.004), (0.016, R - 0.002), (0.018, R), (0.014, R + 0.0015),
                       (-0.20, R + 0.0015)], 6, 0, ca, 0.0, a0=RAD(90))
        # dark inner liner and a deep baffle
        rev_local(tb, [(-0.20, R - 0.0085), (0.008, R - 0.0085), (0.008, R - 0.0042), (-0.20, R - 0.0042)], 6, 1, ca, 0.0, a0=RAD(90))
        rev_local(tb, [(-0.07, 0), (-0.07, R - 0.006), (-0.064, R - 0.006), (-0.060, R * 0.45), (-0.058, 0)], 6, 1, ca, 0.0, a0=RAD(90))
    to_world(tb, U, V, N)
    finish(tb, "Details_Exhaust_Tips", ["Chrome", "Black_Gloss"], coll, tuple(O), sharp_deg=30, bevel=(0.0008, 2, 30))
    tb.free()


# ---------------------------------------------------------------- body probe (fit wiper and intake fins to body.blend)
def body_probe(names=("Body_Glass", "Body_Intakes", "Body_Shell", "Body_Interior")):
    """Append the named body objects, build world-space BVH trees, then remove everything again."""
    from mathutils.bvhtree import BVHTree
    path = os.path.join(PARTS, "body.blend")
    if not os.path.exists(path):
        print("no body.blend, wiper/fins use defaults", flush=True)
        return {}
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in names]
    tmp = bpy.data.collections.new("w2_probe")
    bpy.context.scene.collection.children.link(tmp)
    for o in dst.objects:
        if o is not None:
            tmp.objects.link(o)
    dg = bpy.context.evaluated_depsgraph_get()
    trees = {}
    for o in dst.objects:
        if o is None or o.type != 'MESH':
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        vs = [o.matrix_world @ v.co for v in me.vertices]
        ps = [list(p.vertices) for p in me.polygons]
        trees[o.name] = BVHTree.FromPolygons(vs, ps)
        ev.to_mesh_clear()
    for o in list(tmp.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(tmp)
    bpy.data.orphans_purge(do_recursive=True)
    print("body probe:", sorted(trees), flush=True)
    return trees


def ray_first(trees, names, origin, direction, dist=10.0):
    best = None
    for n in names:
        t = trees.get(n)
        if t is None:
            continue
        loc, nrm, idx, d = t.ray_cast(Vector(origin), Vector(direction).normalized(), dist)
        if loc is not None and (best is None or d < best[3]):
            best = (loc, nrm, n, d)
    return best


# ---------------------------------------------------------------- windscreen wiper (single, centre pivot, parked flat)
def wiper(trees, coll):
    base = []
    for k in range(-14, 15):
        x = k * 0.05
        hit = None
        for j in range(160):
            y = -1.45 + j * 0.005
            h = ray_first(trees, ["Body_Glass"], (x, y, 3.0), (0, 0, -1))
            if h is not None:
                hit = h
                break
        if hit is not None:
            loc, nrm = hit[0], hit[1]
            if nrm.z < 0:
                nrm = -nrm
            base.append((x, loc, nrm))
    if len(base) < 5:
        base = [(k * 0.05, Vector((k * 0.05, -0.915, 0.797)), Vector((0, -0.35, 0.94))) for k in range(-12, 13)]
        print("wiper: default base line", flush=True)
    xs_min = min(b[0] for b in base); xs_max = max(b[0] for b in base)
    def at(x):   # base point a bit up the glass, and the glass normal
        for k in range(len(base) - 1):
            (x0, p0, n0), (x1, p1, n1) = base[k], base[k + 1]
            if x0 <= x <= x1:
                t = (x - x0) / (x1 - x0)
                p = p0.lerp(p1, t); n = n0.lerp(n1, t).normalized()
                up = Vector((0, 1, 0)); up = (up - n * up.dot(n)).normalized()   # up the glass slope
                return p + up * 0.035, n, up
        return at(min(max(x, xs_min + 1e-4), xs_max - 1e-4))
    wb = bmesh.new()
    PLA, MET = 0, 1
    def loft(x0, x1, nseg, sec_fn, mi):
        rings = []
        for k in range(nseg + 1):
            x = x0 + (x1 - x0) * k / nseg
            p, n, up = at(x)
            rings.append([wb.verts.new(p + up * b + n * h) for (b, h) in sec_fn(k / nseg)])
        m = len(rings[0])
        for k in range(nseg):
            for i in range(m):
                i2 = (i + 1) % m
                f = wb.faces.new([rings[k][i], rings[k + 1][i], rings[k + 1][i2], rings[k][i2]]); f.material_index = mi
        for r, rev in ((rings[0], True), (rings[-1], False)):
            f = wb.faces.new(list(reversed(r)) if rev else r); f.material_index = mi
    xe = xs_max - 0.06
    # blade: rubber-and-spoiler profile, tapered ends
    loft(-0.02, xe, 40, lambda t: [(-0.007, 0.0015), (0.007, 0.0015), (0.0045, 0.010 * (0.6 + 0.4 * math.sin(math.pi * t))), (-0.003, 0.015 * (0.6 + 0.4 * math.sin(math.pi * t)))], PLA)
    # arm: flat angular bar over the blade from the pivot to ~60 % of the blade
    loft(-0.045, 0.42, 20, lambda t: [(-0.006 + 0.002 * t, 0.012), (0.006 - 0.002 * t, 0.012), (0.0045 - 0.0015 * t, 0.022 - 0.004 * t), (-0.0045 + 0.0015 * t, 0.022 - 0.004 * t)], PLA)
    # pivot cap + nut
    p, n, up = at(-0.045)
    vs = revolve(wb, [(0, 0), (0, 0.016), (0.010, 0.016), (0.016, 0.011), (0.020, 0.0), ], 24, PLA)
    vs += revolve(wb, [(0.019, 0), (0.019, 0.0055), (0.024, 0.0055), (0.0245, 0)], 6, MET)
    m = Matrix.Translation(p + n * 0.004) @ Vector((1, 0, 0)).rotation_difference(n).to_matrix().to_4x4()
    bmesh.ops.transform(wb, matrix=m, verts=vs)
    finish(wb, "Details_Wiper", ["Black_Plastic", "Black_Gloss"], coll, (0, 0, 0), sharp_deg=35, bevel=(0.0008, 1, 35))
    wb.free()


# ---------------------------------------------------------------- side intake fins
def intake_fins(S, trees, coll):
    s = S.get("side_intake_L")
    if not s:
        return
    O = Vector(s["location"]); n = Vector(s["normal"]).normalized()
    ol = s.get("outline_yz", [[0.26, 0.4], [0.78, 0.4], [0.84, 0.62], [0.4, 0.62]])
    (yb0, zb), (yb1, _), (yt1, zt), (yt0, _) = ol
    xplane = lambda y, z: O.x - (n.y * (y - O.y) + n.z * (z - O.z)) / n.x
    fb = bmesh.new()
    for t in (0.2, 0.4, 0.6, 0.8):
        yb = yb0 + (yb1 - yb0) * t; yt = yt0 + (yt1 - yt0) * t
        z0, z1 = zb + 0.010, zt - 0.010
        y0 = yb + (yt - yb) * 0.04; y1 = yb + (yt - yb) * 0.96
        depth = 0.10
        h = ray_first(trees, ["Body_Intakes", "Body_Interior", "Body_Shell"],
                      Vector((xplane((y0 + y1) / 2, (z0 + z1) / 2), (y0 + y1) / 2, (z0 + z1) / 2)) + n * 0.25, -n)
        if h is not None and 0.03 < h[3] - 0.25 < 0.25:
            depth = h[3] - 0.25 + 0.004
        xo0 = xplane(y0, z0) - 0.014; xo1 = xplane(y1, z1) - 0.014
        # blade in the plane through the slanted fin line and X; thickness along Y
        pts = [(xo0, y0, z0), (xo1, y1, z1), (xo1 - depth, y1, z1), (xo0 - depth, y0, z0)]
        th = 0.0035
        b = [fb.verts.new((x, y - th, z)) for (x, y, z) in pts]
        f = [fb.verts.new((x, y + th, z)) for (x, y, z) in pts]
        for i in range(4):
            i2 = (i + 1) % 4
            fb.faces.new([b[i], b[i2], f[i2], f[i]])
        fb.faces.new(list(reversed(b))); fb.faces.new(f)
    both(fb, "Details_IntakeFins_#", ["Black_Gloss"], coll, (0, 0, 0), bevel=(0.0012, 2, 30))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    trees = body_probe()
    make_mats()
    S = load_sockets()
    coll = bpy.data.collections.new("Details")
    bpy.context.scene.collection.children.link(coll)
    headlight(S, coll, trees); print("headlights", flush=True)
    taillight(S, coll); print("taillights", flush=True)
    mirror(S, coll); print("mirrors", flush=True)
    spoiler(S, coll); print("spoiler", flush=True)
    exhaust(S, coll); print("exhaust", flush=True)
    wiper(trees, coll); print("wiper", flush=True)
    intake_fins(S, trees, coll); print("intake fins", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    print("saved", OUT, flush=True)


main()
