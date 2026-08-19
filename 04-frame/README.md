# 04-frame — printable chassis

| File | What |
|------|------|
| **`chassis.scad`** → `chassis-box.stl` | Hollow main box |
| **`lid.scad`** → `chassis-lid.stl` | Flat top lid (4× M3), matches box bosses |
| `params.scad` | Shared dimensions |
| `appearance.scad` | Look-dev only (not for print) |

Open the `.scad` in OpenSCAD → **F6** → **Export as STL**.

### Box (`chassis.scad`)
- Faceted outer shape + screen window (active area) + 4 LCD mount holes
- Open top; 4 short corner screw bosses
- Side walls: shaft hole + 2 M3 holes aligned with inner mount plates
- Short mount plates (clear of rear Type-C / switch)
- Speaker grille, rear ports, bottom-front caster holes
- Optional outer fillet (`use_fillet` / `fillet_r`)

### Lid (`lid.scad`)
- Covers the flat roof opening (not the sloped face)
- Underside lip locates in the opening; 4 holes line up with the box bosses
- Print outer-face down; flip so the lip drops into the box
