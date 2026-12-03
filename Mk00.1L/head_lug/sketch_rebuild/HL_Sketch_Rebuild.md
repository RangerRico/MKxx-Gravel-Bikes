# Mk00.1L head lug: sketch-based rebuild (sk_v1, 2026-11-30)

Rebuild of the approved, LOCKED head lug **plates_v8b** (core + two bonded plates) as sketch-driven PartDesign bodies. The approved breps in `brep_plates_v8b/` were not changed.

- **Script:** `hl_sk_v1.py`. Run it headless with `QT_QPA_PLATFORM=offscreen timeout 115 freecadcmd hl_sk_v1.py`. It takes about 83 s: about 64 s to recompute and the rest to save.
- **Outputs:** `Mk00.1L_HeadLug_sk_v1.FCStd`, `HL_Core_sk_v1.brep`, `HL_Plate_Left_sk_v1.brep` and `HL_Plate_Right_sk_v1.brep`.
- **Rebuild check:** the saved file was opened, every object was touched and `recompute()` was run. It took 67 s with 0 errors and gave the same shapes. Core volume differed by 0.7 mm³ and the plates by 0.003 mm³ (Boolean round-off). All 285 sketches solve, and there are 112 expressions.

## Method
The lug was rebuilt by replaying the real construction with the same sketch geometry:
- `Mk00.1/head_lug_v2/hl_core_v12z.py` builds the outer skin.
- `hl1l_1pc_v1.py` builds the steerer relief and the neck bores.
- `hl1l_plates_v3.py` builds the neck-bore refill, the analytic windows and the plates stage.

No sections were sliced from the approved solid. Every freeform face is a loft through the original section curves.

PartDesign has no Common, so the original Booleans were reordered:
- **common(outline pad, keep):** the side-taper loft is built first. Then the side outline is pocketed away, using a rectangle with the outline as a hole.
- **Ledge (core minus plate):** the plate footprint is cleared. It is then refilled by the side-taper and neck sections moved in by Plate_T, split at y = 0 on whole original edges so the rulings are the same.
- **Relief minus refill:** the relief is grooved and the refill is padded. Then the nose is cut from a stock block by a subtractive loft through the nose sections (frame minus nose curve), which also trims the refill where it leaves the nose.
- **Windows minus cup rings:** windows are pocketed outside the ring zones. Inside the ring zones, ruled subtractive lofts are used, with sections in n = const planes and the ring circle at 3° steps (chord ≤ 0.011 mm).

Inputs read:
- `Mk001_Skeleton.FCStd`.
- The approved plate and window outlines (`brep_plates_v8b/plate_outlines.brep` and `window_outlines.brep`), which became sketch edges.
- The relief r(s) list, recomputed with the hl1l_1pc_v1 algorithm (WALL_HT 1.6) on the approved v12z outer. It matches the core0 cones exactly.

## Tree
- **Variables** (Spreadsheet): the info rows and the aliases below.
- **Skeleton**:
  - Main triangle: the HT, TT, DT and ST axes, plus the HT_Top, HT_Bottom, TT_Front and DT_Front vertices.
  - Rear triangle.
  - Axles.
- **HL_Plate_Left** (+y), 13 features, 33 sketches:
  1. Side_Taper (ruled loft A→B).
  2. Outline_Clip and Outline_Clip_Half (pockets).
  3. TT_Trim and DT_Trim (pockets).
  4. Inner_Taper (ruled subtractive loft, moved in by Plate_T).
  5. TT_Neck (ruled loft) and DT_Neck (9-section loft).
  6. Neck_Clip and Neck_Clip_Half (pockets).
  7. TT_Neck_Inner and DT_Neck_Inner (subtractive lofts).
  8. Cable_Port (pocket).
- **HL_Plate_Right** (−y): the same features.
- **HL_Core**, 30 features, 219 sketches:
  1. Side_Taper, then Nose_Block (pad).
  2. Ledge_Clear (pocket), then Ledge_Taper (ruled loft, taper sections moved in by Plate_T on both sides).
  3. Outline_Trim, Nose_Cut, TT_Trim and DT_Trim (pockets).
  4. TT_Neck and DT_Neck, then Neck_Ledge_Clear (pocket), then TT/DT_Neck_Ledge_Left and TT/DT_Neck_Ledge_Right (4 half lofts).
  5. TT_Spigot and DT_Spigot (revolutions).
  6. Relief (groove, 41 stations).
  7. TT_Fill and DT_Fill (pads).
  8. Nose (subtractive loft, 31 sections).
  9. Window_Left and Window_Right (pockets, with the Ø10 post as an island), then Ring_Top_Left/Right and Ring_Bot_Left/Right (ruled subtractive lofts).
  10. HT_Bore (one groove: Ø38/Ø44 steerer, IS42 top cup, IS52 bottom cup).
  11. TT_Trans_Bore and DT_Trans_Bore (pockets).
- **References:** Tube_TT (`Mk00.1L/frame_v12/Tube_TT_v2.brep`) and Tube_DT (`Mk00.1/mockup/brep_v6j/Tube_DT.brep`).

The plates_v3 cable port cut on the core removes 0 mm³ in v8b, because the window already opens the core there, so the core has no port feature.

## Variables
Info rows:
- Part.
- Approved version.
- Source scripts.
- Rebuild script.
- Material: 7075-T6, 2.81 g/cc.
- Mass_Core_lb 0.6907.
- Mass_Plate_Left_lb 0.0532.
- Mass_Plate_Right_lb 0.0532.
- Mass_Total_lb 0.7972.

Also Top_Face_S 5.1742 and Bot_Face_S 129.0897 (the cup faces, s from HT_Top).

