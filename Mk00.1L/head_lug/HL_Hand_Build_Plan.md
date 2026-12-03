# Head lug "hand build" plan (rev 1, 2026-12-02, waiting for go)
User: "Keep this as a checkpoint. Make a new one that would be built as if I did it."
Checkpoint: `checkpoints/sk_v21_2026-12-02/` (v21: passes FEA, 0.935 lb).

New script `sketch_rebuild/hl_hand_v1.py` → `Mk00.1L_HeadLug_hand_v1.FCStd`. One Body per part, about 20 features, every sketch fully constrained with dimensions and spreadsheet names (what you'd draw by hand). No computed curve sections.

1. **Block:** side-profile sketch (lines + arcs: HT front, top, crotch, neck ends) → Pad, symmetric, full width.
2. **Nose:** front-profile line sketch on the HT axis → Groove (revolve) → round nose. Matches v21 within about 1 mm (v21 nose is already near round).
3. **Sides:** flat faces cut by Pockets from sketches on datum planes, tilted to the v21 taper. Nose-to-side edge blended with the **Fillet** tool, so it's one smooth surface with no seam.
4. **Necks:** square-to-round Loft (rectangle sketch → circle sketch) for TT and DT. Spigots: Revolution, as v21.
5. **Plate ledge:** Pocket Plate_T deep on the side datum plane. Plates = Pad of the same outline sketch, same plane → exact fit.
6. **Inside (as v21):** HT bore + IS42 / IS52 seats (Groove), TT Ø29.3 bore to 30, DT Ø38 to 50 (Pockets from the tips), windows (Pockets from ±Y), corners with the Fillet tool ≥ tool radius.
7. **Checks:** weight (lb), FEA vs v21, plate fit, renders + agent review.

**Decision needed (sides):**
- A. Two flat faces per side, meeting at the crotch pinch (keeps the v21 pinch look, crease softened with a Fillet). Plates bent at the crease.
- B. One flat face per side (no pinch). Plates become flat sheets, the simplest part to machine. Looks plainer than v21.
