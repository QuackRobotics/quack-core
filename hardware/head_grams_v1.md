# Head grams gate: best-case cuts (Woz 2026-11-23 18:40 Paris)

Status: PROPOSED. Every mass here is a Woz ESTIMATE unless it says "STL volume" (solid PLA 1.24 g/cm³, an upper bound). Nothing is weighed: no parts in hand (Naoufel 18:02).

## Gate input (Hinton 12:50, sim only, via Chief)

- Trained head (Playground `head_assembly` @ f698836): 406.6 g, CoM (8.15, −3.91, 22.77) mm.
- 434.6 g and 438.6 g heads (+28 / +32 g) fail the walk gate: vx ≈ 0.08 vs bar ≥ 0.0851, heading +52–58° (16–36° more left drift than control). Same with a point mass. Stand-up passes.
- Pass threshold between +0 and +28 g is unknown. Hinton needs rows at about +8, +13 and +20 g to find it.

## Measured inputs (upstream b23317a `print/`, `hardware/tools/stlmass.py`)

| Part (expression package) | STL volume | Solid PLA |
|---|---|---|
| bulb.stl (×2) | 1.695 cm³ each | 2.10 g each |
| left_eye.stl | 1.428 cm³ | 1.77 g |
| right_eye.stl | 4.629 cm³ | 5.74 g |
| speaker_stand.stl | 6.986 cm³ | 8.66 g |
| speaker_interface.stl | 1.804 cm³ | 2.24 g |
| Printed subtotal | | 22.61 g |
| Rest of the 45.6 g (cam, glass ×4, full_speaker) | | ≈ 23.0 g by difference, not itemised in the XML |

Upstream projector parts (`flash_light_module` 15.52 g, `flash_reflector_interface` 2.74 g, STL volume solid) are **not** in robot.xml (0 matches), so they were never in any trained head. Moving the projector to the shoulder keeps ≈ 18 g (upper bound) out of the head. That's why I don't count it as a cut.

## Cut list, against the current 438.6 g estimate

| # | Cut | Δ head | Confidence | Cost / owner |
|---|---|---|---|---|
| 1 | Right eye = mirrored left_eye.stl (already in the 434.6 g row if Hinton used it) | −3.97 g | STL volume | Luxo look call |
| 2 | 2× BCAP0010 supercaps from the head HAT to the trunk board | −6.2 g | catalogue mass from the 02:45 table | Hold-up path crosses the neck: the PI pair R adds to the 0.26 Ω LDO path, so the 0.53 s worst case shrinks. Must be re-derived, then Vmin bench |
| 3 | HAT FR4 1.6 → 1.0 mm (65×30, 4-layer allowed at JLC) | −2.2 g | FR4 density est. | Stiffness of the 40-pin header joint. Torque spec unchanged |
| 4 | CM3 bracket designed to camera net 0 g, not +10 | 0 … −10 g | unknown upstream cam mass | Weigh the upstream cam first |
| 5 | Speaker stand → ring clamp (8.66 g STL now) | −3 … −5 g | est. | Woz/Luxo CAD |
| 6 | Eye bulb carriers → LED on a glued pad (2× 2.10 g STL) | −2 … −3 g | est. | Luxo |
| 7 | Phantom Waveshare 42×33 board in the trained head (robot.xml places it twice, BOM buys 1) | −4 … −16 g *on paper* | open: Hinton has the Playground XML | If Playground counts it, our real head is lighter than the 438.6 g estimate by that much |

- **Realistic (only 1, 2, 3, 5 low, 7 low):** −19.4 g → **≈ 419 g (+12.6 g over trained)**.
- **Best case (all, high end):** −46.4 g → **≈ 392 g (−14 g under trained)**.
- Without #7 the best physical case is −30.4 g → **≈ 408 g (+1.6 g)**.

## Hypothesis for Hinton: the drift may come from lateral CoM, not grams