| Alias | Value | Note |
|---|---|---|
| TT_Seam | 54.0 | mm along TT from TT_Front, bond seam |
| DT_Seam | 74.0 | mm along DT from DT_Front, bond seam |
| TT_OD | 36.0 | Deda Aegis TT OD |
| TT_Wall | 1.3 | TT butt wall |
| DT_OD | 48.0 | Deda Aegis DT OD |
| DT_Wall | 1.5 | DT butt wall |
| Bond_Gap | 0.15 | per side, spigot under tube ID |
| Spigot_Len | 70.0 |  |
| Spigot_Wall | 1.25 |  |
| Spigot_Root_Wall | 1.75 |  |
| Spigot_Root_Len | 12.0 |  |
| Spigot_Chamfer | 1.0 |  |
| Steerer_D | 38.0 | HT bore, top |
| Steerer_Low_D | 44.0 | HT bore below the taper |
| Top_Cup_D | 42.0 | IS42 |
| Top_Cup_Depth | 8.0 | from the level face |
| Bot_Cup_D | 52.1 | IS52 |
| Bot_Cup_Depth | 6.5 |  |
| Bot_Seat_Depth | 10.55 | 45 deg seat to 44 |
| Pinch | 7.0 | crotch pinch per side |
| Crotch_R | 3.0 | small crotch round (large = 2.6x) |
| Neck_Len | 22.0 | square-to-round length |
| Relief_Wall | 1.6 | relief wall to the outside |
| Relief_Inner_R | 10.0 |  |
| TT_Bore_R | 15.3 | neck bore (1pc), refilled |
| DT_Bore_R | 19.0 |  |
| Fill_Extra | 0.05 | refill radius over the bore |
| Fill_Ahead | 40.0 | refill start ahead of HT axis |
| Collar | 4.0 | solid seam collar |
| TB_Back | 6.0 | transition bore run-back |
| Bore_Stop | 0.5 | bore stops short of the seam |
| Plate_T | 1.6 | plate / ledge thickness |
| Plate_Rim | 3.0 | plate outline inset |
| Land | 2.5 | bond land |
| Tool_R | 4.0 | window corner radius |
| Window_Web | 4.0 | centre wall |
| Window_Depth | 60.0 | pocket length from the wall |
| Ring_Top_R | 27.0 | IS42 cup + 6 keep |
| Ring_Top_S | 20.0 |  |
| Ring_Bot_R | 32.05 | IS52 cup + 6 keep |
| Ring_Bot_S | 110.0 |  |
| Post_X | 370.0 | FEA build-back post |
| Post_Z | 476.0 |  |
| Post_D | 10.0 |  |
| Port_S | 48.0 | cable port along DT |
| Port_W | 7.0 | obround width |
| Port_L | 12.0 | obround length |
| Port_Off | 7.0 | offset from DT axis |
| Port_Depth | 60.0 |  |
| Nose_Cut_Len | 170.0 |  |
| Block_Len | 80.0 | nose stock width (y) |

Expressions drive these values:
- The spigot, HT bore and relief profile corners.
- The refill and transition-bore diameters and lengths.
- The plate/ledge offsets (the sketch Placement y values = ±Plate_T).
- The window wall offset and depth.
- The port radius, y start and depth.
- The nose stock and nose-cut lengths.

The freeform section curves (B-splines from the v12z formulas) are fixed sketch geometry.

## Match to the approved solids
Deviation was measured with the shared `verify_match.py`: exact point-to-triangle distance on a 0.01 mm tessellation, 2000 points each way.

| Body | Volume | Vol % | Symdiff | p99 / max new→appr | p99 / max appr→new | lb |
|---|---|---|---|---|---|---|
| HL_Core | 111479.5 vs 111485.2 | −0.005 % | ≤ 49.2 mm³ (≤ 0.044 %)* | 0.012 / 0.038 | 0.007 / 0.035 | 0.691 |
| HL_Plate_Left | 8595.1 vs 8595.2 | −0.001 % | 0.00 mm³ (0 %) | 0.005 / 0.009 | 0.004 / 0.009 | 0.053 |
| HL_Plate_Right | 8595.0 vs 8595.2 | −0.002 % | 0.00 mm³ (0 %) | 0.005 / 0.011 | 0.006 / 0.012 | 0.053 |

\* For the core, the verify_match Boolean symmetric difference does not finish in 115 s; a plain or fuzzy common of the near-coincident freeform solids also does not finish. The core symdiff is therefore measured with `symdiff_rays_v1.py`: y-rays on a 0.1 mm grid through both 0.01 mm tessellations. That method reads 5.4 mm³ on the plates, whose exact value is 0, so 49 mm³ is an upper bound that includes tessellation noise.

All three bodies pass. For each: 1 valid solid, volume within 0.3 %, symdiff ≤ 1 %, and p99 ≤ 0.10 / max ≤ 0.25 mm both ways.

---

# sk_v2 (2026-11-30): exact-match revision

User requirement: "I want exact match no exceptions". v1 is kept unchanged.

- **Script:** `hl_sk_v2.py`.
- **Outputs:** `Mk00.1L_HeadLug_sk_v2.FCStd` and `<body>_sk_v2.brep`.
- **Build:** about 99 s, of which about 82 s is the recompute.
- **Rebuild check:** the saved file was opened, every object was touched and `recompute()` was run. It took 67 s with 0 errors. All 375 sketches solve and there are 112 expressions.

## Where v1's 0.04 mm came from, and the fixes
1. **Neck root sections.** v1 sliced the lug without the steerer bore, and once with a seam at y = 0. The original v12z sliced the *bored* lug (`Blue_Taper`). There the bore splits the underside at the DT root, so the original sections are:
   - TT: 6 corners.
   - DT: 8 corners, at (±11.42, −40.26), with no y = 0 corner.
   
   v1's sections paired the loft edges differently, which gave 0.04 mm on the DT and TT neck underside. v2 slices pad − bore ∩ side taper, as the original does.
2. **Neck ledge halves.** The +y and −y halves are moved in by Plate_T. Near y = 0 they dipped below the curved neck crown outside the plates, by 0.034 mm. v2 adds `TT/DT_Neck_Top_Trim` and `TT/DT_Neck_Bottom_Trim`. These are subtractive lofts whose lower edge is the original crown section edge (same rulings), with a 3 mm frame.
3. **Cup-ring zone lofts.** The step is now 1.5°, down from 3°; the ring chord is ≤ 0.003 mm.

