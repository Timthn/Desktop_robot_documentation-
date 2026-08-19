// Printable chassis BOX only — no lid, no ghost parts.
// Sealed side walls: shaft hole + 2 oval M3 slots (not through-bolts).
// Inner plates have round M3; 24 mm inboard (20 mm motor + 4 mm buffer).
// Open in OpenSCAD → F6 → File → Export → Export as STL
//
include <params.scad>

eps = 0.05;

function plate_x(side) =
    side * ((body_w/2 - wall) - mount_wall_gap - mount_plate_t/2);

// --------------------------------------------------------------------------- silhouette
module body_outer(inset = 0) {
    w = body_w - 2*inset;
    d = body_d - 2*inset;
    dh = inset;
    hull() {
        translate([-w/2, -d/2, deck + inset])
            cube([w, d, 0.2]);
        translate([-w/2, d/2 - 0.2 - inset, deck + lower_h])
            cube([w, 0.2, 0.2]);
        translate([-w/2, d/2 - slope_run - 0.2 - inset,
                   deck + lower_h + slope_rise - dh*0.3])
            cube([w, 0.2, 0.2]);
        // Flat roof ends where the slope begins (no extra inset on length —
        // w/d already include inset on both sides).
        translate([-w/2, -d/2, deck + body_h - 0.2 - inset])
            cube([w, max(1, d - slope_run), 0.2]);
    }
}

module body_rounded() {
    if (use_fillet && fillet_r > 0.01)
        minkowski() {
            body_outer(inset = fillet_r);
            sphere(r = fillet_r, $fn = 16);
        }
    else
        body_outer(0);
}

// Inner faces of the flat lid opening (cavity, after wall inset).
// lid_ix / lid_boss_* live in params.scad

module caster_hole_centres() {
    translate([-caster_span/2, caster_y, 0]) children();
    translate([ caster_span/2, caster_y, 0]) children();
}

module on_slope(along_normal = 0) {
    z0 = deck + lower_h + slope_rise/2;
    y0 = body_d/2 - slope_run/2;
    translate([0, y0, z0])
        rotate([tilt, 0, 0])
            translate([0, along_normal, 0])
                children();
}

function tt_screw_cy() = axle_y + tt_hole_y;
function tt_screw_cz() = axle_z + tt_hole_z_shift;
function shaft_cy()  = tt_screw_cy() - tt_shaft_from_screw_y;
function shaft_cz()  = tt_screw_cz();

// --------------------------------------------------------------------------- cuts
module tt_screw_centres() {
    for (dz = [-tt_hole_z_span/2, tt_hole_z_span/2])
        translate([0, tt_screw_cy(), tt_screw_cz() + dz]) children();
}

module shaft_cut(side = 1) {
    x = side * (body_w/2);
    translate([x, shaft_cy(), shaft_cz()])
        rotate([0, 90, 0])
            cylinder(h = wall + 4, d = shaft_hole_d + hole_extra, center = true);
}

module tt_screw_oval_cut(depth) {
    // Same oval on the wall and the mount plate (Ø3.5, tt_slot_extra span).
    rotate([0, 90, 0])
        hull() {
            translate([-tt_slot_extra/2, 0, 0])
                cylinder(h = depth, d = tt_slot_d + hole_extra, center = true);
            translate([ tt_slot_extra/2, 0, 0])
                cylinder(h = depth, d = tt_slot_d + hole_extra, center = true);
        }
}

module tt_screw_wall_slots(side = 1) {
    x = side * (body_w/2);
    tt_screw_centres()
        translate([x, 0, 0])
            tt_screw_oval_cut(wall + 4);
}

module tt_screw_plate_cuts(side = 1) {
    x = plate_x(side);
    tt_screw_centres()
        translate([x, 0, 0])
            tt_screw_oval_cut(mount_plate_t + 2);
}

module rear_port_cuts() {
    translate([typec_x, -body_d/2, typec_z])
        cube([typec_w + hole_extra, wall + 8, typec_h + hole_extra], center = true);
    translate([switch_x, -body_d/2, switch_z])
        cube([switch_w + hole_extra, wall + 8, switch_h + hole_extra], center = true);
}

module caster_hole_cuts() {
    caster_hole_centres()
        translate([0, 0, deck - eps])
            cylinder(h = floor_t + 3, d = caster_hole_d + hole_extra);
}