The added mass sits on the head's +y (left) side: HAT + caps at y ≈ +47 mm. The heavy rows drift **left**. Cut #2 moves the CoM y from −1.55 to ≈ −2.25 mm (438.6 → 432.4 g), back toward the trained −3.91. Requested sim rows:

1. +28 g with CoM y at the trained −3.91 mm (grams only).
2. +0 g with CoM y at −1.55 mm (offset only).

If (2) drifts and (1) doesn't, cut #2 or a right-side balance placement matters more than total grams. Not proven.

## Next

Hinton: the threshold rows and the two CoM rows. Luxo: #1, #5, #6. Woz: re-derive hold-up for #2 before it's proposed for the BOM. Nothing changes the BOM until Chief rules.

## v2 after Hinton's threshold rows (Woz 2026-11-24 11:05 Paris, via Chief)

Chief's provisional budget: head ≤ +13 g over trained (≤ ≈419.6 g). Playground 968b18de has the Waveshare board in the trunk only, so cut #7 = 0 g.

**Correction: the realistic case no longer fits.** Without #7 it is 438.6 − 15.4 = **423.2 g (+16.6 g), over budget by 3.6 g.**

| Step | Cut | Δ | Head | Over trained | CoM (mm) | Basis |
|---|---|---|---|---|---|---|
| start | Option C, cam net +10, HAT+caps, amp+mic | | 438.6 | +32.0 | (8.31, −1.55, 20.44) | head_layout_v1 |
| 1 | right eye = mirrored left | −3.97 | 434.6 | +28.0 | (8.30, −1.20, 20.40) | STL volume |
| 2 | 2× BCAP0010 to trunk (hold-up e863193, needs 0.21 s sync bench) | −6.2 | 428.4 | +21.8 | (8.24, −1.90, 20.61) | catalogue |
| 3 | HAT FR4 1.6 → 1.0 mm | −2.2 | 426.2 | +19.6 | (8.19, −2.15, 20.68) | FR4 est. |
| 5 | speaker stand → ring clamp (low end) | −3.0 | 423.2 | +16.6 | (8.18, −1.67, 20.66) | est. |
| 6 | bulb carriers → glued LED pad (low end) | −2.0 | 421.2 | +14.6 | (8.17, −1.68, 20.61) | est. |
| 4 | CM3 bracket held to camera net ≤ +3 g (was +10 allowance) | −7.0 | **414.2** | **+7.6** | (8.29, −1.70, 21.82) | needs upstream cam mass |

- Path to ≤ 419 g with margin: steps 1–6 plus #4 → ≈414 g, 5.4 g under the 419.6 g budget. Without #4 the best is 421.2 g (fails by 1.6 g).
- #4 is the deciding line. It depends on the upstream `cam` mass inside the 45.6 g package, which is not in the XML; someone with Onshape access must read it. If the CM3 + bracket can't come in ≤ cam + 5.5 g, the head fails the budget.
- Small extras, not counted: amp breakout merged onto the HAT (≈ −1.5 g est.), low-profile 40-pin header instead of a stacking header (≈ −1.5 g est.).
- CoM positions of cuts are Woz estimates: eye (10.35, −40, −58), caps (12, 47, 6), speaker stand (10.1, −70, 24), bulbs (10.35, ±40, −55), camera (1, 0, −51). Eye and bulbs **corrected 2026-11-24**: they were (9.9, −40, 25) and (10, 0, 30). The CoM columns in this table and in the Hinton rows below still use the old positions; use the corrected rows in "Correction: eye and bulb positions".

### Where the extra grams sit (+32 g, 438.6 case)

| Item | Δ | Position (head_assembly, mm) |
|---|---|---|
| CM3 + bracket net | +10 (0…+10) | (1, 0, −51) |
| HAT + 2 caps | +18 | (17, 47, 6) |
| amp breakout, right by speaker (head_layout_v1 l.93) | +2 | (10, −45, 25) |
| mic, left wall (head_layout_v1 l.121) | +2 | (9.9, 74.5, 25) |
| **Itemised centroid** | **+32** | **(11.1, 28.3, −9.4)** |
| Implied by 406.6 → 438.6 CoM | +32 | (10.3, 28.4, −9.2) |