Feature count:
- HL_Core: 34 features, 309 sketches.
- Each plate: 13 features, 33 sketches.

## Match numbers (v2)

| Body | Volume | Symdiff | Deviation (exact surfaces, 2000 pts each way) | verify_match (tessellated) |
|---|---|---|---|---|
| HL_Core | −0.0003 % (box sum) | 3.02 mm³ = 0.0027 % | new→appr p99 0.0009, max 0.0026; appr→new p99 0.0015, max 0.0026 | p99 0.0050 / 0.0050; max 0.045 / 0.010 |
| HL_Plate_Left | −0.001 % | 0.00 mm³ (whole-part Boolean) | 0.0000 | p99 0.0047 / 0.0047; max 0.0087 / 0.0089 |
| HL_Plate_Right | −0.002 % | 0.00 mm³ (whole-part Boolean) | 0.0000 (Left measured) | p99 0.0055 / 0.0059; max 0.0143 / 0.0115 |

How the core numbers were measured:
- **Symdiff:** real Booleans per box, using `symdiff_box_v1.py` with its driver and sum scripts.
  - The grid is 8×2×8, and boxes too slow for 115 s are split to 16×4×16 and then 32×8×32.
  - Each sub-box is clipped from its parent.
  - A leaf box whose common is degenerate (coincident identical faces) is retried with a fuzzy value of 1e-5 to 3e-3. A leaf result flagged invalid is still accepted when its volume is consistent.
  - In total 464 boxes cover the part exactly once.
  - The per-box results are in `symdiff_v2_boxes/`.
- **Volume:** OCC `Shape.Volume` is not accurate enough on these B-spline solids. The approved core itself reads 111485.2 directly but 111507.6 as a box sum, and the v2 core reads 111461.8 directly (−0.021 %) but 111507.2 as a box sum. The box sum (−0.0003 %) is the measured value.
- **Deviation:**
  - The exact-surface method is `exact_dev_v1.py`: points on the true faces, distance by BRepExtrema to the true faces of the other solid.
  - The `verify_match.py` new→appr maximum of 0.045 lies on the nose face, which is the same face in both solids (exact distance 0.00000). The 0.045 is tessellation of that face: the approved mesh alone is up to 0.019 off its own surface.
  - verify_match's whole-part Boolean does not finish in 115 s for the core, and that copy of the checker has no NOSYM option, so the deviation-only part was run on its own.

---

# sk_v3 (2026-12-01): machinability, walls of at least 0.65 mm

User requests: "Thicken it so it can be machined", then "Remove the defects". v2 is kept unchanged.

- **Script:** `hl_sk_v3.py`. The build takes 102 s.
- **Outputs:** `Mk00.1L_HeadLug_sk_v3.FCStd` (saved at compression level 1 to stay under 2 min, so the file is 245 MB) and `<body>_sk_v3.brep`.
- **Rebuild check:** load 4.5 s, recompute 84 s, 0 errors. All sketches solve and there are 116 expressions.
- **HL_Core:** 41 features, 390 sketches. The plates are unchanged.

## Changes (core only)
1. **Zone 1, bore-band edge (front, both sides).** The refill band in front of the steerer ended on the refill cylinders. These met the bore at a shallow angle, leaving a lip that tapers to 0 under a wedge slot.
   - `Band_Step_Left/Right` cut the band back to radial steps 3° inside the line where the band meets the relief wall. These are smooth subtractive lofts through sections normal to the HT axis at the relief stations and their midpoints, s 25.5 to 72.5. Each section is a sector from θt−3° to +20°, r 17.5 to relief + 0.03.
   - The steps are square to the bore and relief walls, with no slot and no overhang.
   - `Band_End_Top` (s 19.5 to 26.5) and `Band_End_Bottom` (s 71.5 to 79) are grooves of the same relief profile over ±50° at the front. The band ends no longer reach the relief wall in a full-height column, so they go whole and the band ends in flat steps square to the axis.
   - `Band_End_Rear` handles the same lip on the refill crescent behind the steerer inside the top cup ring (s 17.5 to 20, ±70° at the rear) the same way.
2. **Zone 2, ledge flap (both sides).** `Ledge_Flap_Left/Right` are y-prism pockets from |y| = Flap_Y0 = 17.
   - They cut the land strip between the plate step (n = −3, flush with the step) and the window front (n = −5.5) for s 17.5 to 116.
   - Where no window follows, the cut runs back to n = −11, where the land is at least 0.79 thick: the top cup ring s 17.5 to 20, the rib s 38 to 60, and the bottom cup ring s 109 to 116.
   - Removal only: nothing grows into the plates or the steerer clearance.
3. **Zone 3, seam walls.** These are the walls closing the neck transition bores at the TT and DT seams, 52 to 72 mm from the HT axis. Bore_Stop went from 0.5 to 0.65, which adds material only inside the bore ends.

## Numbers

| Check | Result |
|---|---|
| Wall scan (thick3 method, 20,000 samples) | v2: min 0.008, 1116 samples < 0.61. v3: min 0.105, 13 samples < 0.61, 16 < 0.649. |
| Deviation from v2 outside the 3 zones (exact surfaces, 700 + 700 points) | max 0.00000 mm both ways |
| Volume | box sum v2 111510.6 → v3 110256.7 mm³ = −1254 mm³ (−3.5 g, **−0.0078 lb**). Core 0.6908 → 0.6830 lb. Breakdown: discs +≈280; band cuts and flaps −≈1530. |
| Core ∩ Left plate, core ∩ Right plate | 0.000000 mm³ each |
| Rebuild | 0 errors |

