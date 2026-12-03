# Mk00.1L head lug, sketch-based rebuild v11 (2026-12-01; v11 = v10 without the segmented window-end land rounds (Round_Bot/Top/Mid_Land, R 1.0; user: "those edges are still there"); DT_Fill_End (one straight pocket) kept; v10 = v9 without the rim rounds (Round_Bot/Top/Mid/Low_Rim on the core) and the matching plate Break_* lofts (user: rough, "go back to a file that had it normal" -> keep everything else); those edges are sharp again as in v3; v9 = v8 with Rim_Smooth_Win 3 -> 8 mm (v8 still showed a slight wobble); v8 = v7 with smooth rim rounds + plate edge breaks (user: "The areas you highlighted on the plate perimeter look too rough"): the section directions of the Bot/Top/Mid/Low rim rounds and the matching plate Break_* lofts are averaged along the edge over Rim_Smooth_Win (3 mm) so the break width changes gradually instead of jumping facet to facet; same R 0.45, same edges, same stations; v7 = v6 with the TT spigot shortened to 40 mm bonded length past the shoulder (DT stays 70; Spigot_Len split into TT_Spigot_Len / DT_Spigot_Len; tip chamfer, root detail and R 1.0 root round kept; user-approved via the coordinating session 2026-12-01); v6 = v5 with Bond_Gap 0.15 -> 0.30 per side (3M Scotch-Weld DP460 spec: spigot OD = tube ID - 0.60; the spigot bore moves in with the OD so the wall is unchanged; user 2026-12-01: "If what you're asking for is in spec then do it"); v5 = v4 + R 1.0 rounds where the TT and DT spigots meet the seam shoulders (user: "Make it a radius so it goes away"); v4 = v3 + rounds on the acute window-end edges (user: "Radius them so no force collects there") + rib fill behind the steerer (user: "Make the red circles more robust"); built in 3 runs (each < 2 min): HL_STAGE=1 writes the tree and recomputes the plates + core to Band_End_Rear, HL_STAGE=2 the core to DT_Trans_Bore, HL_STAGE=3 the rounds, exports the breps and saves; v3 = v2 + machinability (user: "Thicken it so it can be machined" -> "Remove the defects"): bore-band edge cut to radial steps, 0.1 mm ledge flap cut off flush with the plate step, seam walls 0.5 -> 0.65; v2 = v1 with the neck-root sections exactly as the original (slice of the bored lug: 6 / 8 corners, no y = 0 seam), the neck ledge halves trimmed back to the neck crown, ring zones at 1.5 deg; user: "Make copies and rebuild them with sketches").
# Rebuilds the APPROVED (LOCKED 2026-11-29) head lug plates_v8b - core + two bonded plates - as three PartDesign bodies in one
# FreeCAD file, every feature from a sketch (Pad / Pocket / Revolution / Groove / Additive+Subtractive Loft), replaying the real
# construction:
#   outer skin  = Mk00.1/head_lug_v2/hl_core_v12z.py (ruled side taper with the crotch pinch, nose loft sections, side outline,
#                 neck trims, square-to-round necks, spigots, Ø38/Ø44 steerer bore, IS42 / IS52 cups) - same sketch geometry;
#   one-piece   = Mk00.1L/head_lug/hl1l_1pc_v1.py (steerer relief r(s), neck bores) + plates_v3 neck-bore refill;
#   plates_v8b  = hl1l_plates_v3.py analytic stage (windows to a 4 mm centre wall, cup rings + post kept) and plates stage
#                 (plates = outer skin layer PLATE_T under the plate outline, ledge cut into the core, cable ports).
# Booleans of the original that PartDesign cannot do directly are re-ordered into sketch features:
#   common(pad, keep)      -> side-taper loft, then the side outline pocketed away (rectangle with the outline as a hole);
#   core - plate (ledge)   -> plate footprint cleared, refilled by the side taper / neck sections moved in by PLATE_T;
#   relief - refill        -> relief groove, refill pads, then the nose shaped by a subtractive loft through the nose sections
#                             (frame minus nose curve), which also trims the refill pads where they leave the nose;
#   windows - cup rings    -> window pockets outside the ring zones + ruled subtractive lofts inside them.
# Inputs read (never modified): Mk00.1/Mk001_Skeleton.FCStd, brep_plates_v8b/{plate,window}_outlines.brep (the approved plate
# and window outlines), the approved breps only for the Variables mass rows.
# hand_v4 (2026-12-02) = hand_v3 with the cup-ring blocks cut round (user: "mill the bore curve from the side and take more material off";
#   lug on its side, HT axis along the table Y, ball end mill steps the arc in X/Z): the windows now cut the full outline and the
#   IS42 / IS52 cup rings come back as one Revolution each (radius Ring_Top_R / Ring_Bot_R about the HT axis) -> 2 sketches.
# Run headless: QT_QPA_PLATFORM=offscreen timeout 115 freecadcmd hl_hand_v4.py
# Writes Mk00.1L_HeadLug_sk_v7.FCStd + HL_Core_sk_v7.brep, HL_Plate_Left_sk_v7.brep, HL_Plate_Right_sk_v7.brep next to this script.
import FreeCAD as App, Part, math, numpy as np
V = App.Vector
G = "/run/media/tanner/Tritium/01-code-home/bike_project/git_repo/MKxx-Gravel-Bikes/"

def unit(v): w = V(v); w.normalize(); return w
def mplace(O, e1, e2):
    ez = e1.cross(e2)
    return App.Placement(App.Matrix(e1.x, e2.x, ez.x, O.x, e1.y, e2.y, ez.y, O.y, e1.z, e2.z, ez.z, O.z, 0, 0, 0, 1))
def poly(pts, closed=True):
    n = len(pts); out = []
    for i in range(n if closed else n - 1):
        a, b = pts[i], pts[(i + 1) % n]; out.append(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)))
    return out
def sk_shape(pl, geos):
    es = [g.toShape() for g in geos]; w = [Part.Wire(x) for x in Part.sortEdges(es)]
    c = Part.makeCompound(w); c.Placement = pl; return c