Hinton's (10.3, +38.1, −1.6) matches in x, is 2–10 mm further +y and ≈8 mm higher in z. The 1.8–8 mm gap between my two rows is rounding in the published CoM values. Recommend the final candidate (414.2 g, CoM above) as a full-body row, not a point mass.

### Board masses (nothing weighed)

- Waveshare Bus Servo Adapter (A): 16 g, Waveshare product page. Not bought; our trunk IMU-to-servo board replaces it. Its mass in Playground's 0.698526 kg trunk: Hinton can read it; I have not.
- Our trunk IMU-to-servo board: not laid out, no mass.
- Zero Robot HAT (head): ≈11.8 g at 1.6 mm (FR4 5.8 + header 3 + parts 3), ≈9.6 g at 1.0 mm. Woz estimates.
- Waveshare board mass/CoM inside the trunk: not read (no Onshape access). Weigh it on the 0.1 g scale when one is on the bench (Chief 2026-11-24).

## Rows for Hinton, full inertia (Woz 2026-11-24, `hardware/tools/headrow.py`, `headopts.py`)

Point-mass deltas on the trained head (Playground `head_assembly` @ f698836 = b9be205: 406.607 g, CoM (8.154, −3.908, 22.773) mm). Inertia about the CoM in the head_assembly frame, kg·m², MJCF fullinertia order Ixx Iyy Izz Ixy Ixz Iyz. Removed parts are negative point masses (their own inertia ignored). All masses and positions are Woz estimates; nothing weighed.

| Row | Mass (g) | CoM (mm) | Δ from trained (mm) | fullinertia |
|---|---|---|---|---|
| B 421.2 (cuts 1, 2, 3, 5, 6) | 421.24 | (8.237, −1.685, 20.596) | (+0.08, +2.22, −2.18) | 2.52161e-3 1.74306e-3 1.10197e-3 −8.31130e-6 8.90054e-5 −1.01245e-5 |
| A 414.2 (+ cut 4) | 414.24 | (8.360, −1.714, 21.806) | (+0.21, +2.19, −0.97) | 2.48510e-3 1.70620e-3 1.10158e-3 −8.39812e-6 9.26939e-5 −1.09834e-5 |
| 411.2 (A + amp on HAT + header), DROPPED, fails y | 411.2 | (8.33, −1.62, 21.83) | (+0.18, +2.29, −0.94) | 2.47870e-3 1.70584e-3 1.09538e-3 −8.12032e-6 9.25675e-5 −1.20290e-5 |
| **410.0**: A + header, mic → right wall, amp breakout → right wall, HAT parts + FR4 (6.6 g) → trunk, 3.88 g ballast | 410.02 | (8.205, −4.200, 22.148) | (+0.05, −0.29, −0.62) | 2.48560e-3 1.70356e-3 1.10351e-3 −3.83553e-6 9.15456e-5 −1.55733e-5 |
| **407.4**: as 410.0, but all HAT mass (8.1 g) → trunk, 2.75 g ballast | 407.39 | (8.167, −4.200, 22.200) | (+0.01, −0.29, −0.57) | 2.47606e-3 1.70304e-3 1.09425e-3 −3.29793e-6 9.13375e-5 −1.70325e-5 |
| 412.7: A + low-profile header, amp breakout stays right (10, −45, 25) | 412.74 | (8.328, −1.891, 21.863) | (+0.17, +2.02, −0.91) | 2.48115e-3 1.70571e-3 1.09790e-3 −7.76448e-6 9.24883e-5 −1.21425e-5 |