module window_cut() {
    // Front opening = active area (landscape: win_w × win_h).
    on_slope()
        cube([win_w + 0.4 + hole_extra, 40, win_h + 0.4 + hole_extra], center = true);
}

// Four M3 ovals: centres form lcd_hole_span_w × lcd_hole_span_h, shifted up the face.
module lcd_screw_cuts() {
    for (sx = [-1, 1], sz = [-1, 1])
        on_slope()
            translate([
                sx * lcd_hole_span_w/2,
                0,
                sz * lcd_hole_span_h/2 + lcd_hole_up
            ])
                rotate([90, 0, 0])
                    hull() {
                        translate([0, -lcd_slot_extra/2, 0])
                            cylinder(h = wall + 10, d = lcd_hole_d + hole_extra, center = true);
                        translate([0,  lcd_slot_extra/2, 0])
                            cylinder(h = wall + 10, d = lcd_hole_d + hole_extra, center = true);
                    }
}

// Five horizontal slots on the lower front face (below the screen), rounded ends.
module grille_cuts() {
    n     = 5;
    span  = 36;      // slot length
    slot_h = 1.5 + hole_extra;    // slot height
    pitch = 3.2;     // centre-to-centre
    z0    = deck + grille_z_from_deck;
    for (i = [0:n-1]) {
        translate([0, body_d/2, z0 + i*pitch])
            hull() {
                translate([-(span/2 - slot_h/2), 0, 0])
                    rotate([90, 0, 0])
                        cylinder(h = wall + 6, d = slot_h, center = true);
                translate([ (span/2 - slot_h/2), 0, 0])
                    rotate([90, 0, 0])
                        cylinder(h = wall + 6, d = slot_h, center = true);
            }
    }
}

// INMP441: 7 small holes (centre + hex) on the lower front, right side.
// Tiny ports beat one big hole — shorter path, less rumble, keeps dust out.
module mic_grille_cuts() {
    x = (body_w/2 - wall) - mic_from_right;
    z = deck + mic_z_from_deck;
    pts = concat([[0, 0]],
        [for (a = [0:60:300]) [mic_ring_r * cos(a), mic_ring_r * sin(a)]],
        [for (a = [30:60:330]) [2*mic_ring_r * cos(a), 2*mic_ring_r * sin(a)]]);
    for (p = pts)
        translate([x + p[0], body_d/2, z + p[1]])
            rotate([90, 0, 0])
                cylinder(h = wall + 6, d = mic_hole_d + hole_extra, center = true);
}

module top_opening() {
    translate([-body_w, -body_d, lid_seat_z])
        cube([body_w*2, body_d*2, body_h + 10]);
}

// --------------------------------------------------------------------------- solids
module lid_bosses() {
    z_top = lid_seat_z - lid_lip - boss_top_gap;
    lid_boss_centres()
        translate([0, 0, z_top - boss_h])
            cylinder(h = boss_h, d = boss_d);
}

module motor_mount_plate(side = 1) {
    // Short pad around the two M3s + a longer floor foot so it does not snap.
    x  = plate_x(side);
    y0 = tt_screw_cy() + (mount_plate_y_front - mount_plate_y_back) / 2;
    translate([x, y0, tt_screw_cz()])
        cube([mount_plate_t,
              mount_plate_y_front + mount_plate_y_back,
              mount_plate_z], center = true);
    translate([x, tt_screw_cy(), deck + floor_t + mount_plate_foot_h/2])
        cube([mount_plate_t, mount_plate_foot_y, mount_plate_foot_h], center = true);
}

module chassis_box() {
    difference() {
        union() {
            difference() {
                body_rounded();
                translate([0, 0, floor_t - eps])
                    body_outer(inset = wall);
                top_opening();
                rear_port_cuts();
                caster_hole_cuts();
                window_cut();
                lcd_screw_cuts();
                grille_cuts();
                mic_grille_cuts();
            }
            lid_bosses();
            motor_mount_plate(+1);
            motor_mount_plate(-1);
        }
        for (s = [-1, 1]) {
            shaft_cut(s);
            tt_screw_wall_slots(s);
            tt_screw_plate_cuts(s);
        }
        lid_boss_centres()
            translate([0, 0, lid_seat_z - lid_lip - boss_top_gap - boss_h - 1])
                cylinder(h = boss_h + 2, d = boss_id + hole_extra);
    }
}

// Shift so the outer bottom sits on Z=0 (printable on the bed).
// `deck` is ground clearance in the design coords, not extra plastic.
translate([0, 0, -deck])
    chassis_box();