Lseg = lambda p, q: Part.LineSegment(V(p[0], p[1], 0), V(q[0], q[1], 0))
def build(P=None):
    S = {}                               # name -> (placement, geos)
    if P is None:
        skd = App.openDocument(G + "Mk00.1/Mk001_Skeleton.FCStd"); sh = skd.getObject("Points"); P = {}
        for r in range(2, 60):
            try: n = sh.get("A%d" % r)
            except Exception: break
            P[n] = V(float(sh.get("B%d" % r)), 0, float(sh.get("D%d" % r)))
        App.closeDocument(skd.Name)
    g = {"P": P, "S": S}
    W = 59.0; S_T, S_D = 54.0, 74.0
    aHT = unit(P["HT_Bottom"] - P["HT_Top"]); nf = V(-aHT.z, 0, aHT.x)
    dTT = unit(P["TT_Rear"] - P["TT_Front"]); vTT = V(dTT.z, 0, -dTT.x)
    dDT = unit(P["BB_Centre"] - P["DT_Front"]); vDT = V(dDT.z, 0, -dDT.x)
    TT = lambda s, w=0: P["TT_Front"] + dTT * s + vTT * w
    DT = lambda s, w=0: P["DT_Front"] + dDT * s + vDT * w
    HT = lambda s, n=0: P["HT_Top"] + aHT * s + nf * n
    g.update(aHT=aHT, nf=nf, dTT=dTT, vTT=vTT, dDT=dDT, vDT=vDT, TT=TT, DT=DT, HT=HT, S_T=S_T, S_D=S_D)
    TT_OD, TT_WT, DT_OD, DT_WT = 36.0, 1.3, 48.0, 1.5
    R_TT, R_DT = 38.1 / 2, 44.5 / 2
    R_TT_SEAM, R_DT_SEAM = TT_OD / 2, DT_OD / 2
    R_NOSE = W / 2; RING_ADD = 1.0; HW_END = R_NOSE + RING_ADD
    g.update(TT_OD=TT_OD, TT_WT=TT_WT, DT_OD=DT_OD, DT_WT=DT_WT, R_TT=R_TT, R_DT=R_DT, R_TT_SEAM=R_TT_SEAM, R_DT_SEAM=R_DT_SEAM, HW_END=HW_END)
    HW_PTS = [(0, 24.5), (15, 24.5), (40, 23.8), (70, 26.0), (100, 29.0), (115, 30.5), (130, 30.5)]
    RF_PTS = [(0, 24.5), (15, 24.5), (40, 23.8), (70, 25.5), (105, 29.5), (130, 29.5)]
    def _pchip(P_):
        xs_ = [p[0] for p in P_]; ys_ = [p[1] for p in P_]; n_ = len(P_)
        d_ = [(ys_[i + 1] - ys_[i]) / (xs_[i + 1] - xs_[i]) for i in range(n_ - 1)]
        m_ = [d_[0]] + [0.0 if d_[i - 1] * d_[i] <= 0 else 2 / (1 / d_[i - 1] + 1 / d_[i]) for i in range(1, n_ - 1)] + [d_[-1]]
        def f(x):
            x = min(max(x, xs_[0]), xs_[-1])
            for i in range(n_ - 1):
                if x <= xs_[i + 1]:
                    h = xs_[i + 1] - xs_[i]; t = (x - xs_[i]) / h
                    return (2*t**3 - 3*t**2 + 1) * ys_[i] + (t**3 - 2*t**2 + t) * h * m_[i] + (-2*t**3 + 3*t**2) * ys_[i + 1] + (t**3 - t**2) * h * m_[i + 1]
            return ys_[-1]
        return f
    _hwc, _rfc = _pchip(HW_PTS), _pchip(RF_PTS)
    hw_pinch = _hwc; g["hw"] = _hwc; g["rf"] = _rfc
    def xline(p1, d1, p2, d2):
        t = np.linalg.solve(np.array([[d1.x, -d2.x], [d1.z, -d2.z]]), np.array([p2.x - p1.x, p2.z - p1.z]))[0]
        return p1 + d1 * t
    def fillet(Pc, d1, d2, R):
        th = math.acos(max(-1, min(1, d1.dot(d2)))); Lt = R / math.tan(th / 2)
        return Pc + d1 * Lt, Pc + d2 * Lt, Pc + unit(d1 + d2) * (R / math.sin(th / 2))
    R_CT = 3.0; R_CD = 2.6 * R_CT; WALL_L = 2.8 * R_CT
    WALL_N = 12.0
    while True:
        A_ = xline(TT(0, -R_TT), dTT, HT(0, -WALL_N), aHT); B_ = xline(DT(0, R_DT_SEAM), dDT, HT(0, -WALL_N), aHT)
        TA1, TA2, CA = fillet(A_, dTT, aHT, R_CT)
        TB1, TB2, CB = fillet(B_, aHT * -1, dDT, R_CD)
        if (TB1 - TA2).dot(aHT) >= WALL_L: break
        WALL_N += 0.25
    S_TT_TAN, S_DT_TAN = dTT.dot(TA1 - P["TT_Front"]), dDT.dot(TB2 - P["DT_Front"])
    g.update(R_CT=R_CT, R_CD=R_CD, WALL_N=WALL_N, TA1=TA1, TA2=TA2, TB1=TB1, TB2=TB2)
    _rft = _rfc
    _A0, _B0 = TT(S_T, R_TT), HT(0, _rft(0))
    _nn = lambda p_: (p_ - P["HT_Top"]).dot(nf); _ss = lambda p_: (p_ - P["HT_Top"]).dot(aHT)
    _k0 = (-21.0 - _nn(_A0)) / (_nn(_B0) - _nn(_A0)); S_LVL = _ss(_A0) + _k0 * (_ss(_B0) - _ss(_A0)) + 1.1
    _k1 = (S_LVL - _ss(_A0)) / (_ss(_B0) - _ss(_A0)); P_MEET = _A0 + (_B0 - _A0) * _k1
    g.update(S_LVL=S_LVL, P_MEET=P_MEET)
    FRONT = [HT(s_, _rft(s_) + 2.0) for s_ in sorted(set([round(S_LVL, 3)] + [float(x) for x in range(10, 130, 5)] + [130.0]))]   # v18: 2 mm ahead of the nose tip (the blade loft makes the nose; the outline only trims top, bottom and back)
    _Bd = unit(DT(S_D, -R_DT) - HT(130, -19.5))
    UND_T = S_D
    _HB = HT(130, -19.5); _Xb = xline(_HB, _Bd, DT(0, -R_DT_SEAM), dDT); S_XB = dDT.dot(_Xb - P["DT_Front"])
    _Lt = UND_T - S_XB; _dl = math.acos(max(-1, min(1, _Bd.dot(dDT))))
    R_UND = _Lt / math.tan(_dl / 2); UB1 = _Xb - _Bd * _Lt; UB2 = _Xb + dDT * _Lt
    CU = min((UB2 + vDT * R_UND, UB2 - vDT * R_UND), key=lambda c_: abs((UB1 - c_).Length - R_UND))
    pts = [TT(S_T, R_TT), P_MEET, FRONT[0], FRONT[-1], HT(130, -19.5), UB1]
    # ---- Sk_Blue: side outline (sketch XY -> world XZ) ----
    blue = []
    L = lambda a, b_: blue.append(Part.LineSegment(V(a.x, a.z, 0), V(b_.x, b_.z, 0)))
    def arc(c, R, p, q):
        a1 = math.atan2(p.z - c.z, p.x - c.x); a2 = math.atan2(q.z - c.z, q.x - c.x)
        lo, sw = (a1, (a2 - a1) % (2 * math.pi)) if (a2 - a1) % (2 * math.pi) < math.pi else (a2, (a1 - a2) % (2 * math.pi))
        blue.append(Part.ArcOfCircle(Part.Circle(V(c.x, c.z, 0), V(0, 0, 1), R), lo, lo + sw))
    for i in range(len(pts) - 1):
        if pts[i] is FRONT[0] and pts[i + 1] is FRONT[-1]:
            _bs = Part.BSplineCurve(); _bs.interpolate([V(p_.x, p_.z, 0) for p_ in FRONT]); blue.append(_bs)
        else: L(pts[i], pts[i + 1])
    arc(CU, R_UND, UB1, UB2)
    L(DT(S_D, -R_DT_SEAM), DT(S_D, R_DT_SEAM)); L(DT(S_D, R_DT_SEAM), TB2)
    arc(CB, R_CD, TB2, TB1); L(TB1, TA2); arc(CA, R_CT, TA2, TA1)
    L(TA1, TT(S_T, -R_TT)); L(TT(S_T, -R_TT), pts[0])
    PL_XZ = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), 90))
    S["Outline"] = (PL_XZ, blue)
    Cn = (TA2 + TB1) * 0.5 - nf * 15; cx, cz = Cn.x, Cn.z
    g["Cn"] = Cn
    # ---- HT bore (sketch x = nf, y = aHT, origin HT_Top) ----
    ez = nf.cross(aHT)
    PL_HT = App.Placement(App.Matrix(nf.x, aHT.x, ez.x, P["HT_Top"].x, nf.y, aHT.y, ez.y, 0, nf.z, aHT.z, ez.z, P["HT_Top"].z, 0, 0, 0, 1))
    g["PL_HT"] = PL_HT
    S["HT_Bore"] = (PL_HT, poly([(0, -1), (19.0, -1), (19.0, 55.0), (22.0, 70.0), (22, 119.45), (26.05, 123.5), (26.05, 131), (0, 131)]))
    # ---- nose cut (sketch x = Y, y = nf at HT(-20), extruded along aHT 170) ----
    ez2 = V(0, 1, 0).cross(nf); O = HT(-20)
    PL_N = App.Placement(App.Matrix(0, nf.x, ez2.x, O.x, 1, nf.y, ez2.y, 0, 0, nf.z, ez2.z, O.z, 0, 0, 0, 1))
    r = HW_END + 2.0
    ng = poly([(-80, 0), (-r, 0)], False) + poly([(r, 0), (80, 0)], False) + poly([(80, 0), (80, 80)], False) + poly([(80, 80), (-80, 80)], False) + poly([(-80, 80), (-80, 0)], False)
    ng.append(Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), r), 0, math.pi))
    S["Nose_Cut"] = (PL_N, ng)
    # ---- side taper (ruled loft A -> B) ----
    Yv = V(0, 1, 0)
    sT = (TT(S_T) - P["HT_Top"]).dot(aHT); sD = (DT(S_D) - P["HT_Top"]).dot(aHT)
    lam0, lam1, K = -0.6, 1.6, 1.15
    Aat = lambda l: HT(sT + l * (sD - sT))
    Bat = lambda l: TT(S_T) + (DT(S_D) - TT(S_T)) * l
    wB = lambda l: R_TT + l * (R_DT - R_TT)
    Bp = lambda l: Aat(l) + (Bat(l) - Aat(l)) * K
    wBp = lambda l: hw_pinch(sT + l * (sD - sT)) + (wB(l) - hw_pinch(sT + l * (sD - sT))) * K
    LA = (Aat(lam1) - Aat(lam0)).Length
    tT = (P["TT_Front"] - Aat(lam0)).dot(aHT); tD = (P["DT_Front"] - Aat(lam0)).dot(aHT)
    sA0 = (Aat(lam0) - P["HT_Top"]).dot(aHT)
    OA = Aat(lam0); PL_A = mplace(OA, aHT, Yv)
    HWF = hw_pinch
    Ageo = []
    eB = unit(Bp(lam1) - Bp(lam0)); LB = (Bp(lam1) - Bp(lam0)).Length
    PINCH = 7.0
    _OA = Aat(lam0); _OB = Bp(lam0)
    _uT0 = (xline(TT(0), dTT, Bp(0), eB) - Bp(lam0)).dot(eB); _uD0 = (xline(DT(0), dDT, Bp(0), eB) - Bp(lam0)).dot(eB)
    def _ruling_through(P_):
        best = None
        for _t in np.linspace(tT, tD, 600):
            _u = _uT0 + (_uD0 - _uT0) * (_t - tT) / (tD - tT); _a = _OA + aHT * _t; _b = _OB + eB * _u; _dv = _b - _a
            _mu = (P_ - _a).dot(_dv) / _dv.dot(_dv); _dd = (_a + _dv * _mu - P_).Length
            if best is None or _dd < best[0]: best = (_dd, _t, _u, _mu)
        return best
    PINS = []
    for _nm, _P in (("TT tangent", TA1), ("DT tangent", TB2)):
        _dd, _t, _u, _mu = _ruling_through(_P); _pb = min(PINCH / max(_mu, 0.05), 18.0); PINS.append((_t, _u, _pb))
    PINS.sort(); (tC1, uC1, PB1), (tC2, uC2, PB2) = PINS
    Akn = [0, tT, tC1, tC2, tD, LA]
    # hand build: the head-tube width line is drawn as one straight line or one 3-point arc per segment between the pinch
    # knots (the same segments the side loft rules to the rear section); the arc's middle point is picked to stay closest
    # to the approved width curve. The nose revolve uses the same lines / arcs, so nose and sides share one edge exactly.
    # hand_v2: the width line is a chain of 5 TANGENT arcs (one per segment between the pinch knots), so the nose has no ring
    # lines: start tangent HW_TH0, knot heights = approved width + HW_DY (fitted once, max 0.35 mm from the approved line)
    HW_TH0 = -0.0128; HW_DY = [0.1716, 0.313, -0.0251, -0.198, 0.1181]
    HWP = []; P0 = (Akn[0], HWF(sA0 + Akn[0])); T0 = (math.cos(HW_TH0), math.sin(HW_TH0))
    for i in range(5):
        P1 = (Akn[i + 1], HWF(sA0 + Akn[i + 1]) + HW_DY[i]); dx, dy = P1[0] - P0[0], P1[1] - P0[1]; Nm = (-T0[1], T0[0])
        r = (dx * dx + dy * dy) / (2 * (dx * Nm[0] + dy * Nm[1])); C = (P0[0] + Nm[0] * r, P0[1] + Nm[1] * r)
        # middle point of the arc: on the circle, at the chord's mid-normal, on the chord's side
        mx, my = 0.5 * (P0[0] + P1[0]), 0.5 * (P0[1] + P1[1]); vx, vy = mx - C[0], my - C[1]; L_ = math.hypot(vx, vy)
        PM = (C[0] + vx / L_ * abs(r), C[1] + vy / L_ * abs(r))
        HWP.append((P0[0], P1[0], P0[1], P1[1], "arc" if abs(r) < 20000 else "line", PM[0], PM[1], abs(r)))   # R > 20 m: straight line (sag < 0.001 mm)
        v = (P1[0] - C[0], P1[1] - C[1]); T1 = (-v[1] / r, v[0] / r)
        if T1[0] < 0: T1 = (-T1[0], -T1[1])
        P0, T0 = P1, T1
    g["HWP"] = HWP
    def a_edge(t0, t1, sg, dy=0.0):
        i = min(range(5), key=lambda k: abs(Akn[k] - t0))
        ta, tb, ya, yb, kind, tm, ym, _ = HWP[i]
        if kind == "line": return Part.LineSegment(V(ta, sg * ya + dy, 0), V(tb, sg * yb + dy, 0))
        return edge_geo(Part.Edge(Part.Arc(V(ta, sg * ya + dy, 0), V(tm, sg * ym + dy, 0), V(tb, sg * yb + dy, 0))), App.Matrix())
    g.update(Akn=Akn, sA0=sA0, LA=LA, PL_A=PL_A, HWF=HWF)
    hwA = lambda tt: HWP[0][2] if tt <= 0 else HWP[-1][3]
    def draw_A(dy=0.0):
        out = []
        for i in range(5): out.append(a_edge(Akn[i], Akn[i + 1], 1, dy))
        out.append(Part.LineSegment(V(LA, hwA(LA) + dy, 0), V(LA, -hwA(LA) + dy, 0)))
        for i in range(4, -1, -1): out.append(a_edge(Akn[i], Akn[i + 1], -1, dy))
        out.append(Part.LineSegment(V(0, -hwA(0) + dy, 0), V(0, hwA(0) + dy, 0)))
        return out
    S["Taper_A"] = (PL_A, draw_A())
    # nose: the region between the HT axis and the width line, revolved 180 deg about the HT axis through the front
    S["Nose"] = (PL_A, [a_edge(Akn[i], Akn[i + 1], 1) for i in range(5)] + [Part.LineSegment(V(LA, hwA(LA), 0), V(LA, 0, 0)),
                 Part.LineSegment(V(LA, 0, 0), V(0, 0, 0)), Part.LineSegment(V(0, 0, 0), V(0, hwA(0), 0))])
    g["a_edge"] = a_edge; g["draw_A"] = draw_A
    g["a_edge"] = a_edge; g["draw_A"] = draw_A
    uT = (xline(TT(0), dTT, Bp(0), eB) - Bp(lam0)).dot(eB); uD = (xline(DT(0), dDT, Bp(0), eB) - Bp(lam0)).dot(eB)
    wBu = lambda u_: wBp(lam0) + (wBp(lam1) - wBp(lam0)) * u_ / LB
    CREASE_ANG = math.radians(34.0)
    u_top = (xline(Bp(0), eB, TT(S_T, R_TT), unit(HT(0, _rft(0)) - TT(S_T, R_TT))) - Bp(lam0)).dot(eB) - 3.0
    u_bot = (xline(Bp(0), eB, HT(130, -19.5), unit(DT(S_D, -R_DT) - HT(130, -19.5))) - Bp(lam0)).dot(eB) + 3.0
    yT_ = max(wBu(u_top) - (uT - u_top) * math.tan(CREASE_ANG), 2.0); yD_ = max(wBu(u_bot) - (u_bot - uD) * math.tan(CREASE_ANG), 2.0)
    Bpts = [(u_top, yT_), (uT, wBu(uT)), (uC1, wBu(uC1) - PB1), (uC2, wBu(uC2) - PB2), (uD, wBu(uD)), (u_bot, yD_), (u_bot, -yD_), (uD, -wBu(uD)), (uC2, -(wBu(uC2) - PB2)), (uC1, -(wBu(uC1) - PB1)), (uT, -wBu(uT)), (u_top, -yT_)]
    PL_B = mplace(Bp(lam0), eB, Yv)
    S["Taper_B"] = (PL_B, poly(Bpts))
    g.update(Bpts=Bpts, PL_B=PL_B)
    keepR = Part.makeLoft([sk_shape(*S["Taper_A"]).Wires[0], sk_shape(*S["Taper_B"]).Wires[0]], True, True)
    g["keepR"] = keepR

    # ---- square-to-round necks + trims ----
    A2 = np.array([[vTT.x, vTT.z], [vDT.x, vDT.z]])
    ax_, az_ = np.linalg.solve(A2, np.array([-R_TT + vTT.dot(P["TT_Front"]), R_DT_SEAM + vDT.dot(P["DT_Front"])]))
    apex = V(ax_, 0, az_); C = V(cx, 0, cz); dv = unit(apex - C); Pdeep = (TA2 + TB1) * 0.5
    upn = V(-dv.z, 0, dv.x)
    if upn.dot(P["TT_Front"] - C) < 0: upn = upn * -1
    g.update(apex=apex, C=C, dv=dv, Pdeep=Pdeep, upn=upn, S_TT_TAN=S_TT_TAN, S_DT_TAN=S_DT_TAN)
    L_TR = 22.0; g["L_TR"] = L_TR
    necks = {}
    for nm, f, d, v, R, Ss, sg in [("TT", TT, dTT, vTT, R_TT_SEAM, S_T, 1), ("DT", DT, dDT, vDT, R_DT_SEAM, S_D, -1)]:
        s0 = max(d.dot(Pdeep - f(0)), Ss - L_TR, (S_TT_TAN if nm == "TT" else S_DT_TAN) + 1.0); u_ = upn * sg
        reg = [C - dv * 200, apex + dv * 200, apex + dv * 200 + u_ * 300, C - dv * 200 + u_ * 300]
        necks[nm] = dict(f=f, d=d, v=v, R=R, Ss=Ss, s0=s0, u_=u_, reg=reg)
    g["necks"] = necks
    # cups
    _n = _nn; _s = _ss
    S_CUP = S_LVL
    S["Top_Cup"] = (PL_HT, poly([(0, -1), (21.0, -1), (21.0, S_CUP + 8.0), (19.0, S_CUP + 10.0), (0, S_CUP + 10.0)]))
    _bA, _bB = HT(130, -19.5), DT(S_D, -R_DT)
    _kb = (-26.05 - _n(_bA)) / (_n(_bB) - _n(_bA)); S_CUPB = min(130.0, _s(_bA) + _kb * (_s(_bB) - _s(_bA)))
    S["Bot_Cup"] = (PL_HT, poly([(0, 131), (26.05, 131), (26.05, S_CUPB - 6.5), (22, S_CUPB - 10.55), (0, S_CUPB - 10.55)]))
    g.update(S_CUP=S_CUP, S_CUPB=S_CUPB)
    # spigots
    BOND, SPG_LEN, SPG_WALL, CHAMF, SPG_ROOT_W, SPG_ROOT_L = 0.30, {"TT": 40.0, "DT": 70.0}, 1.25, 1.0, 1.75, 12.0   # v7: TT spigot 40
    g.update(BOND=BOND, SPG_L=SPG_LEN, SPG_WALL=SPG_WALL, CHAMF=CHAMF, SPG_ROOT_W=SPG_ROOT_W, SPG_ROOT_L=SPG_ROOT_L)
    for nm, f, d, v, ID, Ss in [("TT", TT, dTT, vTT, TT_OD - 2 * TT_WT, S_T), ("DT", DT, dDT, vDT, DT_OD - 2 * DT_WT, S_D)]:
        ro = ID / 2 - BOND; ri = ro - SPG_WALL; ri2 = ro - SPG_ROOT_W; SPG_L = SPG_LEN[nm]
        S["Spigot_" + nm] = (mplace(f(Ss), v, d), poly([(ri2, -0.5), (ro, -0.5), (ro, SPG_L - CHAMF), (ro - CHAMF, SPG_L), (ri, SPG_L), (ri, SPG_ROOT_L + 0.5), (ri2, SPG_ROOT_L)]))
        g["spg_" + nm] = (ro, ri, ri2)
    return g