- **Cut #4 basis (camera net ≤ +3 g):** the upstream `cam` can't be estimated by STL volume. It's a comment-only part in both Playground b9be205 (`<!-- Part cam -->`, no geom, no mesh) and upstream b23317a robot.xml, and no cam STL exists in `print/` or the assets. Its mass is merged into the 406.607 g head inertial at an Onshape-assigned value I can't read. The upstream BOM buys an unbranded "Raspberry pi camera" (AliExpress, ≈ €4.8), not the SC1223. The SC1223 product brief (RP-008151-DS-1) gives 25 × 24 × 11.5 mm and **no mass**. So cut #4 stays unverified on paper. A bench weigh settles it: SC1223 plus the printed bracket (the bracket by STL volume once Luxo draws it), against the upstream camera weighed or read from Onshape.
- **Y_RIGHT = −72 mm assumption (410.0 and 407.4 rows):** the amp breakout and the ballast sit at (10, −72, 25), my estimate of the inner right wall, mirrored from the mic wall. Not ray-cast against the head shell. Mic mirrored to (9.9, −74.5, 25). Ballast for y −4.2 is grams = m·(y − (−4.2)) / (−4.2 − Y_RIGHT); a wall 1 mm further in adds ≈0.06 g.
- Not counted in either row: neck pigtail/connector mass that replaces the board in the head.
- Hinton's lateral band (via Chief 2026-11-24): Δy ∈ [−1.55, +1.0] mm, absolute y −5.46 … −2.91 mm; aim y −4.2 so the ±0.6 mm centroid uncertainty fits.

## Correction: eye and bulb positions (Woz 2026-11-24, rev. 15:45 Paris)

- **Mesh basis.** Shell, bezels and bulbs are the upstream **printed** parts, Open_Duck_Mini b23317a `print/` (head.stl sha1 c50db91ff1). The sim mesh (mini_bdx `open_duck_mini_v2/head.stl`, sha1 e6bdea68de, = quack-sim third_party) is a different shell revision: +12.12 cm³ in print (229.35 vs 217.23), surface p50 0.64 mm / p99 3.24 mm / max 5.4 mm apart, same bounding box (`woz/eyefit/printfit2.py`, `meshcmp.py` on razer). Masses and CoM rows here never used either head shell: the shell is inside the Playground `head_assembly` inertial. Only the eye/bulb positions come from the meshes.
- **What was wrong.** Cut #1 (right eye) and cut #6 (bulbs) were placed at (9.9, −40, 25) and (10, 0, 30). The eye holes are in the front wall (z −59.05 … −56.05, head_assembly frame).
- **Eye holes, print/head.stl:** circle fit, 4 slices z −58.8 … −56.5: **both Ø25** (24.98–24.99), centred (10.35, ±40.00), rms ≤ 0.009 mm. The sim mesh has the left hole at Ø20; that is a sim-mesh artefact, not the printed part.
- **Upstream parts** (print/ STLs are already placed in the head print frame; robot.xml `head` geom transform to head_assembly):
  - left_eye: bezel, Ø40 OD, 4.3 mm proud (z −63.35 … −59.05), 1.77 g solid PLA, centroid (10.35, +40, −61.05).
  - right_eye: bezel, Ø45/Ø38/Ø35 stepped OD, 8.4 mm proud (z −67.45 … −59.05), 5.74 g, centroid (10.35, −40, −62.06).
  - Both bezels: Ø25 bore at the head face, then a **Ø29.6 counterbore** to the front face: left from 0.75 mm, right from ≈ 4.6 mm proud (0.25 mm bins).
  - bulb: 2 mm plate behind the wall (z −56.05 … −54.05), Ø12 / Ø7.3 central hole, 2.10 g, centroid (10.35, −40, −55.08).
- **New positions:** cut #1 at (10.35, −40, −62.51) (right bezel out at −62.06, mirrored left in at −61.05, mass-weighted), bulbs (10.35, ±40, −55.08). These now come from the print STLs, not estimates.
- **Effect:** masses unchanged; CoM z up ≈ 1.2 mm against the old positions; x and y unchanged within 0.01 mm. `tools/eyerow.py` reproduces the published rows with the old positions, then gives the corrected rows.