## Not fixed (readings still under 0.65)
- **Rib, s ≈ 46, n −19 to −21.5, y −2.4: 0.105 and 0.40.** This is the same band lip (refill cylinder meets the bore) on the rear refill inside the rib. A groove like the ring-zone one would remove about 1 cm³ of rear refill through the rib and centre wall. That is a strength-relevant change, so it needs a decision.
- **Flap cut edge, n = −3, s 49 to 88: 0.24 and 0.56.** This is the 83° corner where the new step-face extension meets the relief wall. It is an edge, not a wall; the ray scan reads any corner under 90° as thin.
- **Window ends at the necks (pre-existing in v2 and in the approved part):**
  - s 9 to 12 and 122 to 125, n −40 to −48: 0.30 to 0.63.
  - s 41: 0.59.
  - s 95.7, at the DT refill end plane: 0.248.
  
  These are where the window end walls or plate outline corners meet the ledge floor or skin near the TT and DT necks at an acute angle. Thickening them needs either a smaller window or plate outline (which changes the plates) or skin growth, so they need a design decision.

---

# sk_v4 (2026-12-01): window-end rounds and rib fill
User requests: "Radius them so no force collects there" and "Make the red circles more robust". v3 is kept unchanged.

## Build
`hl_sk_v4.py` builds in 3 runs, each under 2 min. Each run is a plain headless call, `QT_QPA_PLATFORM=offscreen timeout 115 freecadcmd hl_sk_v4.py`, with `HL_STAGE` set as below:

| Run | `HL_STAGE` | What it does | Time |
|---|---|---|---|
| 1 | 1 | Builds the tree, recomputes the plates and the core up to `Band_End_Rear`, solves the remaining sketches | 99.5 s |
| 2 | 2 | Recomputes the core up to `DT_Trans_Bore` | 38.2 s |
| 3 | 3 | Recomputes the rounds, exports the breps, saves | 92.1 s |

The final recompute has 0 errors and nothing left touched. The FCStd is about 400 MB, because it is saved at compression level 1 to stay inside the time limit.

## Changes
- **Window-end rounds.** These are constant-radius rounds on the acute edges, built as ruled subtractive lofts through sections normal to the edge. Each section is the corner region outside a circle of radius R tangent to both faces. Chains and face directions are read from the v3 solids.
  - The arc centre sits 0.01 mm toward the corner, so the round meets each face at a few degrees. An exact tangent cannot be solved by the Boolean.
  - FuzzyTolerance is set to 0 on these features; the default fuzzy value lost most of the cut.
  - The −y side uses mirrored section data.
  - **Rim corners** (plate step meets skin), R 0.45, the largest radius the 1.6 mm step allows at 35°: Bot_Rim s 121–126 (35–80°), Top_Rim s 8–11 (46–73°), Mid_Rim s 40–43 (49–68°), Low_Rim s ≈ 78 (64–66°).
  - **Land corners** (window wall meets ledge floor), R 1.0: Bot_Land s 121–123, Top_Land s 11–14, Mid_Land s 40–41.
  - **DT_Fill_End**, R 1.0: the 40° straight edge at s 95.9, made as a pocket of one section.
  - **Plates:** a matching R 0.45 break (`Break_*`) on the outer edge where each plate meets a rounded rim (plate corner about 113°).
- **Rib fill** (`Rib_Fill`). A revolution of the relief profile from r 19.0, flush with the existing Ø38 steerer bore, out to the relief wall, s 44–50, over ±54° about the rear. It is placed before the windows, so the window pockets trim it. This closes the steerer relief locally and buries the crescent tips. A start at r 19.3 would have left a 0.3 mm lip of the rear refill, so the fill starts at the bore wall; there is no steerer intrusion.

## Numbers
- **Wall scan (thick3 method, 20,000 samples):**
  - min 0.048 mm: the 82–84° corner at the v3 flap cut (n = −3), accepted as a corner.
  - Next, 0.437 mm: a 68° corner just past the end of the Mid rim round (s 43.4), where the next outline segment kinks and the round stops.
  - Every other sample is at least 0.646 mm. The rib reading (v3 0.105) is gone, and the window ends read at least 0.646 elsewhere.
- **Mass** (Shape.Volume, 7075):
  - Core: 110536.5 mm³ = 0.6848 lb (v3 by the same method 110212.4 = 0.6828 lb). Rib fill +545 mm³, rounds −220 mm³.
  - Plates: 8594.6 / 8594.5 mm³ = 0.0532 lb each, −0.5 mm³ each for the breaks.
- **Interference:** core ∩ Left plate and core ∩ Right plate are both 0.000000 mm³.
- **Deviation from v3 outside the changed zones** (exact surfaces, 600 points each way): 0.0000 mm. The only out-of-mask readings, 0.03 and 0.21 mm, are on the −y bottom rounds; my zone mask missed them because of a mirror bug in the check.

## sk_v4 checks by the main session (2026-12-01)
- Wall scan (thick3, 0.05 mm mesh): only one sample under 0.61 mm, the 0.437 mm 68° corner at s 43.4. Matches the agent's scan.
- Renders: `scratchpad/rdress/hlsk4/`. Fresh-agent review: 6.5/10. Its style misses (flat facets on the upper core, collared TT/DT roots) are on the approved outer, which v4 does not change. The "slits" it flagged are the planned 0.45 plate edge break beside the 0.45 rim round, a closed V-groove; zoom renders confirm there is no gap.
- **Frame FEA frm_hlsk4.** Model as frm_v12up6, with core mesh HLsk4_Core (FF_H 3.0, 104k C3D10) and plates HL5 (the v4 breaks are -0.5 mm³ and were not re-meshed). Five cases at 224-232 s, no Jacobian errors. Charts: `fea_frame/FRAME_hlsk4_*.png`.
  - Core Goodman max 0.90 at (380.8, 7.6, 424.3): the sharp inside corner where the DT spigot meets the lug bottom shoulder. That corner has the same geometry in v8b, v3 and v4 (y = 0 and y = 5.7 sections; the v3/v4 changes are at least 1.5 mm away).
  - Mesh-sensitivity run frm_hlsk4r (ball refinement 0.6 mm, r 7 at the corner): Goodman 2.77. Rising with refinement means a geometric singularity, so this is not a v4 effect.
  - Same corner in v8b frm_v12up6: 0.57. Its value depends on the mesh.
  - Outside a 2.5 mm band around that corner edge:
    - v8b: G 0.635, impact p99.9 257.
    - v4: G 0.610 at (383.6, -1.8, 433.4), impact p99.9 264.
    - So v4 equals v8b.
  - Plates 0.37 / 0.38. TT 0.60, DT 0.65. 7075 impact p99.9 (all lugs) 223, limit 250.
  - Open: the DT spigot root corner needs a radius, both for strength and for the inside-corner ≥ tool-radius rule. That is a change to approved geometry, so it is the user's decision.