def neck_sections(g, nm, B0):
    """root section sliced from the lug before the trims (B0) + round sections, as in v12z step 5.
    v18: the side edges of the root section are the real slice curves of the blade (not chords between the slice corners), so the
    neck starts exactly on the blade surface; edges crossing y = 0 (top / bottom) stay straight as before"""
    N = g["necks"][nm]; f, d, v, R, Ss, s0, u_ = N["f"], N["d"], N["v"], N["R"], N["Ss"], N["s0"], N["u_"]; C = g["C"]
    Yv = V(0, 1, 0)
    wires = [w for w in B0.slice(d, d.dot(f(s0))) if u_.dot(w.CenterOfMass - C) > 0]
    w0 = max(wires, key=lambda w: w.Length)
    to2 = lambda p: (p.y, v.dot(p - f(s0)))
    pts = [to2(p.Point) for p in w0.Vertexes]
    cen = (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts))
    quad = sorted(pts, key=lambda q: math.atan2(q[1] - cen[1], q[0] - cen[0]))
    k0 = min(range(len(quad)), key=lambda i: abs(math.atan2(quad[i][1], quad[i][0]) + math.pi / 4)); quad = quad[k0:] + quad[:k0]
    zz = Yv.cross(v)
    frm = lambda O: App.Placement(App.Matrix(Yv.x, v.x, zz.x, O.x, Yv.y, v.y, zz.y, O.y, Yv.z, v.z, zz.z, O.z, 0, 0, 0, 1))
    near = lambda p, q: abs(p[0] - q[0]) < 1e-4 and abs(p[1] - q[1]) < 1e-4
    def side_curve(qa, qb):
        """the slice edge from qa to qb as a 2D B-spline (sketch frame), or None for a straight / y = 0 crossing edge"""
        if qa[0] * qb[0] < 0: return None
        for e in w0.Edges:
            a_, b_ = to2(e.valueAt(e.FirstParameter)), to2(e.valueAt(e.LastParameter))
            if not ((near(a_, qa) and near(b_, qb)) or (near(a_, qb) and near(b_, qa))): continue
            if isinstance(e.Curve, (Part.Line, Part.LineSegment)): return None
            ps = [to2(e.valueAt(e.FirstParameter + (e.LastParameter - e.FirstParameter) * k / 40.0)) for k in range(41)]
            if near(ps[0], qb): ps = ps[::-1]
            ps[0], ps[-1] = qa, qb
            bs_ = Part.BSplineCurve(); bs_.interpolate(Points=[V(x, y, 0) for x, y in ps], Parameters=[k / 40.0 for k in range(41)]); return bs_
        return None
    SC = [side_curve(quad[i], quad[(i + 1) % len(quad)]) for i in range(len(quad))]
    root = [SC[i] if SC[i] is not None else Part.LineSegment(V(quad[i][0], quad[i][1], 0), V(quad[(i + 1) % len(quad)][0], quad[(i + 1) % len(quad)][1], 0))
            for i in range(len(quad))]
    secs = [("%s_Neck_Sk00" % nm, frm(f(s0)), root)]
    angs = [math.atan2(q[1], q[0]) for q in quad]
    def circ_arcs(Rr):
        a = list(angs)
        for i in range(1, len(a)):
            while a[i] <= a[i - 1]: a[i] += 2 * math.pi
        a.append(a[0] + 2 * math.pi)
        return [Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), Rr), a[i], a[i + 1]) for i in range(len(angs))]
    if False:                    # hand_v3: DT neck = one ruled loft, 2 sketches (as TT); was 9 sections
        aa = list(angs)
        for i in range(1, len(aa)):
            while aa[i] <= aa[i - 1]: aa[i] += 2 * math.pi
        aa.append(aa[0] + 2 * math.pi)
        NSEC = 8
        for k in range(1, NSEC + 1):
            lam = k / NSEC; sk_s = s0 + (Ss - s0) * lam
            if k == NSEC: secs.append(("%s_Neck_Sk%02d" % (nm, k), frm(f(sk_s)), circ_arcs(R))); continue
            geos = []
            for i in range(len(quad)):
                qa, qb = quad[i], quad[(i + 1) % len(quad)]; ptsk = []
                for j in range(13):
                    u = j / 12.0; th = aa[i] + (aa[i + 1] - aa[i]) * u
                    if SC[i] is not None: q_ = SC[i].value(u); lx, ly = q_.x, q_.y
                    else: lx, ly = qa[0] + (qb[0] - qa[0]) * u, qa[1] + (qb[1] - qa[1]) * u
                    ptsk.append(V((1 - lam) * lx + lam * R * math.cos(th), (1 - lam) * ly + lam * R * math.sin(th), 0))
                bsk_ = Part.BSplineCurve(); bsk_.interpolate(Points=ptsk, Parameters=[j / 12.0 for j in range(13)]); geos.append(bsk_)
            secs.append(("%s_Neck_Sk%02d" % (nm, k), frm(f(sk_s)), geos))
        ruled = False
    else:
        secs.append(("%s_Neck_Sk01" % nm, frm(f(Ss)), circ_arcs(R))); ruled = True
    return secs, ruled, quad