| Row (corrected) | Mass (g) | CoM (mm) | Δ from trained (mm) | fullinertia |
|---|---|---|---|---|
| B 421.2 | 421.24 | (8.232, −1.685, 21.825) | (+0.08, +2.22, −0.95) | 2.47915e-3 1.70379e-3 1.09876e-3 −8.37857e-6 8.79234e-5 2.89987e-6 |
| A 414.2 | 414.24 | (8.354, −1.714, 23.055) | (+0.20, +2.19, +0.28) | 2.44138e-3 1.66567e-3 1.09837e-3 −8.46532e-6 9.16721e-5 2.02632e-6 |
| 412.7 | 412.74 | (8.322, −1.891, 23.117) | (+0.17, +2.02, +0.34) | 2.43737e-3 1.66512e-3 1.09469e-3 −7.83124e-6 9.14501e-5 7.75544e-7 |
| 410.0 (3.88 g ballast) | 410.02 | (8.199, −4.200, 23.411) | (+0.04, −0.29, +0.64) | 2.44152e-3 1.66267e-3 1.10030e-3 −3.89654e-6 9.04426e-5 −3.85055e-6 |
| 407.4 (2.75 g ballast) | 407.39 | (8.161, −4.200, 23.470) | (+0.01, −0.29, +0.70) | 2.43193e-3 1.66209e-3 1.09104e-3 −3.35894e-6 9.02151e-5 −5.30975e-6 |

### Eye light net mass (replaces cut #6)

- **Disc:** Ø29.4 in both eyes, seated on the bezel Ø29.6 counterbore ledge (Chief ruling (b) 2026-11-24 15:41, proto, no CAD change, no glue; replaces the Ø25 disc diameter of the 15:06 ruling). Ledge z from print/left_eye.stl / right_eye.stl: left −59.80 (0.75 mm proud, pocket ≈ 3.55 mm), right −63.65 (≈ 4.6 mm proud, pocket ≈ 3.8 mm); the disc rear face sits on the ledge. 0.1 mm radial clearance per side (Ø29.4 in Ø29.6), not toleranced against print shrink; check at first print.
- **In, per eye:** Cree C513A-MSN + wire 0.3 g (est., not read), tapered PETG tube (half of a straight 1.2 mm wall over 22.35 mm, Ø25 bore), centroid at the LED depth: left z −49.25, right −53.10, so the LED tip sits 10.55 mm behind each disc rear face (Luxo diffusion call, Chief 2026-11-24 15:53; was −47 both). Tube mass kept at the 22.35 mm length as an upper bound; LED-mount fit in `hardware/tools/logs/ledfit.log`: no clash in z −56..−40; Ø29.4 diffuser disc as its own point at the ledge (left z −60.3 / right −64.15 proto, −60.8 / −64.65 final). LED-to-disc spacing grows by 2.25 mm left and 6.1 mm right if the LED does not move; that is Luxo's diffusion call and moves the CoM ≤ 0.05 mm. Densities PETG 1.27, PMMA 1.19 g/cm³ are typical values, not datasheet.
- **Out:** both upstream bulb plates, 2.10 g each (solid-PLA STL volume, an upper bound). The bezels stay (Luxo look parts). The upstream glass is not itemised, so its removal is not counted: if the disc replaces it, the real net is lower.
- **Seat:** closed by ruling (b). The bulb plate stays removed.

| Build | Left Ø29.4 (g) | Right Ø29.4 (g) | Pair (g) | Net vs upstream bulbs | Net vs the cut-#6 rows |
|---|---|---|---|---|---|
| Proto, PETG 1.0 mm disc | 2.56 | 2.56 | 5.12 | +0.93 g | +2.93 g |
| Final, PMMA 2.0 mm disc | 3.32 | 3.32 | 6.64 | +2.43 g | +4.43 g |