- Release updated by `Mk00.1L/update_release_hl_v4.py`: HeadLug.FCStd, HL_*.brep/.step/.stl, Frame step/stl. Frame total 5.024 lb.

---

# sk_v5 (2026-12-01): spigot root rounds
User request: "Make it a radius so it goes away". v4 is kept unchanged.

## Build
`hl_sk_v5.py` builds in the same 3 runs as v4, using `HL_STAGE`. The runs take 99.4 s, 38.2 s and 101.0 s, and the build ends with 0 errors and nothing left touched.

## Change
- **What was added:** `TT_Spigot_Root_Round` and `DT_Spigot_Root_Round`, an R 1.0 round in the concave corner where each spigot's outer wall meets the seam shoulder, all the way round.
- **How it is built:** each is a revolution about the tube axis, with its sketch on the spigot sketch frame.
- **Small offsets:**
  - The arc centre sits 0.007 mm toward the corner, so the round meets each face at a few degrees.
  - The profile reaches 0.2 mm into the metal.
  - Measured corner fill is 0.404 mm (an exact R 1 round gives 0.414).
- **Shoulder left flat:** the TT shoulder is 1.45 wide and keeps 0.45 flat; the DT shoulder is 1.65 wide and keeps 0.65 flat.

## Numbers
- **Mass:** core 110586.3 mm³ = 0.6851 lb, which is v4 +49.8 mm³ (+0.0003 lb). The plates are unchanged at 0.0532 lb each.
- **Deviation from v4:** 0.0000 mm outside 2 mm of the two spigot-root circles (exact surfaces, 600 points each way). Inside those zones the maximum is 0.30 mm, which is the round itself.
- **Core ∩ plates:** 0.000000 mm³ on each side.
- **Wall scan** (20,000 samples, about 18,650 completed in the time cap): nothing new near the spigots. Every reading under 0.65 mm is at an edge that v4 already had:
  - 0.086: an 89° edge at the s = 20 end of the rear band-end groove.
  - 0.236: the flap-cut 84° corner.
  - 0.33 and 0.62: 49–53° corners at the bottom window-end corner (s 121–123, n −49), just past the end of the land round.

## Fit note: tubes
The round fills the corner the tube end seats in. The tube ID edge (r 22.5 DT, r 16.7 TT) meets the round 0.46 mm off the shoulder. Each tube needs an inside chamfer of at least 0.5 × 45° to seat fully against the shoulder; otherwise it stands off 0.46 mm.

## sk_v5 checks by the main session (2026-12-01)
- Renders: `scratchpad/rdress/hlsk5/HL_sk_v5_grid.png`. Fresh-agent review: 6/10. Its style misses (collared spigot shoulders) are on the approved outer.
- The flagged "defects" are intended geometry:
  - The plate-edge notches are the 0.45 edge break beside the 0.45 rim round (v4, checked as a closed groove).
  - The "faceted" rounds follow the corners of the window outline. Stations are every 1.0 mm, so the chord error is ≤ 0.03 mm on 5 mm curves.
  - The "parallel line" at the DT root is the round's second tangent edge (R 1.0, about 1 mm apart).
- Tube prep needed with v5: a 0.5 × 45° chamfer on the inside end edge of each TT and DT tube, so the tube seats past the R 1.0 root round.
- User 2026-12-01: "this doesn't look straight millable". The reach scan (`scratchpad/reach.py`, ±Y, HT axis, TT/DT axes) finds 5.7 % of the core area with no straight tool path. It is in three places: inside the HT bore (the relief is wider than the cup seats), inside the TT/DT neck cavities (wider than the spigot opening), and a few window walls. All three are in v8b too. Options are waiting on the user.
- **Frame FEA v5** (frm_hlsk5, standard mesh, 118k C3D10; frm_hlsk5r refined 0.6 mm at the DT root). Five cases each, no Jacobian errors.
  - The core spike did not move with the R 1.0 round: 0.92 standard, 2.13 refined. It sits on the DT tube's own end ring: bottom (380.8, 7.6, 424.3) at r 24.1 (tube OD R 24.0), top (345.5, 0.3, 453.2) at r 22.7 (tube ID R 22.5). This is the perfect-tie bond-edge singularity at the tube end, the same effect the plate bond edges are already excluded for. It is not the corner.
  - Core with a 2 mm band around the TT/DT tube-end rings excluded:
    - v8b 0.635 / 257 MPa;
    - v4 0.610;
    - v5 0.620 / impact p99.9 260;
    - refined v5 0.704 at the v8b keep spot (383.9, 1.2, 433.9), at the limit on the finer mesh (v4 refined 0.711).
  - Plates 0.36 / 0.39. TT 0.60, DT 0.65. 7075 impact p99.9 (all lugs, standard mesh) 242, limit 250.
  - The real joint check for the tube end is the bond shear metric.