def trim_poly(g, nm):
    """Beyond_<nm> (s > s0 along the tube, sketch square +-100 x +-150, length Ss - s0 + 60) common Side_<nm> (reg polygon), in XZ"""
    N = g["necks"][nm]; f, d, v = N["f"], N["d"], N["v"]
    O = f(N["s0"]); E_ = f(N["s0"]) + d * (N["Ss"] - N["s0"] + 60)
    q1 = [O + v * -150, O + v * 150, E_ + v * 150, E_ + v * -150]
    F1 = Part.Face(Part.makePolygon([V(p.x, 0, p.z) for p in q1] + [V(q1[0].x, 0, q1[0].z)]))
    F2 = Part.Face(Part.makePolygon([V(p.x, 0, p.z) for p in N["reg"]] + [V(N["reg"][0].x, 0, N["reg"][0].z)]))
    c = F1.common(F2)
    return [(v_.Point.x, v_.Point.z) for v_ in c.Faces[0].OuterWire.OrderedVertexes]

def b0_part(g):
    """the lug before the trims, for the neck root sections: side taper common side-outline pad (no nose/bore at the neck roots)"""
    pl, geos = g["S"]["Outline"]
    w = sk_shape(pl, geos).Wires[0]; f = Part.Face(w); L_ = g["HW_END"] + 1
    pad = f.extrude(V(0, 2 * L_, 0)); pad.translate(V(0, -L_, 0))       # one solid, no seam at y = 0 (the approved neck roots have 6 corners)
    bp, bg = g["S"]["HT_Bore"]                       # the original cut the steerer bore before the common: it splits the underside at the DT root
    bore = Part.Face(sk_shape(bp, bg).Wires[0]).revolve(g["P"]["HT_Top"], g["aHT"], 360)
    return pad.cut(bore).common(g["keepR"])

# =====================================================================================================================
# PartDesign helpers
# =====================================================================================================================
import Sketcher, time, sys, os
T0 = time.time()
def log(*a): print("%6.1f" % (time.time() - T0), *a); sys.stdout.flush()
PL_XZ = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), 90))      # sketch (u, v) -> world (u, 0, v); normal -Y
def PL_Y(y): return App.Placement(V(0, y, 0), App.Rotation(V(1, 0, 0), 90))
def shifted(pl, dy):
    p = App.Placement(pl); p.Base = p.Base + V(0, dy, 0); return p
def edge_geo(e, inv):
    ed = e.copy(); ed.transformShape(inv); c = ed.Curve; a, b = ed.FirstParameter, ed.LastParameter
    p1, p2 = ed.valueAt(a), ed.valueAt(b)
    if isinstance(c, (Part.Line, Part.LineSegment)): return Part.LineSegment(V(p1.x, p1.y, 0), V(p2.x, p2.y, 0))
    if isinstance(c, Part.Circle):
        cc = V(c.Center.x, c.Center.y, 0); r = c.Radius
        if (p1 - p2).Length < 1e-7: return Part.Circle(cc, V(0, 0, 1), r)
        pm = ed.valueAt(0.5 * (a + b)); ang = lambda p: math.atan2(p.y - cc.y, p.x - cc.x)
        t1, t2, tm = ang(p1), ang(p2), ang(pm); tw = 2 * math.pi
        s_, e_ = (t1, t2) if (tm - t1) % tw < (t2 - t1) % tw else (t2, t1)
        return Part.ArcOfCircle(Part.Circle(cc, V(0, 0, 1), r), s_, s_ + (e_ - s_) % tw)
    raise ValueError("edge type %s" % type(c))
def face_geos(faces, pl):
    inv = pl.inverse().toMatrix(); out = []
    for f in faces:
        for w in f.Wires:
            for e in w.OrderedEdges: out.append(edge_geo(e, inv))
    return out
def rect(u0, v0, u1, v1): return poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
Lseg = lambda p, q: Part.LineSegment(V(p[0], p[1], 0), V(q[0], q[1], 0))
XZ = lambda p: (p.x, p.z)
def xz_face(pts): return Part.Face(Part.makePolygon([V(x, 0, z) for x, z in pts] + [V(pts[0][0], 0, pts[0][1])]))
class Builder:
    def __init__(self, doc, body, prefix=""):
        self.doc, self.body, self.px = doc, body, prefix; self.n = 0; self.nsk = 0
    def sk(self, name, pl, geos):
        s = self.body.newObject("Sketcher::SketchObject", self.px + name + "_Sketch"); s.MapMode = "Deactivated"; s.Placement = pl
        for g_ in geos: s.addGeometry(g_)
        self.nsk += 1; return s
    def feat(self, tp, name, prof, **kw):
        f = self.body.newObject("PartDesign::" + tp, self.px + name); f.Profile = prof
        for k, v in kw.items(): setattr(f, k, v)
        if hasattr(f, "Refine"): f.Refine = False
        if hasattr(f, "FuzzyTolerance") and "FuzzyTolerance" not in kw: f.FuzzyTolerance = 0.0   # hand_v2: auto fuzzy lost the Outline_Trim cut
        self.n += 1; return f
    def rev(self, tp, name, prof, **kw): return self.feat(tp, name, prof, ReferenceAxis=(prof, ["V_Axis"]), Angle=360, **kw)
def fix_poly(sk, n, exprs=None):
    """fully constrain a closed polygon sketch (geometry 0..n-1): corners coincident, every corner at a fixed X / Y;
    exprs {(corner, 'x'|'y'): spreadsheet expression} drives the corner coordinates that are plain dimensions"""
    exprs = exprs or {}
    for i in range(n): sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % n, 1))
    for i in range(n):
        p = sk.Geometry[i].StartPoint
        cx = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, i, 1, p.x)); cy = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, i, 1, p.y))
        for k_, c_ in (("x", cx), ("y", cy)):
            if (i, k_) in exprs: sk.setExpression("Constraints[%d]" % c_, exprs[(i, k_)])
def fix_circle(sk, gi, expr):
    c = sk.Geometry[gi].Center
    sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, gi, 3, c.x)); sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, gi, 3, c.y))
    k = sk.addConstraint(Sketcher.Constraint("Diameter", gi, 2 * sk.Geometry[gi].Radius)); sk.setExpression("Constraints[%d]" % k, expr)


# =====================================================================================================================
# v4 rounds: constant-radius rounds on the acute window-end edges, built as ruled subtractive lofts through sections normal to
# the edge (each section = the corner region outside a circle of radius R tangent to both faces). The edge chains and the face
# directions are read from the v3 solids (same construction up to these features).
# =====================================================================================================================
import math as _m
def _dirs_at(shape_faces, P, t):
    out = []
    for f in shape_faces:
        uv = f.Surface.parameter(P); n = f.normalAt(*uv); d = n.cross(t)
        if d.Length < 1e-9: return None
        d.normalize()
        if f.distToShape(Part.Vertex(P + d * 0.03))[0] > f.distToShape(Part.Vertex(P - d * 0.03))[0]: d = d * -1
        out.append(d)
    return out
def smooth_dirs(st, dirs, win=3.0):
    """v8: average each face direction over the stations within +-win mm (arc length) along the chain, then make it normal to t"""
    s_ = [0.0]
    for k in range(1, len(st)): s_.append(s_[-1] + (st[k][0] - st[k - 1][0]).Length)
    out = []
    for i, (P, t, fs) in enumerate(st):
        acc = [V(0, 0, 0), V(0, 0, 0)]
        for j in range(len(st)):
            if abs(s_[j] - s_[i]) <= win:
                w = 1.0 - abs(s_[j] - s_[i]) / (win + 1e-9) * 0.5
                acc[0] += dirs[j][0] * w; acc[1] += dirs[j][1] * w
        res = []
        for a in acc:
            a = a - t * a.dot(t); a.normalize(); res.append(a)
        out.append(res)
    return out
RIM_WIN = 8.0
def _interior(e, faces):
    """interior angle of a CONVEX edge (180 for concave / degenerate)"""
    pm = 0.5 * (e.FirstParameter + e.LastParameter); P = e.valueAt(pm); t = e.tangentAt(pm)
    ds = _dirs_at(faces, P, t)
    if ds is None: return 180.0
    ns = []
    for f in faces:
        uv = f.Surface.parameter(P); ns.append(f.normalAt(*uv))
    if not (ns[0].dot(ds[1]) < 0 and ns[1].dot(ds[0]) < 0): return 180.0
    return _m.degrees(_m.acos(max(-1, min(1, ds[0].dot(ds[1])))))