| Row + eye light | Mass (g) | CoM (mm) | Δ from trained (mm) | fullinertia |
|---|---|---|---|---|
| A 414.2 (proto) | 417.16 | (8.368, −1.702, 22.509) | (+0.21, +2.21, −0.26) | 2.46383e-3 1.68344e-3 1.10308e-3 −8.47526e-6 9.21237e-5 2.01909e-6 |
| 412.7 (proto), plan of record | 415.66 | (8.337, −1.877, 22.569) | (+0.18, +2.03, −0.20) | 2.45985e-3 1.68292e-3 1.09939e-3 −7.84238e-6 9.19092e-5 8.08693e-7 |
| 410.0 (proto), ballast 4.06 g | 413.13 | (8.215, −4.200, 22.858) | (+0.06, −0.29, +0.08) | 2.46501e-3 1.68060e-3 1.10589e-3 −3.90085e-6 9.09308e-5 −3.26472e-6 |
| 407.4 (proto), ballast 2.93 g | 410.50 | (8.178, −4.200, 22.913) | (+0.02, −0.29, +0.14) | 2.45544e-3 1.68005e-3 1.09663e-3 −3.36325e-6 9.07121e-5 −4.72392e-6 |
| A 414.2 (final disc) | 418.67 | (8.375, −1.695, 22.201) | (+0.22, +2.21, −0.57) | 2.47731e-3 1.69450e-3 1.10550e-3 −8.48033e-6 9.23791e-5 2.12230e-6 |
| 412.7 (final disc), plan of record | 417.17 | (8.344, −1.871, 22.259) | (+0.19, +2.04, −0.51) | 2.47334e-3 1.69400e-3 1.10182e-3 −7.84806e-6 9.21688e-5 9.34708e-7 |
| 410.0 (final disc), ballast 4.16 g | 414.73 | (8.223, −4.200, 22.545) | (+0.07, −0.29, −0.23) | 2.47903e-3 1.69176e-3 1.10876e-3 −3.90306e-6 9.12066e-5 −2.82186e-6 |
| 407.4 (final disc), ballast 3.02 g | 412.10 | (8.186, −4.200, 22.598) | (+0.03, −0.29, −0.17) | 2.46947e-3 1.69122e-3 1.09950e-3 −3.36546e-6 9.09929e-5 −4.28106e-6 |

- All rows ≤ 419.6 g; tightest is A final disc at 418.67 g (0.93 g margin). Superseded: the 15:20 rows (left Ø20 disc, eye at z −58) and the 15:36 Ø25-disc rows (8d8ce47) are replaced by the tables above.
- The 441.3 / 442.2 g figures from the 2026-11-24 eye-fit report are withdrawn: they were gross additions (no bulbs out) on the stale 434.6 g baseline.
- Nothing is weighed. A bench weigh of the bulb plates and the printed tube settles the net.

### Sources (reproducible from git)

Every geometry constant in the eye-light rows comes from a script in `hardware/tools/`, with its output in `hardware/tools/logs/`; all logs re-generated and checked identical in numbers on 2026-12-01. Scripts are `ruff format` (line length 120) clean; formatting changed no output. Inputs: upstream Open_Duck_Mini **b23317a**, `R=<odm>/mini_bdx/robots/open_duck_mini_v2`, `P=<odm>/print`; Playground **b9be205** `G=<playground>/playground/open_duck_mini_v2/xmls/assets/head.stl`. Rows: `python3 eyerow.py` (no inputs).

| Constant | Value | Script (run from `hardware/tools/`) | Log |
|---|---|---|---|
| Print head eye holes | Ø24.98–24.99 at (10.35, ±40) | `printfit2.py $R $P $G` | `printfit2.log` l.12–19 |
| Sim head eye holes (left Ø20 is a sim-mesh fault) | Ø20.00 / Ø25.00 | `rimfit.py $R` | `rimfit.log` |
| Bezel and bulb masses, centroids | 1.77 / 5.74 / 2.10 g; z −61.05 / −62.06 / −55.08 | `meshcmp.py $R $P .` | `meshcmp.log` (eye-part block) |
| Cut #1 z, bulb z | Z_EYE −62.51 (mass-weighted), Z_BULB −55.08 | `eyerow.py:12` | from `meshcmp.log` |
| Counterbore ledge (disc rear) | left −59.80, right −63.65 | `printfit2.py` radial profile, 0.25 mm bins | `printfit2.log` l.35–38; `eyerow.py:15` |
| LED tip depth, mount fit | left −49.25, right −53.10; no clash in z −56…−40 | `ledfit.py $R $P` | `ledfit.log`; `eyerow.py:13` |
| Eye-axis clearances | per part, z bands | `eyefit3.py $R`, `eyefit3b.py $R` | `eyefit3.log`, `eyefit3b.log` |
| Upstream eye-part profiles | extents, radial profile | `eyeparts.py $P` | `eyeparts.log` |
| Projector tube vs print head + bezels | 16.05 mm min, bezel 53.45 mm, HAL clamp box | `projbez.py $R $P` | `projbez.log` |