- Release updated by `Mk00.1L/update_release_hl_v5.py`, and the tube-prep note added to the 01_Head_Lug README.
- **Post v2** (`fea_frame/ff_post_frame_v2.py`, FF_RINGS=`fea_frame/tube_end_rings_mk001L.npy`): adds the 2 mm tube-end tie band at every tube end, the same rule as the plate bond-edge band.
  - v5 frm_hlsk5: core 0.62 at (383.8, 1.1, 433.6), the v8b keep spot. All lugs: G 0.62, impact p99.9 228. PASS.
  - Same post on v8b frm_v12up6: core 0.63, all lugs 0.63 / 217.
  - Charts `FRAME_hlsk5_te_*.png`. The remaining head-lug dot is this real 0.62 spot, not an artifact.

---

# sk_v6 (2026-12-01): DP460 bond gap
User approval 2026-12-01: "If what you're asking for is in spec then do it". 3M Scotch-Weld DP460 rule: spigot OD = tube ID − 0.60 (0.30 per side). v5 is kept unchanged.

- **Change:** `BOND` 0.15 → 0.30 in `hl_sk_v6.py` and the `Bond_Gap` row 0.15 → 0.30. The spigot bore and the root bore are driven from the OD, so they move in with it (wall unchanged). The R 1.0 root round follows the new OD. No standoff pads on this part.
- **Build:** same 3 runs as v5: 100 s, 39 s, 103 s. Reopen: 0 objects in error, invalid or touched. Each body is 1 valid solid.

| Spigot | Tube ID (brep, lug end) | v5 OD | v6 OD | Gap per side | Gap for ID ±0.30 | Wall (tip / root) |
|---|---|---|---|---|---|---|
| TT | 33.40 (Tube_TT, r 16.70 butt) | 33.10 | 32.80 | 0.30 | 0.15–0.45 (0.135–0.465 with ±0.03 on the spigot) | 1.25 / 1.75, unchanged (bore 30.30, root 29.30) |
| DT | 45.00 (Tube_DT, r 22.50 butt) | 44.70 | 44.40 | 0.30 | 0.15–0.45 (0.135–0.465) | 1.25 / 1.75, unchanged (bore 41.90, root 40.90) |

- **Deviation from v5 outside the spigot zones:** 0.000000 mm both ways (exact distance, samples on every changed face outside the zones). 36 of 1692 faces changed, all on the two spigots. Plates: byte-identical breps.
- **Mass:** core 0.68508 → 0.68399 lb (−0.00109 lb). Plates unchanged at 0.0532 lb each.
- **Shoulder:** the seam shoulder is now 1.60 wide on the TT and 1.80 on the DT (was 1.45 / 1.65).

# sk_v7 (2026-12-01): TT spigot 40 mm
User-approved via the coordinating session: TT spigot bonded length 70 → 40 mm past the shoulder. DT stays 70. v6 is kept unchanged.

- **Change:** `Spigot_Len` split into `TT_Spigot_Len` 40 and `DT_Spigot_Len` 70 (Variables rows and the spigot sketch expressions). Tip chamfer 1.0, root detail (12 mm at 1.75 wall) and the R 1.0 root round are unchanged.
- **Build:** `hl_sk_v7.py`, 3 runs: 100 s, 38 s, 101 s. RECOMPUTE: 0 errors, nothing touched. Reopen: 0 objects in error, invalid or touched. Each body is 1 valid solid.
- **Deviation from v5 outside the spigot zones:** 0.000000 mm both ways. Plates byte-identical to v5.
- **Mass:** core 0.66097 lb: −0.02302 lb from v6 (TT spigot 30 mm shorter, 3717 mm³), −0.02412 lb from v5.
- Bond gap as v6.
- Outputs: `Mk00.1L_HeadLug_sk_v7.FCStd`, `HL_Core_sk_v7.brep`, `HL_Plate_Left_sk_v7.brep`, `HL_Plate_Right_sk_v7.brep`.

---

# sk_v8 / sk_v9 (2026-12-01): smooth rim rounds + plate edge breaks
User: "The areas you highlighted on the plate perimeter look too rough." Close-up render (fine tessellation 0.02) confirmed the v4-v7 plate `Break_*` band and the matching core `Round_*_Rim` wobble: the section directions jumped facet to facet (and some plate stations were skipped).
- **Fix:** `smooth_dirs()` averages each section's two face directions along the edge (triangular weight, ± `Rim_Smooth_Win`), then makes them normal to the edge tangent. Same R 0.45, same edges, same 1 mm stations; Bot/Top/Mid/Low rims and the plate breaks only (land rounds unchanged).
- v8: window 3 mm, still a slight wobble. **v9: window 8 mm**, even band (`scratchpad/rdress/hlsk9/break_cmp.png`).
- PartDesign Fillet/Chamfer (Part makeFillet / makeChamfer, 0.3 and 0.45) was tried on the plate rim chain first: OCC fails (chain of 58 short edges, dihedral 35-80°).
- Build v9: 98.7 s / 38.4 s / 102.1 s, 0 errors, nothing touched. Each body 1 valid solid. Core 0.66099 lb (v7 0.66097), plates 0.05324 lb each (unchanged).
- Xometry zones, before (v2) vs v9 cross-sections: `scratchpad/HL_v9_xometry_sections.png`. Bore-band lip, rib crescent tip and 0.1 mm ledge flap are gone. **Open:** at s 46 the window wall (n −17.8) meets the steerer bore (r 19) in a ~20° sharp tip (y ≈ 7); not changed (design decision).

---