def chain_from(shape, seeds, amax=76.0):
    """seed edge indices (1-based) -> ordered chain of (edge, [faceA(prism), faceB]) extended both ways while interior < amax"""
    E = shape.Edges
    def faces_of(e): return shape.ancestorsOfType(e, Part.Face)
    chain = [E[i - 1] for i in seeds]
    def neighbours(e):
        res = []
        for v in e.Vertexes:
            for e2 in shape.ancestorsOfType(v, Part.Edge):
                if not e2.isSame(e): res.append((v, e2))
        return res
    def ok(e2):
        fs = faces_of(e2)
        return len(fs) == 2 and _interior(e2, fs) < amax
    # order seeds by connectivity
    ordered = [chain[0]]; rest = chain[1:]
    while rest:
        added = False
        for e in list(rest):
            if any(v.isSame(w) for v in e.Vertexes for w in ordered[-1].Vertexes): ordered.append(e); rest.remove(e); added = True; break
            if any(v.isSame(w) for v in e.Vertexes for w in ordered[0].Vertexes): ordered.insert(0, e); rest.remove(e); added = True; break
        if not added: break
    for end in (0, 1):
        for _ in range(40):
            last = ordered[-1] if end else ordered[0]; other = ordered[-2] if (end and len(ordered) > 1) else (ordered[1] if len(ordered) > 1 else None)
            shared = [v for v in last.Vertexes if other is None or not any(v.isSame(w) for w in other.Vertexes)]
            cands = [e2 for v, e2 in neighbours(last) if any(v.isSame(s_) for s_ in shared) and not any(e2.isSame(x) for x in ordered)]
            cands = [e2 for e2 in cands if ok(e2) and len([f for f in faces_of(e2) if any(f.isSame(g) for g in faces_of(last))]) == 1]
            def _tan_ok(e2):
                vv = [v for v in e2.Vertexes if any(v.isSame(s_) for s_ in shared)][0].Point
                t1 = last.tangentAt(last.Curve.parameter(vv)); t2 = e2.tangentAt(e2.Curve.parameter(vv))
                t0_ = ordered[len(ordered) // 2].tangentAt(0.5 * (ordered[len(ordered) // 2].FirstParameter + ordered[len(ordered) // 2].LastParameter))
                return abs(t1.dot(t2)) > _m.cos(_m.radians(10.0)) and abs(t2.dot(t0_)) > _m.cos(_m.radians(35.0))
            cands = [e2 for e2 in cands if _tan_ok(e2)]
            if len(cands) != 1: break
            if end: ordered.append(cands[0])
            else: ordered.insert(0, cands[0])
    return [(e, faces_of(e)) for e in ordered]
def chain_stations(chain, step=0.35):
    """points along the ordered chain with tangent oriented along the chain and the two faces"""
    st = []; prevP = None
    for k, (e, fs) in enumerate(chain):
        a0, a1 = e.FirstParameter, e.LastParameter
        p0, p1 = e.valueAt(a0), e.valueAt(a1)
        if k + 1 < len(chain):
            nxt = chain[k + 1][0]
            if any((p0 - v.Point).Length < 1e-6 for v in nxt.Vertexes): a0, a1 = a1, a0
        elif k > 0:
            prv = chain[k - 1][0]
            if any((p1 - v.Point).Length < 1e-6 for v in prv.Vertexes): a0, a1 = a1, a0
        n = max(1, int(_m.ceil(e.Length / step)))
        for i in range(n + 1):
            if k > 0 and i == 0: continue
            pa = a0 + (a1 - a0) * i / n
            if k + 1 < len(chain) and i == n: pa = a0 + (a1 - a0) * (i - 0.02) / n      # just before the joint (tangent of this edge)
            P = e.valueAt(pa); t = e.tangentAt(pa)
            if a1 < a0: t = t * -1
            t.normalize(); st.append((P, t, fs))
    return st
def round_sections(stations, R, h=0.25, dl=0.01, dirs=None):
    """round of radius R: arc centre moved dl toward the corner so the arc crosses the faces at a few degrees instead of touching them
    (tangent contact is not solvable for the Boolean); returns (placement, sketch geometry) per station"""
    secs = []; amin = 180.0
    for k_, (P, t, fs) in enumerate(stations):
        ds = dirs[k_] if dirs is not None else _dirs_at(fs, P, t)
        if ds is None: continue
        dA, dB = ds; al = _m.acos(max(-1, min(1, dA.dot(dB)))); amin = min(amin, _m.degrees(al))
        bis = dA + dB; bis.normalize()
        C = P + bis * (R / _m.sin(al / 2) - dl)
        def cross(d):
            w = P - C; b = 2 * d.dot(w); c = w.dot(w) - R * R; disc = b * b - 4 * c
            x = (-b - _m.sqrt(max(disc, 0))) / 2 if False else None
            r1 = (-b + _m.sqrt(max(disc, 0))) / 2; r2 = (-b - _m.sqrt(max(disc, 0))) / 2
            return P + d * min([r for r in (r1, r2) if r > 0] or [R / _m.tan(al / 2)])
        XA, XB = cross(dA), cross(dB); M = C - bis * R
        nA = bis - dA * bis.dot(dA); nA.normalize(); nB = bis - dB * bis.dot(dB); nB.normalize()     # into the material, normal to each face
        e1 = V(dA); e2 = t.cross(e1); e2.normalize(); e1 = e2.cross(t); e1.normalize()
        pl = App.Placement(App.Matrix(e1.x, e2.x, t.x, P.x, e1.y, e2.y, t.y, P.y, e1.z, e2.z, t.z, P.z, 0, 0, 0, 1))
        X = lambda Q: V((Q - P).dot(e1), (Q - P).dot(e2), 0)
        pts = [XA, XA - nA * h, P - bis * h, XB - nB * h, XB]
        geo = [Part.LineSegment(X(pts[i]), X(pts[i + 1])) for i in range(4)]
        geo.append(edge_geo(Part.Edge(Part.Arc(X(XB), X(M), X(XA))), App.Matrix()))
        secs.append((pl, geo))
    return secs, amin

def chain_from_order(ch):
    """order (edge, faces) items by connectivity (no extension)"""
    items = list(ch); ordered = [items.pop(0)]
    while items:
        added = False
        for it in list(items):
            e = it[0]
            if any(v.isSame(w) for v in e.Vertexes for w in ordered[-1][0].Vertexes): ordered.append(it); items.remove(it); added = True; break
            if any(v.isSame(w) for v in e.Vertexes for w in ordered[0][0].Vertexes): ordered.insert(0, it); items.remove(it); added = True; break
        if not added: ordered += items; break
    return ordered

# =====================================================================================================================
# geometry shared by the three bodies
# =====================================================================================================================
G = "/run/media/tanner/Tritium/01-code-home/bike_project/git_repo/MKxx-Gravel-Bikes/"
OUT = G + "Mk00.1L/head_lug/sketch_rebuild/"
APPR = G + "Mk00.1L/head_lug/brep_plates_v8b/"
VER = "hand_v4"
NOSE_FILLET_R = float(os.environ.get("HL_FR", "8.0"))
FCSTD = OUT + "Mk00.1L_HeadLug_%s.FCStd" % VER
STAGE = os.environ.get("HL_STAGE", "1")
SPLIT = "DT_Spigot"                         # run 1 builds the tree and recomputes the plates and the core up to this feature
SPLIT2 = "Window_Right"                    # run 2 recomputes the core from SPLIT to here; run 3 the rest, exports, saves
if STAGE in ("2", "3"):
    App.ParamGet("User parameter:BaseApp/Preferences/Document").SetInt("CompressionLevel", 1)
    doc = App.openDocument(FCSTD); log("opened")
    grp = doc.getObject("HL_Core").Group; names = [o.Name for o in grp]
    k0 = names.index(SPLIT if STAGE == "2" else SPLIT2); k1 = names.index(SPLIT2) if STAGE == "2" else len(grp) - 1
    for o in grp[k0 + 1:]: o.touch()                  # the previous run stopped at k0: everything after it is still to compute
    if STAGE == "2":
        for o in grp[k0 + 1:k1 + 1]:
            if o.TypeId.startswith("PartDesign::"): doc.recompute([o])
        log("run 2 recomputed the core up to", SPLIT2); doc.save(); log("RUN 2 SAVED"); sys.exit(0)
    doc.getObject("HL_Core").touch(); doc.recompute()
    err = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State or "Touched" in o.State]
    log("RECOMPUTE done, errors / still touched:", err)
    lbf = lambda v: v * 2.81e-3 / 453.592
    for nm in ("HL_Plate_Left", "HL_Plate_Right", "HL_Core"):
        bo = doc.getObject(nm); s = bo.Shape
        feats = [o for o in bo.Group if o.TypeId.startswith("PartDesign::")]; sks = [o for o in bo.Group if o.TypeId == "Sketcher::SketchObject"]
        log("%s: valid %s solids %d vol %.1f %.4f lb, %d features %d sketches" % (nm, s.isValid(), len(s.Solids), s.Volume, lbf(s.Volume), len(feats), len(sks)))
        s.exportBrep(OUT + "%s_%s.brep" % (nm, VER))
    doc.save(); log("RUN 3 SAVED"); sys.exit(0)

g = build(); S = g["S"]; B0 = b0_part(g)
HT, aHT, nf, PL_HT, Yv = g["HT"], g["aHT"], g["nf"], g["PL_HT"], V(0, 1, 0)
outl = Part.read(APPR + "plate_outlines.brep").Faces                     # approved plate outline (plates_v5 = v8b)
TRIM = {nm: trim_poly(g, nm) for nm in ("TT", "DT")}
NS = {nm: neck_sections(g, nm, B0) for nm in ("TT", "DT")}
log("geometry ready")
def neck_half(secs, quad, sg):
    """neck sections cut at y = 0: the two edges crossing y = 0 (top, bottom) are split at their parameter midpoint (the sections
    are symmetric, so that is y = 0 on every section and the rulings / loft columns stay the original ones); sg = +1 keeps +y"""
    n = len(quad)
    cross = [i for i in range(n) if quad[i][0] * quad[(i + 1) % n][0] < 0]
    side = [i for i in range(n) if sg * (quad[i][0] + quad[(i + 1) % n][0]) > 0 and i not in cross]
    out = []
    for nm, pl, ge in secs:
        es = [ge[i] for i in side]
        for i in cross:
            c = ge[i]; a0, a1 = c.FirstParameter, c.LastParameter; m_ = 0.5 * (a0 + a1)
            h1, h2 = c.copy(), c.copy()
            if isinstance(c, Part.LineSegment):
                pm = c.value(m_); h1 = Part.LineSegment(c.StartPoint, pm); h2 = Part.LineSegment(pm, c.EndPoint)
            elif isinstance(c, Part.ArcOfCircle):
                h1 = Part.ArcOfCircle(c.Circle, a0, m_); h2 = Part.ArcOfCircle(c.Circle, m_, a1)
            else:
                h1.segment(a0, m_); h2.segment(m_, a1)
            es += [h for h in (h1, h2) if sg * (h.value(0.5 * (h.FirstParameter + h.LastParameter)).x) > 0]
        w = Part.Wire(Part.__sortEdges__([e.toShape() for e in es]))
        v0, v1 = w.OrderedVertexes[0].Point, w.OrderedVertexes[-1].Point
        out.append((nm, pl, es + [Part.LineSegment(v1, v0)]))
    return out
def tframe(f, v, t):
    zz = Yv.cross(v); O = f(t)
    return App.Placement(App.Matrix(Yv.x, v.x, zz.x, O.x, Yv.y, v.y, zz.y, O.y, Yv.z, v.z, zz.z, O.z, 0, 0, 0, 1))