UNVERIFIED as before: LED + wire 0.3 g, PETG/PMMA densities, tube mass (upper bound). projbez re-runs all vertices only for nodes under 14 mm, so its 16.05 mm is an every-7th-vertex figure.

## HAT-to-trunk option: neck conductors (scoping, not a change)

Today the 12-pin JST-GH signal connector carries 11 of 12: SDA, SCL, 2 twist GNDs, 3V3 (I²C); GPIO22, GPIO27, foot GND; SW_EN (GPIO17); INA226 ALERT; projector gate GPIO25. Power stays on the Micro-Fit 2×2 (PI pair, AUX pair); the STS bus and USB are separate leads.

| HAT function | If moved to the trunk | Extra neck conductors |
|---|---|---|
| LTC3226 hold-up controller, PFO → GPIO6 | Controller next to the caps (already trunk, cut 2) | **+1** |
| LTC3226 PGOOD → CAPGOOD GPIO5 | as above | **+1** |
| Held-up 5 V to the Pi | rides the existing PI pair | 0 |
| INA226 ALERT 10 kΩ pull-up | to trunk, line already crosses | 0 |
| SG90 PWM GPIO12/13 1 kΩ series | in-line at the SG90 lead, head | 0 |
| I²S GPIO18–21 + SD_MODE 100 Ω, SD_MODE pull-down | onto the amp/mic breakouts, head | 0 |
| Eye LEDs GPIO23/24 | head loads | 0 |

- **Result: 13 conductors against 12. Over by 1.**
- Ways back inside: (a) JST-GH 14-pin (GH is made in 2–15 circuits, 1 A at AWG 26, JST GH series page): 13/14, 1 spare. (b) BNO055 UART mode (harness fallback 1) frees 1: 12/12, no spare. (c) Keep the LTC3226 in the head: 0 extra, but that mass stays at y +47 and the 410.0/407.4 rows no longer hold.
- Side effects to check before any decision: the PFI trip (4.70 V, sensed on the HAT today) would sense on the trunk side of the 21 mΩ PI pair, so the 0.045 V drop has to be added back into the setpoint; the head loses its board, so the neck harness needs an in-line connector or a pigtail soldered to the Pi header, with its own strain relief; the 1,000-cycle flex test would log 20 conductors (13 signal + 4 power + 3 STS bus), not 18.

## Mechanical-green additions (Atlas condition, Chief accepted 2026-11-24)

- [ ] **Head mass, weighed:** the assembled head (all parts, glue, cables up to the neck connector) on a 0.1 g scale is ≤ trained + 8 g = **≤ 414.6 g**. CAD numbers don't count.
- [ ] **Head CoM y, measured:** two-point hang or knife-edge balance on the assembled head. The method must resolve y to better than ±0.5 mm. Record the method, repeat count and spread. **WARNING, not a gate** (Chief 2026-11-24): if y lands outside Hinton's band (absolute y −5.46 … −2.91 mm, head_assembly frame), flag it to Chief and Atlas. The gate is Atlas's paired DR drift (median Δheading ≤ +8°/100 s, heading hold on) plus vx. The ±0.5 mm accuracy requirement stays a check.
- Plan of record: low-profile 40-pin header. The amp-to-HAT cut is dropped (fails the y band, rows above).
