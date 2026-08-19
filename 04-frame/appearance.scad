// Appearance model — boxy industrial shell matching the chosen reference.
// F5 preview. Look-dev, not a printable split.
// Window is the real 4:3 cutout (58.6 × 44.2), not the ultrawide one in the picture.
//
// Open: 04-frame/appearance.scad

include <params.scad>

show_parts = false;
show_eyes  = true;

c_dark   = [0.18, 0.19, 0.21];
c_face   = [0.78, 0.79, 0.80];
c_screen = [0.04, 0.04, 0.05];
c_eye    = [0.45, 0.85, 0.62];
c_tire   = [0.13, 0.13, 0.14];
c_hub    = [0.72, 0.73, 0.74];
c_screw  = [0.62, 0.63, 0.65];
c_ghost  = [0.25, 0.55, 0.90, 0.30];

module hex_head(d=4.2, h=1.6) {
    cylinder(h=h, d=d, $fn=6);
}

module screw_at() {
    color(c_screw) hex_head();
}

// --------------------------------------------------------------------------- body
module body_outer() {
    w = body_w; d = body_d;
    hull() {
        translate([-w/2, -d/2, deck])
            cube([w, d, 0.2]);
        translate([-w/2, d/2 - 0.2, deck + lower_h])
            cube([w, 0.2, 0.2]);
        translate([-w/2, d/2 - slope_run - 0.2, deck + lower_h + slope_rise])
            cube([w, 0.2, 0.2]);
        translate([-w/2, -d/2, deck + body_h - 0.2])
            cube([w, d/2 + (d/2 - slope_run), 0.2]);
    }
}

// Point at the centre of the sloped screen plane, then rotate so +Y is the outward normal.
module on_slope(along_normal=0) {
    z0 = deck + lower_h + slope_rise/2;
    y0 = body_d/2 - slope_run/2;
    translate([0, y0, z0])
        rotate([tilt, 0, 0])
            translate([0, along_normal, 0])
                children();
}

module window_cut(extra=0.6) {
    on_slope()
        cube([win_w + extra, 50, win_h + extra], center=true);
}

module grille_cuts() {
    n = 5;
    span = 34;
    for (i = [0:n-1])
        translate([-span/2, body_d/2 - 1, deck + 7 + i*3.0])
            cube([span, 8, 1.35]);
}

module usb_cut() {
    translate([body_w/2 - 3, 10, deck + body_h*0.52])
        cube([12, 11, 4.2], center=true);
}

module mic_cut() {
    translate([16, body_d/2 + 2, deck + 10])
        rotate([90, 0, 0])
            cylinder(h=12, d=4.2);
}

module wheel_wells() {
    for (s = [-1, 1])
        translate([s * body_w/2, axle_y, axle_z])
            rotate([0, 90, 0])
                cylinder(h=10, d=wheel_d + 6, center=true);
}

module chassis() {
    difference() {
        body_outer();
        window_cut();
        grille_cuts();
        usb_cut();
        mic_cut();
        wheel_wells();
        for (x = [-body_w/2 + 8, body_w/2 - 8])
            for (y = [-body_d/2 + 8, body_d/2 - slope_run - 10])
                translate([x, y, deck + body_h - 1.2])
                    cylinder(h=4, d=3.2);
    }
}

// Three separate skins so hull cannot blob the facets together.
module faceplate() {
    difference() {
        union() {
            translate([-body_w/2, body_d/2 - 0.05, deck + 0.2])
                cube([body_w, face_t + 0.8, lower_h - 0.2]);
            on_slope(along_normal = face_t/2 + 0.6)
                cube([body_w - 0.2, face_t, slope_len - 0.4], center=true);
            translate([-body_w/2, body_d/2 - slope_run - 0.15,
                       deck + lower_h + slope_rise])
                cube([body_w, face_t, top_strip_h]);
        }
        window_cut();
        grille_cuts();
        mic_cut();
    }
}

module screen() {
    on_slope(along_normal = 0.9)
        cube([win_w - 0.4, 1.2, win_h - 0.4], center=true);
}

module eye(w=11, h=22, r=3.8) {
    hull()
        for (dx = [-1, 1], dz = [-1, 1])
            translate([dx*(w/2 - r), 0, dz*(h/2 - r)])
                rotate([90, 0, 0])
                    cylinder(h=1.6, r=r, center=true);
}

module eyes() {
    g = 10;
    on_slope(along_normal = 1.8) {
        translate([-(g/2 + 5.5), 0, 0]) eye();
        translate([ (g/2 + 5.5), 0, 0]) eye();
    }
}

module wheel() {
    rotate([0, 90, 0]) {
        color(c_tire) difference() {
            cylinder(h=wheel_w, d=wheel_d, center=true);
            cylinder(h=wheel_w + 1, d=wheel_d - 11, center=true);
        }
        color(c_hub) {
            cylinder(h=wheel_w - 10, d=wheel_d - 11, center=true);
            cylinder(h=wheel_w - 6, d=20, center=true);
            for (a = [0, 90])
                rotate([0, 0, a])
                    cube([wheel_d - 18, 5.5, 3.6], center=true);
        }
        color(c_screw) translate([0, 0, wheel_w/2 - 0.8]) hex_head(d=5.2, h=2);
    }
}

module caster() {
    color(c_dark)
        translate([0, body_d/2 - 18, caster_ball_d/2])
            sphere(d=caster_ball_d);
}

module face_screws() {
    xs = [-body_w/2 + 7, body_w/2 - 7];
    for (x = xs) {
        translate([x, body_d/2 + face_t, deck + 5.5])
            rotate([-90, 0, 0]) screw_at();
        translate([x, body_d/2 - slope_run + face_t, deck + body_h - 3.5])
            rotate([-90, 30, 0]) screw_at();
    }
}

module top_screws() {
    for (x = [-body_w/2 + 8, body_w/2 - 8])
        for (y = [-body_d/2 + 8, body_d/2 - slope_run - 10])
            translate([x, y, deck + body_h]) screw_at();
}

module side_screws() {
    for (s = [-1, 1])
        translate([s*(body_w/2), 8, deck + 13])
            rotate([0, s*90, 0]) screw_at();
}

module parts_ghost() {
    color(c_ghost) {
        on_slope(along_normal = -lcd_module_t/2 - 3)
            cube([lcd_module_w, lcd_module_t, lcd_module_h], center=true);
        for (s = [-1, 1])
            translate([s * (motor_w/2 + 8), axle_y + 6, axle_z])
                cube([motor_w, motor_l, motor_h], center=true);
        translate([0, -body_d/2 + holder_l/2 + 12, deck + wall + holder_h/2 + 1])
            cube([holder_w, holder_l, holder_h], center=true);
        translate([-6, -4, deck + wall + 8])
            cube([devkit_w, devkit_l, 13], center=true);
    }
}

// --------------------------------------------------------------------------- assembly
color(c_dark) chassis();
color(c_face) faceplate();
color(c_screen) screen();
if (show_eyes) color(c_eye) eyes();
caster();
face_screws();
top_screws();
side_screws();

for (s = [-1, 1])
    translate([s * axle_x, axle_y, axle_z])
        rotate([0, s==1 ? 0 : 180, 0])
            wheel();
if (show_parts) parts_ghost();