dDT, vDT, DT = g["dDT"], g["vDT"], g["DT"]
def port_geos():                                     # 12 x 7 obround cable port at DT s 48, w +7 (sketch in the XZ plane)
    c2 = DT(48.0, 7.0); p1 = c2 - dDT * 2.5; p2 = c2 + dDT * 2.5; n2 = vDT * 3.5; q = [p1 + n2, p2 + n2, p2 - n2, p1 - n2]
    X2 = lambda p: V(p.x, p.z, 0)
    pg = [Part.LineSegment(X2(q[0]), X2(q[1])), Part.LineSegment(X2(q[2]), X2(q[3]))]
    for pa, pm, pb in ((q[1], p2 + dDT * 3.5, q[2]), (q[3], p1 - dDT * 3.5, q[0])): pg.append(edge_geo(Part.Edge(Part.Arc(X2(pa), X2(pm), X2(pb))), App.Matrix()))
    return pg
def port_sketch(b, name, y):
    s = b.sk(name, PL_Y(y), port_geos())
    for gi in (2, 3):
        k = s.addConstraint(Sketcher.Constraint("Radius", gi, 3.5)); s.setExpression("Constraints[%d]" % k, "Variables.Port_W / 2")
    s.setExpression(".Placement.Base.y", "%sVariables.Port_Y0" % ("" if y > 0 else "-"))
    return s

# =====================================================================================================================
doc = App.newDocument("Mk00_1L_HeadLug_" + VER)
# ---- Variables ------------------------------------------------------------------------------------------------------
vol_core, vol_pl = Part.read(APPR + "HL_Core.brep").Volume, Part.read(APPR + "HL_Plate_P.brep").Volume
LB = lambda v: v * 2.81e-3 / 453.592
sh = doc.addObject("Spreadsheet::Sheet", "Variables")
INFO = [("Part", "Mk00.1L head lug (core + 2 bonded plates)"), ("Approved version", "plates_v8b, LOCKED 2026-11-29"),
        ("Source scripts", "Mk00.1/head_lug_v2/hl_core_v12z.py (outer); Mk00.1L/head_lug/hl1l_1pc_v1.py (relief); hl1l_plates_v3.py (windows, plates)"),
        ("Rebuild script", "Mk00.1L/head_lug/sketch_rebuild/hl_hand_v3.py"), ("Material", "7075-T6, 2.81 g/cc")]
VARS = [  # alias, value, unit / meaning
    ("Mass_Core_lb", round(LB(vol_core), 4), "lb, approved core"), ("Mass_Plate_Left_lb", round(LB(vol_pl), 4), "lb, approved plate (+y)"),
    ("Mass_Plate_Right_lb", round(LB(vol_pl), 4), "lb, approved plate (-y)"), ("Mass_Total_lb", round(LB(vol_core + 2 * vol_pl), 4), "lb"),
    ("TT_Seam", 54.0, "mm along TT from TT_Front, bond seam"), ("DT_Seam", 74.0, "mm along DT from DT_Front, bond seam"),
    ("TT_OD", 36.0, "Deda Aegis TT OD"), ("TT_Wall", 1.3, "TT butt wall"), ("DT_OD", 48.0, "Deda Aegis DT OD"), ("DT_Wall", 1.5, "DT butt wall"),
    ("Bond_Gap", 0.30, "per side, spigot under tube ID (v6: DP460 spec, OD = ID - 0.60)"), ("TT_Spigot_Len", 40.0, "v7: TT bonded length past the shoulder"), ("DT_Spigot_Len", 70.0, "DT bonded length past the shoulder"), ("Spigot_Wall", 1.25, ""), ("Spigot_Root_Wall", 1.75, ""),
    ("Spigot_Root_Len", 12.0, ""), ("Spigot_Chamfer", 1.0, ""),
    ("Steerer_D", 38.0, "HT bore, top"), ("Steerer_Low_D", 44.0, "HT bore below the taper"), ("Steerer_Taper_S0", 55.0, "s from HT_Top"), ("Steerer_Taper_S1", 70.0, ""),
    ("Top_Cup_D", 42.0, "IS42"), ("Top_Cup_Depth", 8.0, "from the level face"), ("Top_Face_S", round(g["S_CUP"], 4), "level bearing face, s"),
    ("Bot_Cup_D", 52.1, "IS52"), ("Bot_Cup_Depth", 6.5, ""), ("Bot_Seat_Depth", 10.55, "45 deg seat to 44"), ("Bot_Face_S", round(g["S_CUPB"], 4), "bottom face, s"),
    ("Pinch", 7.0, "crotch pinch per side"), ("Crotch_R", 3.0, "small crotch round (large = 2.6x)"), ("Neck_Len", 22.0, "square-to-round length"),
    ("Relief_S0", 17.5, "steerer relief start s"), ("Relief_S1", 116.0, "steerer relief end s"), ("Relief_Wall", 1.6, "relief wall to the outside"), ("Relief_Inner_R", 10.0, ""),
    ("TT_Bore_S0", 30.0, "v19: TT bore bottom, mm along TT from TT_Front (IS42 cup ring limit)"), ("DT_Bore_D", 38.0, "v21: DT bore diameter (v18 value)"), ("DT_Bore_S0", 50.0, "v19: DT bore bottom, mm along DT from DT_Front (770M 362 mm Z clearance limit)"),
    ("Collar", 4.0, "solid seam collar"), ("TB_Back", 6.0, "transition bore run-back"), ("Bore_Stop", 0.65, "bore stops short of the seam (v3: 0.5 -> 0.65, seam wall >= 0.65 for machining)"),
    ("Plate_T", 1.6, "plate / ledge thickness"), ("Plate_Rim", 3.0, "plate outline inset"), ("Land", 2.5, "bond land"), ("Tool_R", 4.0, "window corner radius"),
    ("Window_Web", 4.0, "centre wall"), ("Window_Depth", 60.0, "pocket length from the wall"),
    ("Ring_Top_R", 27.0, "IS42 cup + 6 keep"), ("Ring_Top_S", 20.0, ""), ("Ring_Bot_R", 32.05, "IS52 cup + 6 keep"), ("Ring_Bot_S", 110.0, ""),
    ("Post_X", 370.0, "FEA build-back post"), ("Post_Z", 476.0, ""), ("Post_D", 10.0, ""),
    ("Port_S", 48.0, "cable port along DT"), ("Port_W", 7.0, "obround width"), ("Port_L", 12.0, "obround length"), ("Port_Off", 7.0, "offset from DT axis"),
    ("Port_Y0", 8.0, "port starts at |y|"), ("Band_Step_Span", 20.0, "v3 band-edge cut: sector width, deg"), ("Band_Step_Over", 0.03, "v3 band-edge cut: reach past the relief wall"),
    ("Spigot_Root_R", 1.0, "v5: round where the spigot meets the seam shoulder"), ("Flap_N0", -3.0, "v3 ledge-flap cut: plate step plane (n)"), ("Flap_N1", -5.5, "v3 ledge-flap cut: window front (n)"), ("Flap_N2", -11.0, "v3 ledge-flap cut: depth where no window"), ("Flap_Y0", 17.0, "v3 ledge-flap cut starts at |y|"), ("Port_Depth", 60.0, ""), ("Nose_Cut_Len", 170.0, ""), ("Block_Len", 80.0, "nose stock width (y)")]
sh.set("A1", "Name"); sh.set("B1", "Value"); sh.set("C1", "Note")
r = 2
for k, v in INFO: sh.set("A%d" % r, k); sh.set("B%d" % r, "'" + v); r += 1
r += 1
for a_, v_, c_ in VARS:
    sh.set("A%d" % r, a_); sh.set("B%d" % r, str(v_)); sh.setAlias("B%d" % r, a_); sh.set("C%d" % r, "'" + c_ if c_ else ""); r += 1
# ---- Skeleton -------------------------------------------------------------------------------------------------------
skd = App.openDocument(G + "Mk00.1/Mk001_Skeleton.FCStd")
skel = doc.addObject("App::DocumentObjectGroup", "Skeleton")
for gname, glabel in (("Skel_Main", "Main triangle"), ("Skel_Rear", "Rear triangle"), ("Skel_Axles", "Axles")):
    src = skd.getObject(gname); grp = doc.addObject("App::DocumentObjectGroup", gname); grp.Label = glabel; skel.addObject(grp)
    for o in src.Group:
        ln = doc.addObject("Part::Line", o.Name); ln.Label = o.Label
        for p_ in ("X1", "Y1", "Z1", "X2", "Y2", "Z2"): setattr(ln, p_, getattr(o, p_))
        grp.addObject(ln)
    if gname == "Skel_Main":
        for pn in ("HT_Top", "HT_Bottom", "TT_Front", "DT_Front"):
            pv = doc.addObject("Part::Vertex", pn); pt = g["P"][pn]; pv.X, pv.Y, pv.Z = pt.x, pt.y, pt.z; grp.addObject(pv)
App.closeDocument(skd.Name); App.setActiveDocument(doc.Name)
# ---- References -----------------------------------------------------------------------------------------------------
refs = doc.addObject("App::DocumentObjectGroup", "References")
for nm, pth in (("Tube_TT", G + "Mk00.1L/frame_v12/Tube_TT_v2.brep"), ("Tube_DT", G + "Mk00.1/mockup/brep_v6j/Tube_DT.brep")):
    o = doc.addObject("Part::Feature", nm); o.Shape = Part.read(pth); refs.addObject(o)