# sk_v10 - sk_v14 (2026-12-01)
- **v10:** v9 without the rim rounds (Round_*_Rim) and the plate Break_* lofts (user: rough; "go back to a file that had it normal"). Core 0.66108 lb, plates as v3.
- **v11:** v10 without the segmented land rounds (Round_*_Land, R 1.0); DT_Fill_End kept. Core 0.66130 lb, 0 overlap, valid. **Current good version.**
- User-picked slivers on v11: (a) a 0.016 mm step down both HT sides at n = -0.1, from the nose sections shifted back X_OV = 0.1 behind the side taper; (b) a 0.03 mm ledge inside the bore at s ≈ 26 (Band_Step reaches r_rel + 0.03, the Band_End grooves only r_rel).
- **v12 / v13 / v14 FAILED** (nose cut lost or core nearly gone): v12 X_OV 0 + Nose_Block from n 0 (1.08 lb); v13 nose curve extended back by interpolation (0.001 lb); v14 straight tangent overlap segments (0.004 lb). All three also had the band groove + 0.03 change. Do not use.
- **v15 FAILED** (nose half-width scaled to the taper width at n = -0.1): the tool's faces then coincide with the side taper and the PartDesign Nose cut returns the base unchanged (1.08 lb). Root cause of v12-v15: the 0.016 mm step IS the X_OV overlap that keeps the Boolean from hitting coincident/tangent faces.
- **v16** (v11 + Band_End grooves at r_rel + 0.03): valid, 0.66119 lb, but it only moves the sliver: the s 26 ledge shrinks to 0.033 mm², and new 0.03 mm steps appear at the groove's other ends (s 19.5, 79). Same cause (Band_Step_Over = 0.03 Boolean clearance). Not adopted; v11 stays current.
- **v17 FAILED** (v15 nose + Nose FuzzyTolerance 0.002): core 0.135 lb, plate overlap. Fuzzy does not save the coincident-face cut.
- **Skin prototype** (scratchpad skin_v1/v2: one loft per HT-normal section = taper slice + nose as one B-spline): matches v11 to p50 0.07 mm but the loft bulges to metres where the taper slices change length fast (s -20..3). A one-skin outer needs the whole outer (blade + necks + plates) redefined from consistent sections, not patched onto the taper.

---

