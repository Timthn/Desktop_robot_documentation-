// Printable LID for the desktop-robot chassis box.
// Boss hole centres come from params.scad (same as chassis.scad).
//
// Open in OpenSCAD → F6 → Export as STL
// Print flat (outer face on bed). Flip when installing so the lip drops in.
//
include <params.scad>

eps       = 0.05;
lid_inset = 0.4;    // outer plate slightly inside outer silhouette

module lid() {
    // Flat top only (rear → slope start). Origin XY = body centre.
    // Z=0 = outer face (bed); lip grows +Z (into the box after flip).
    w_outer = body_w - 2*lid_inset;
    d_outer = body_d - slope_run - 2*lid_inset;
    y_outer = -body_d/2 + lid_inset;

    w_lip = 2*lid_ix() - 2*lid_clear;
    y_lip = lid_iy_back() + lid_clear;
    d_lip = lid_iy_front() - lid_iy_back() - 2*lid_clear;

    difference() {
        union() {
            translate([-w_outer/2, y_outer, 0])
                cube([w_outer, d_outer, lid_t]);
            translate([-w_lip/2, y_lip, lid_t - eps])
                cube([w_lip, d_lip, lid_lip + eps]);
        }
        lid_boss_centres()
            translate([0, 0, -1])
                cylinder(h = lid_t + lid_lip + 2, d = lid_hole_d + hole_extra);
    }
}

lid();