# =====================================================================================================================
# HL_Plate_Left / HL_Plate_Right: outer skin layer under the plate outline
#   plate = (side taper  common  plate-outline prism, one side) - (side taper moved in by Plate_T)
#         + (square-to-round necks - necks moved in by Plate_T), cable port cut through
# =====================================================================================================================
def build_plate(sg, side):
    body = doc.addObject("PartDesign::Body", "HL_Plate_" + side); b = Builder(doc, body, side + "_")
    a = b.sk("Side_Taper_A", *S["Taper_A"]); bb = b.sk("Side_Taper_B", *S["Taper_B"])
    b.feat("AdditiveLoft", "Side_Taper", a, Sections=[bb], Ruled=True)
    def clip(name):
        s = b.sk(name, PL_XZ, rect(200, 300, 600, 700) + face_geos(outl, PL_XZ))
        b.feat("Pocket", name, s, Type="ThroughAll", SideType="Symmetric")
        h = b.sk(name + "_Half", PL_XZ, rect(200, 300, 600, 700))
        b.feat("Pocket", name + "_Half", h, Type="ThroughAll", Reversed=(sg > 0))
    clip("Outline_Clip")
    for nm in ("TT", "DT"):
        s = b.sk(nm + "_Trim", PL_XZ, poly(TRIM[nm])); b.feat("Pocket", nm + "_Trim", s, Type="ThroughAll", SideType="Symmetric")
    a2 = b.sk("Inner_Taper_A", shifted(S["Taper_A"][0], -sg * 1.6), S["Taper_A"][1]); b2 = b.sk("Inner_Taper_B", shifted(S["Taper_B"][0], -sg * 1.6), S["Taper_B"][1])
    for s_ in (a2, b2): s_.setExpression(".Placement.Base.y", "%.6f %s Variables.Plate_T" % (s_.Placement.Base.y + sg * 1.6, "-" if sg > 0 else "+"))
    b.feat("SubtractiveLoft", "Inner_Taper", a2, Sections=[b2], Ruled=True)
    for nm in ("TT", "DT"):
        secs, ruled, quad = NS[nm]
        ss = [b.sk(n.replace("_Sk", "_S"), pl, ge) for n, pl, ge in secs]
        b.feat("AdditiveLoft", nm + "_Neck", ss[0], Sections=ss[1:], Ruled=ruled)
    clip("Neck_Clip")
    for nm in ("TT", "DT"):
        secs, ruled, quad = NS[nm]
        ss = [b.sk(n.replace("_Sk", "_Inner_S"), shifted(pl, -sg * 1.6), ge) for n, pl, ge in secs]
        for s_, (n_, pl, ge) in zip(ss, secs): s_.setExpression(".Placement.Base.y", "%.6f %s Variables.Plate_T" % (pl.Base.y, "-" if sg > 0 else "+"))
        b.feat("SubtractiveLoft", nm + "_Neck_Inner", ss[0], Sections=ss[1:], Ruled=ruled)
    s = port_sketch(b, "Cable_Port", sg * 8.0)
    f = b.feat("Pocket", "Cable_Port", s, Type="Length", Length=60, Reversed=(sg < 0)); f.setExpression("Length", "Variables.Port_Depth")
    return body, b

# =====================================================================================================================
# HL_Core
# =====================================================================================================================
def taper_in():
    Akn, LA = g["Akn"], g["LA"]; a_edge = g["a_edge"]; T_ = 1.6; HWP = g["HWP"]
    A = [a_edge(Akn[i], Akn[i + 1], 1, -T_) for i in range(5)] + [Lseg((LA, HWP[-1][3] - T_), (LA, -HWP[-1][3] + T_))]
    A += [a_edge(Akn[i], Akn[i + 1], -1, T_) for i in range(4, -1, -1)] + [Lseg((0, -HWP[0][2] + T_), (0, HWP[0][2] - T_))]
    return A, poly([(u, y - T_ if y > 0 else y + T_) for u, y in g["Bpts"]])