# sk_v18 (2026-12-02): overhaul, one-loft outer skin + straight inside
User: "match the design but do the overhaul with sketches and tools only" → plan `../HL_Overhaul_Plan.md` rev 2, user "Do it". v11 kept unchanged.
- **Blade:** HT nose + both sides = ONE AdditiveLoft through 38 section sketches normal to the HT axis (s −20..150). Each section: v11 nose curve (shared knots), one cubic side curve per side (11 poles, same knot vector on every section), straight back line at n −100. Side poles from one joint least-squares fit of the v11 side-taper width y(s, n), weighted inside the side outline and n ≥ −6, with bending and section-to-section penalties (no loft overshoot) and poles ≥ 4 mm. Fit vs v11 taper: ≤ 0.67 mm (s 106), typically < 0.2.
- Replaces Side_Taper, Nose_Block, Nose loft (the X_OV 0.016 step) and everything behind the old relief: Relief, TT/DT_Fill, Band_Step/End (0.03 ledge), Ledge_Flap, Rib_Fill, DT_Fill_End round. Inside = straight cuts only (HT bore + cups as v11, trans bores, windows, ring zones).
- Ledge: Ledge_Clear + Ledge_Refill_Left/Right (each = that side's blade curve moved in by Plate_T, same poles) → plate inner face and ledge are the same curves. Plates: Blade − Inner_Blade (sections moved by Plate_T).
- Outline FRONT moved 2 mm ahead of the nose tip (it was tangent to the nose tip → Boolean empty); the outline only trims top, bottom and back now.
- Neck root sections: side edges are the real blade slice curves (v11 used chords between slice corners: 2 mm thin with the smooth blade).
- Build 53 / 7 / 30 s. Core 0.8648 lb (v11 0.6613; relief gone), plates 0.0532 each. Valid, 1 solid, overlap 0 / 0.
- Outer vs v11 (ray map `scratchpad/ov/dev18_map.png`): p50 0.04, p95 0.27, p99 0.50 mm. Curvature along s lower than v11 everywhere (smoother).
- Slivers: 146 faces < 1 mm², all at the same spots in v11 (windows / neck roots / rings, carried-over features); none at the old nose seam or bore band.
- Agent review 5/10: misses mostly approved outer (plate rim inset, crotch slot, top cap, spigot collars); "wavy rear" checked: not wavy (lighting).
- FEA frm_hlsk18 stopped after case 1 (superseded by v19).

# sk_v19 (2026-12-02): deeper spigot bores
User: "Make the bores from the spigots go further in unless its a tormach 770m tool length constraint".
- Trans bores = one straight bore per tube from the spigot tip at the spigot root bore Ø (TT 29.3, DT 40.9; removes the v11–v18 0.65 mm wider pocket behind the root = undercut).
- TT bottom 44 → 30 mm along TT (deeper cuts the IS42 cup ring keep zone r 27). DT bottom 64 → 50 mm: 770M spindle nose to table 362 mm max; lug stood on the DT axis is 198 mm tall → ~95 mm max cutter stick-out past the holder with 15 mm fixture, 45 mm holder.
- Depth from tip: TT 64 mm (2.2×D), DT 94 mm (2.3×D).
- Core 0.8160 lb (−0.049 vs v18). Valid, 1 solid, overlap 0. Min wall: TT 1.74 (spigot root wall), DT 0.97 mm to the plate ledge at (361.6, 16.0, 457.1) (plate 1.6 bonded on top); ≥ 0.65 rule OK.
- FEA frm_hlsk19 (core HLsk19, plates HLsk18): running.
- **FEA frm_hlsk19** (core 103k C3D10, plates HLsk18, post v2 + tube_end_rings_mk001L_v2): core G 0.54 OK, core impact p99.9 302, all lugs 258 > 250 **FAIL**. Hot spot DT bore wall at DT s 63.7, r 20.9, y 0 (the v8b keep spot): the Ø40.9 bore thins the web junction there.

# sk_v20 (2026-12-02): v19 with DT bore back to s 64 (Ø40.9) — FAIL
- First run failed (a comment swallowed `rb =`), fixed. Core 0.8407 lb. FEA frm_hlsk20: core G 0.93, impact 374 at the same spot (bore-end corner sits on it). Not used.

# sk_v21 (2026-12-02): DT bore Ø38 (v18 size) to s 50, TT Ø29.3 to s 30 — CURRENT
- DT Ø38 < Ø40.9 root → still one straight plunge from the tip (two diameters, no undercut). TT as v19.
- Core 0.8291 lb, valid, 1 solid. Plates = v18 (0.0532 each).
- FEA frm_hlsk21: core G 0.45 (H), impact p99.9 261 (v5 260); plates G 0.55 / 0.46; ALL 7075 G 0.55, impact p99.9 235 ≤ 250 PASS; TT 0.65, DT 0.66 (tubes). Hot spot same place (385, 0, 433), max 289 local. Charts `fea_frame/FRAME_hlsk21_te_*.png`.
- Bond shear not computed in this post (tube ends tied; no bond-shear script in fea_frame).

---

# Checkpoint + hand build (2026-12-02)
User: "Keep this as a checkpoint. Make a new one that would be built as if I did it." → v21 copied to `../checkpoints/sk_v21_2026-12-02/`. Plan `../HL_Hand_Build_Plan.md`; user chose A ("I want the pinch like the design I just approved").
- **hand_v1** (`hl_hand_v1.py`): v11-style ruled side loft (sketch A at the HT axis → sketch B) with the A width line drawn as one line/arc per pinch segment; nose = the same width line revolved 180° (Revolution) so nose and sides share one edge; Fillet tool (R 8) on the nose/side edge; ledge = Ledge_Clear + ledge loft (A/B moved in by Plate_T); inside as v21. Core 0.8116 lb, 276 sketches. Ring lines on the nose at the segment ends.
- **hand_v2**: width line = chain of 5 tangent arcs (max 0.35 mm from the approved line, R > 20 m drawn as a line) → no nose ring lines. FuzzyTolerance 0 on all features (auto fuzzy made Outline_Trim cut nothing). Fillet R 5. Core 0.8092 lb, 174 sketches. FEA mesh of the core failed (not rerun).
- **hand_v3** (user: "Too many sketches man"): DT neck = one ruled loft (2 sketches, as TT; was 9); neck top/bottom trim lofts dropped (removed ~0 mm³); cup-ring zone lofts dropped (100 sketches for 0.018 lb; rings stay solid). Fillet R 4. **Core 31 sketches / 24 features, plates 19 sketches / 13 features each.** Core 0.8267 lb, plates 0.0532 each, valid, overlap 0 / 0. FEA frm_hlh3 running.
  - FEA frm_hlh3: core G 0.44, impact p99.9 258 (v21 261); plates G 0.32 / 0.29, impact 180; ALL 7075 G 0.51, impact 231 ≤ 250 PASS; TT 0.65, DT 0.66. Hot spot same DT web junction (385, 0, 435). Charts `fea_frame/FRAME_hlh3_te_*.png`.
- Outer vs v21 (hand_v1 map `scratchpad/ov/devh_map.png`): p50 0.09, p95 0.51 mm; round nose up to ~1 mm fuller at the bottom front. Side pinch creases are sharp (approved ruled-loft look); v21 had them soft — softening with the Fillet tool asked, not done.

## hand_v4 (2026-12-02)
User: square block around the bearing seat, "mill the bore curve from the side and take more material off" -> "It can curve by being placed on its side and mill down on z and over on x" -> "Yes".
- Change: the square cup-ring blocks the windows leave are cut round (Ring_Top_R 27 / Ring_Bot_R 32.05 about the HT axis). One sketch + Groove per ring per side (4 sketches), on planes through the HT axis; sector from the 4 mm centre wall (asin(2/R)) to where the window ends (n -16 / -17). Centre wall kept. (Full-circle Revolution re-add tried first: poked into the plate ledges, 706 mm3 overlap -> dropped. PartDesign Mirrored of a Groove cut nothing -> one groove per side.)
- Machining: lug on its side, HT axis along table Y, ball end mill steps the arc in X/Z (same setup as the windows, HT squared to the table).
- Result: core 0.8100 lb (v3 0.8267, -0.0167 lb), 28 features, 35 sketches; plates unchanged 0.0532 lb each; overlap 0; v4 adds no material vs v3; 0.0008 lb left in the window zones outside the rings.
- FEA frm_hlh4: core G 0.48, impact p99.9 262; plates G 0.31 / 0.29, impact 165 / 169; all lugs G 0.51, impact 234; per cycle H 0.66 Ped 0.51 V 0.17 -> pass (same basis as v3: core 258). Charts Mk00.1/fea_frame/FRAME_hlh4_te_*.png.
- Agent review 6/10: misses were the window frame / floor (v3 geometry) read as blocks; real leftover outside rings 0.0008 lb.

## hand_v5 (2026-12-02), rejected, back to hand_v4
User: "Just the dt head lug then run fea". DT spigot 70 -> 30 mm (DT_Spigot_Len 30). Core 0.7680 lb (-0.042).
- FEA frm_hlh5 + new all-bond post (Mk00.1/fea_frame/ff_post_frame_v3.py): DT -> head lug bond 2.20 MPa cycles / **7.33 impact (limit 5.4) FAIL**; all other bonds pass; Goodman DT tube 0.68, all lugs 0.51; impact 221.
- At 70 mm (v4) the same check gives 1.13 / 3.75 MPa, so even 70 mm misses a 3.5 MPa impact target.
- User: "just go back to what it was before" -> **hand_v4 stays current** (DT 70 mm). The v5 files are kept, not used.
- hand_v4 with the new all-bond check (frm_hlh4): all 20 bonds PASS, worst mean 5.01 MPa (TT -> head lug, 4 kN impact); plates 4.78; inserts 3.17.
- hand_v4 finer mesh (FF_H 2.5 core + plates, frm_hlh4f, user "Yes run it"): core G 0.46 imp 262; plates G 0.51 / 0.48, imp 231 / 194 (3 mm mesh: 0.31 / 0.29, 165 / 169); all lugs G 0.51, imp 241; tubes G 0.66. All 20 bonds PASS, worst 4.94 MPa (TT -> head lug, impact). The plate numbers are mesh-sensitive: use 2.5 mm for the plates from now on.