SIDES = ((1, "Left"), (-1, "Right"))
def build_core():
    body = doc.addObject("PartDesign::Body", "HL_Core"); b = Builder(doc, body)
    # 1. side taper (ruled loft, sketch A at the HT axis -> sketch B behind) + nose (same width line revolved 180 deg)
    a = b.sk("Side_Taper_A", *S["Taper_A"]); bb = b.sk("Side_Taper_B", *S["Taper_B"])
    b.feat("AdditiveLoft", "Side_Taper", a, Sections=[bb], Ruled=True)
    ns = b.sk("Nose", *S["Nose"])
    b.feat("Revolution", "Nose", ns, ReferenceAxis=(ns, ["H_Axis"]), Angle=180)
    # 2. bond ledge under the plates: clear the plate footprint, refill to the side taper moved in by Plate_T
    s = b.sk("Ledge_Clear", PL_XZ, face_geos(outl, PL_XZ)); b.feat("Pocket", "Ledge_Clear", s, Type="ThroughAll", SideType="Symmetric")
    A, Bq = taper_in(); a2 = b.sk("Ledge_Taper_A", S["Taper_A"][0], A); b2 = b.sk("Ledge_Taper_B", S["Taper_B"][0], Bq)
    b.feat("AdditiveLoft", "Ledge_Taper", a2, Sections=[b2], Ruled=True)
    # 3. side outline, neck trims
    o = b.sk("Outline_Trim", *S["Outline"])
    for p_ in rect(150, 300, 550, 650): o.addGeometry(p_)
    b.feat("Pocket", "Outline_Trim", o, Type="ThroughAll", SideType="Symmetric")
    for nm in ("TT", "DT"):
        s = b.sk(nm + "_Trim", PL_XZ, poly(TRIM[nm])); b.feat("Pocket", nm + "_Trim", s, Type="ThroughAll", SideType="Symmetric")
    # 3b. Fillet tool on the nose / side edge (both sides, top face to bottom face): edges in the HT-axis plane n = 0 on the outside
    for o_ in body.Group:
        if o_.TypeId.startswith("PartDesign::"):
            sk_ = [x for x in o_.InList + o_.OutList if x.TypeId == "Sketcher::SketchObject"]
            doc.recompute(sk_ + [o_])
    tip = body.Group[-1]; sh_ = tip.Shape; seam = []
    for i_, e_ in enumerate(sh_.Edges):
        ps = [e_.valueAt(e_.FirstParameter + (e_.LastParameter - e_.FirstParameter) * k / 6.0) for k in range(7)]
        if all(abs((p_ - g["P"]["HT_Top"]).dot(nf)) < 1e-3 and abs(p_.y) > 15.0 for p_ in ps): seam.append("Edge%d" % (i_ + 1))
    log("nose / side seam edges:", seam)
    log("volumes:", [(o_.Name, round(o_.Shape.Volume)) for o_ in body.Group if o_.TypeId.startswith("PartDesign::")])
    fl = body.newObject("PartDesign::Fillet", "Nose_Side_Fillet"); fl.Base = (tip, seam); fl.Refine = False
    for R_ in (NOSE_FILLET_R, 4.0, 3.0, 6.0, 2.0):           # the largest radius OCC solves on this edge chain
        fl.Radius = R_; doc.recompute([fl])
        ok_ = (not fl.Shape.isNull()) and fl.Shape.isValid() and abs(fl.Shape.Volume - tip.Shape.Volume) < 2000
        log("fillet R", R_, "ok", ok_)
        if ok_: break
    # 4. square-to-round necks, ledge level over the neck part of the plates, spigots
    for nm in ("TT", "DT"):
        secs, ruled, quad = NS[nm]
        ss = [b.sk(n.replace("_Sk", "_S"), pl, ge) for n, pl, ge in secs]
        b.feat("AdditiveLoft", nm + "_Neck", ss[0], Sections=ss[1:], Ruled=ruled)
    fs = []
    for nm in ("TT", "DT"): fs += outl[0].common(xz_face(TRIM[nm])).Faces
    s = b.sk("Neck_Ledge_Clear", PL_XZ, face_geos(fs, PL_XZ)); b.feat("Pocket", "Neck_Ledge_Clear", s, Type="ThroughAll", SideType="Symmetric")
    for sg, side in SIDES:
        for nm in ("TT", "DT"):
            secs, ruled, quad = NS[nm]
            hs = neck_half(secs, quad, sg)
            ss = [b.sk(n.replace("_Sk", "_Ledge_%s_S" % side), shifted(pl, -sg * 1.6), ge) for n, pl, ge in hs]
            for s_, (n_, pl, ge) in zip(ss, hs): s_.setExpression(".Placement.Base.y", "%.6f %s Variables.Plate_T" % (pl.Base.y, "-" if sg > 0 else "+"))
            b.feat("AdditiveLoft", "%s_Neck_Ledge_%s" % (nm, side), ss[0], Sections=ss[1:], Ruled=ruled)
    # (hand_v3: the neck top / bottom trim lofts removed ~0 mm3 -> dropped)
    for nm, Sv, OD, Wl in (("TT", "TT_Seam", "TT_OD", "TT_Wall"), ("DT", "DT_Seam", "DT_OD", "DT_Wall")):
        s_ = b.sk(nm + "_Spigot", *S["Spigot_" + nm])
        ro = "(Variables.%s / 2 - Variables.%s - Variables.Bond_Gap)" % (OD, Wl)
        fix_poly(s_, 7, {(0, "x"): ro + " - Variables.Spigot_Root_Wall", (1, "x"): ro, (2, "x"): ro, (2, "y"): "Variables.%s_Spigot_Len - Variables.Spigot_Chamfer" % nm,
                         (3, "x"): ro + " - Variables.Spigot_Chamfer", (3, "y"): "Variables.%s_Spigot_Len" % nm, (4, "x"): ro + " - Variables.Spigot_Wall", (4, "y"): "Variables.%s_Spigot_Len" % nm,
                         (5, "x"): ro + " - Variables.Spigot_Wall", (6, "x"): ro + " - Variables.Spigot_Root_Wall", (6, "y"): "Variables.Spigot_Root_Len"})
        b.rev("Revolution", nm + "_Spigot", s_)
    # (v18: no steerer relief, no neck refill, no band / flap / rib features: the inside is straight cuts only)
    NECK = {"TT": (g["TT"], g["dTT"], g["vTT"], 15.3, 54.0, "TT"), "DT": (g["DT"], g["dDT"], g["vDT"], 19.0, 74.0, "DT")}
    # 8. windows: straight walls from each side down to the Window_Web centre wall, cup rings and the post kept
    wins = []
    for f0 in Part.read(APPR + "window_outlines.brep").Faces:
        fi = f0.makeOffset2D(-(2.5 + 4.0), join=2); fi = max(fi.Faces, key=lambda q: q.Area).makeOffset2D(4.0, join=0); wins.append(fi.Faces[0])
    RINGS = [("Top", 27.0, -100.0, 20.0, -16.0), ("Bot", 32.05, 110.0, 300.0, -17.0)]
    zones = []
    for nm, R, s0, s1, nend in RINGS:
        nr = -math.sqrt(R * R - 4.0)
        zones.append(xz_face([XZ(HT(s0, nr)), XZ(HT(s1, nr)), XZ(HT(s1, 60)), XZ(HT(s0, 60))]))
    post = Part.Face(Part.Wire(Part.makeCircle(5.0, V(370, 0, 476), V(0, 1, 0))))
    wm = []
    for w in wins:
        r_ = w
        for z in zones + [post]: r_ = r_.cut(z)
        wm += r_.Faces
    for sg, side in SIDES:
        s_ = b.sk("Window_" + side, PL_Y(sg * 2.0), face_geos(wm, PL_Y(sg * 2.0)))
        s_.setExpression(".Placement.Base.y", "%sVariables.Window_Web / 2" % ("" if sg > 0 else "-"))
        f = b.feat("Pocket", "Window_" + side, s_, Type="Length", Length=60, Reversed=(sg < 0)); f.setExpression("Length", "Variables.Window_Depth")
    # hand_v4: the square cup-ring blocks the windows leave are cut round (radius Ring_Top_R / Ring_Bot_R about the HT axis).
    # One sketch per ring on a plane through the HT axis, tilted to the middle of the +Y window sector; Groove Midplane over the sector
    # (from the 4 mm centre wall, asin(2/R), to where the window ends at n = -16 / -17, acos(n/R)); same for -Y. Machining: lug on
    # its side, HT axis along the table Y, ball end mill steps the arc in X / Z.
    for nm_, R_, ne_, rp, rv in (("Top", 27.0, 16.0, [(-27.0, 11.0), (-34.5, 11.0), (-42.5, 12.5), (-44.5, 14.5), (-44.5, 21.0), (-27.0, 21.0)], "Variables.Ring_Top_R"),
                                 ("Bot", 32.05, 17.0, [(-32.05, 109.0), (-51.0, 109.0), (-51.0, 113.0), (-47.0, 120.0), (-45.0, 121.5), (-38.5, 122.5), (-32.05, 123.0)], "Variables.Ring_Bot_R")):
        p0, p1 = math.degrees(math.asin(2.0 / R_)), math.degrees(math.acos(ne_ / R_))
        for sd_, side_ in ((1, "Left"), (-1, "Right")):                          # one sketch + Groove per side (PartDesign Mirrored of a Groove cut nothing)
            rot = [App.Rotation(aHT, k_ * (p0 + p1) / 2) for k_ in (1, -1)]
            rot = [r__ for r__ in rot if sd_ * r__.multVec(-nf).y > 0][0]      # tilt the rear (-nf) direction toward this side
            pl_ = App.Placement(V(0, 0, 0), rot, g["P"]["HT_Top"]).multiply(g["PL_HT"])     # PL_HT turned about the HT axis
            s_ = b.sk(nm_ + "_Ring_Round_" + side_, pl_, poly(rp)); fix_poly(s_, len(rp), {(0, "x"): "-" + rv, (len(rp) - 1, "x"): "-" + rv})
            f = b.rev("Groove", nm_ + "_Ring_Round_" + side_, s_); f.Angle = p1 - p0; f.Midplane = True
    # cup-ring zones: ruled lofts through sections in planes n = const (s range of the window x y above the ring cylinder)
    def zone_sections(zi, nm, R, s0, s1, nend, sg):
        nr = -math.sqrt(R * R - 4.0)
        W = [w for w in wins if w.common(zones[zi]).Area > 1][0]
        ns = set(); th0, th1 = math.asin(2.0 / R), math.asin(math.sqrt(R * R - nend * nend) / R)
        k = max(2, int(math.ceil(math.degrees(th1 - th0) / 6.0)))   # hand_v1: 6 deg steps (chord error 0.04 mm on R 27)
        for i in range(k + 1): ns.add(round(-R * math.cos(th0 + (th1 - th0) * i / k), 6))
        for v_ in W.Vertexes:
            n_ = (v_.Point - g["P"]["HT_Top"]).dot(nf); s__ = (v_.Point - g["P"]["HT_Top"]).dot(aHT)
            if nr < n_ < nend and min(s0, s1) - 5 < s__ < max(s0, s1) + 5: ns.add(round(n_, 6))
        out = []
        for n_ in sorted(ns):
            c = Part.LineSegment(HT(-60, n_), HT(200, n_)).toShape().common(W)
            iv = sorted([sorted([(v__.Point - g["P"]["HT_Top"]).dot(aHT) for v__ in e.Vertexes]) for e in c.Edges])
            if nm == "Top": sa, sb = [q for q in iv if q[0] <= s1 + 1e-6 <= q[1] + 1e-6][0][0], s1
            else: sa, sb = s0, [q for q in iv if q[0] - 1e-6 <= s0 <= q[1]][0][1]
            yc = math.sqrt(max(R * R - n_ * n_, 0.0)); y0, y1 = (yc, 40.0) if sg > 0 else (-40.0, -yc)
            O = HT(0, n_)
            pl = App.Placement(App.Matrix(aHT.x, 0, nf.x, O.x, aHT.y, 1, nf.y, O.y, aHT.z, 0, nf.z, O.z, 0, 0, 0, 1))
            out.append((pl, poly([(sa, y0), (sb, y0), (sb, y1), (sa, y1)])))
        return out
    # (hand_v3: the cup-ring zone cuts are dropped: 100 sketches for 0.018 lb; the rings stay solid)
    # 9. head-tube bore with both cups: one revolve profile (Ø38 / taper / Ø44 steerer, IS42 top cup, IS52 bottom cup)
    SC, SB = g["S_CUP"], g["S_CUPB"]
    bp = [(0, -1), (21.0, -1), (21.0, SC + 8.0), (19.0, SC + 10.0), (19.0, 55.0), (22.0, 70.0), (22.0, SB - 10.55), (26.05, SB - 6.5), (26.05, 131.0), (0, 131.0)]
    s_ = b.sk("HT_Bore", PL_HT, poly(bp))
    fix_poly(s_, len(bp), {(1, "x"): "Variables.Top_Cup_D / 2", (2, "x"): "Variables.Top_Cup_D / 2", (2, "y"): "Variables.Top_Face_S + Variables.Top_Cup_Depth",
                           (3, "x"): "Variables.Steerer_D / 2", (3, "y"): "Variables.Top_Face_S + Variables.Top_Cup_Depth + 2", (4, "x"): "Variables.Steerer_D / 2",
                           (4, "y"): "Variables.Steerer_Taper_S0", (5, "x"): "Variables.Steerer_Low_D / 2", (5, "y"): "Variables.Steerer_Taper_S1",
                           (6, "x"): "Variables.Steerer_Low_D / 2", (6, "y"): "Variables.Bot_Face_S - Variables.Bot_Seat_Depth",
                           (7, "x"): "Variables.Bot_Cup_D / 2", (7, "y"): "Variables.Bot_Face_S - Variables.Bot_Cup_Depth", (8, "x"): "Variables.Bot_Cup_D / 2"})
    b.rev("Groove", "HT_Bore", s_)
    # v19 (user: "Make the bores from the spigots go further in unless its a tormach 770m tool length constraint"): one straight
    # bore per tube from the spigot tip, at the spigot root bore diameter (no wider pocket behind it), as deep as allowed:
    # TT to 30 mm from the HT axis (deeper would cut the IS42 cup ring keep zone), DT to 50 mm (770M: 362 mm spindle nose to table;
    # part stood on the DT axis is 198 mm tall, so the cutter can stick out at most ~95 mm past the holder)
    for nm, (f_, d, v, r_, Ss, k) in NECK.items():
        OD_, WT_ = (g["TT_OD"], g["TT_WT"]) if nm == "TT" else (g["DT_OD"], g["DT_WT"])
        # v21: DT bore at the v18 Ø38 (v19/v20 at the Ø40.9 root bore thinned the web junction at DT s 64: impact 302 / 374 MPa);
        # Ø38 < Ø40.9 root, so it is still one straight plunge from the tip. TT stays at its root bore Ø29.3 (v18 Ø30.6 was an undercut).
        s1 = {"TT": 30.0, "DT": 50.0}[nm]; rb = (OD_ - 2 * WT_) / 2 - 0.30 - 1.75 if nm == "TT" else 19.0
        s_ = b.sk(nm + "_Trans_Bore", tframe(f_, v, s1), [Part.Circle(V(0, 0, 0), V(0, 0, 1), rb)])
        fix_circle(s_, 0, "2 * (Variables.%s_OD / 2 - Variables.%s_Wall - Variables.Bond_Gap - Variables.Spigot_Root_Wall)" % (k, k) if nm == "TT" else "Variables.DT_Bore_D")
        f = b.feat("Pocket", nm + "_Trans_Bore", s_, Type="Length", Length=Ss + 0.5 - s1)
        f.setExpression("Length", "Variables.%s_Seam + 0.5 - Variables.%s_Bore_S0" % (k, k))
    # v5 (user: "Make it a radius so it goes away"): constant-radius R 1.0 round in the concave corner where each spigot's outer wall
    # meets the seam shoulder, all the way round: revolution about the tube axis. The arc centre sits 0.007 mm toward the corner so the
    # round meets both faces at a few degrees (exact tangency is not solvable for the Boolean); the profile reaches 0.2 into the metal.
    for nm, Sv, OD, Wl in (("TT", "TT_Seam", "TT_OD", "TT_Wall"), ("DT", "DT_Seam", "DT_OD", "DT_Wall")):
        ro = g["spg_" + nm][0]; Rr, dd = 1.0, 0.007
        cr, cs = ro + Rr - dd, Rr - dd; w_ = math.sqrt(Rr * Rr - (Rr - dd) ** 2)
        pA = (cr - w_, 0.0); pB = (ro, cs - w_); Mq = (cr - Rr / math.sqrt(2), cs - Rr / math.sqrt(2))
        ge = [Lseg((ro - 0.2, -0.2), (cr - w_, -0.2)), Lseg((cr - w_, -0.2), pA),
              edge_geo(Part.Edge(Part.Arc(V(pA[0], pA[1], 0), V(Mq[0], Mq[1], 0), V(pB[0], pB[1], 0))), App.Matrix()),
              Lseg(pB, (ro - 0.2, pB[1])), Lseg((ro - 0.2, pB[1]), (ro - 0.2, -0.2))]
        s_ = b.sk(nm + "_Spigot_Root_Round", S["Spigot_" + nm][0], ge)
        b.feat("Revolution", nm + "_Spigot_Root_Round", s_, ReferenceAxis=(s_, ["V_Axis"]), Angle=360, FuzzyTolerance=0.0)
    # (cable ports of plates_v3 'plates' stage: the windows already open the core there; the cut removes nothing -> no feature)
    return body, b

bodies = []
for sg, side in SIDES: bodies.append(build_plate(sg, side)); log("plate", side, "features", bodies[-1][1].n)
bodies.append(build_core()); log("core features", bodies[-1][1].n)
for bn in ("HL_Plate_Left", "HL_Plate_Right", "HL_Core"):
    for o_ in doc.getObject(bn).Group:
        if not o_.TypeId.startswith("PartDesign::"): continue
        doc.recompute([o_])
        if o_.Name == SPLIT: break
    log("recomputed", bn, "(core up to %s)" % SPLIT if bn == "HL_Core" else "")
rest = [o for o in doc.getObject("HL_Core").Group if o.TypeId == "Sketcher::SketchObject" and "Touched" in o.State]
doc.recompute(rest); log("solved the remaining %d core sketches" % len(rest))
App.ParamGet("User parameter:BaseApp/Preferences/Document").SetInt("CompressionLevel", 1)
doc.saveAs(FCSTD); log("RUN 1 SAVED; next: HL_STAGE=2, then HL_STAGE=3")
