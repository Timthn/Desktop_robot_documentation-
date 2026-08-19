// Desktop robot — mechanical parameters (printable chassis).
// Units: mm. Origin: floor, body XY centre, +Y forward, +Z up.

// --- kinematics (locked) -----------------------------------------------------
wheel_d           = 65;       // measured (was 70)
wheel_w           = 30;
wheel_hub_d       = 54;
axle_z            = 34;       // 32.5 theoretical + 1.5 mm buffer
motor_bottom_z    = 19;       // shaft ~15 mm above motor underside
deck              = 20;       // box bottom = front caster height (measured 2 cm)

// --- TT motor mounts (sealed side walls — shaft hole only) -------------------
motor_l           = 70;
motor_w           = 20;       // measured TT thickness
motor_h           = 25;
shaft_hole_d      = 7.5;      // TT D-shaft ~5.4; extra clearance through wall

// Inner plates: screw the motor here. Shaft only goes through the outer wall.
mount_wall_gap    = 24;       // 20 mm motor + 4 mm clearance
mount_plate_t     = 4.0;
mount_plate_y_front = 8;      // +Y from screw centre (motor body) — shortened
mount_plate_y_back  = 6;      // −Y toward shaft
mount_plate_z     = 28;
mount_plate_foot_y = 22;      // floor foot, longer than the pad so it does not snap
mount_plate_foot_h = 6;       // foot height sitting on the inner floor
// TT face: two M3 on the +Y side of the shaft. Wall: shaft + 2 ovals.
// Shaft centre ≈ 2 cm (−Y) from the screw-pair centre (+Y = toward front).
tt_hole_y              = 23;       // screw pair centre ahead of shaft (+Y)
tt_shaft_from_screw_y  = 23;       // 2.3 cm — shaft hole behind screw-pair centre
tt_hole_z_span         = 18;       // centre-to-centre between the two small holes
tt_hole_z_shift        = 5.0;      // wall + plate M3s together (+ floor thickness)
tt_slot_d         = 3.5;      // oval width — wall + plate match
tt_slot_extra     = 2.5;      // oval length (~6 mm tall on the wall)

// --- caster bracket on bottom front: two holes, 40 mm apart, left–right -----
caster_hole_d     = 3.2;
caster_span       = 40;       // measured centre-to-centre

// --- shell -------------------------------------------------------------------
wall              = 2.1;      // was 2.4 — left/right walls −0.3 mm
floor_t           = 4.0;      // was 3.0; a bit stiffer under the caster
lid_t             = 2.8;
lid_lip           = 1.2;
lid_clear         = 0.45;     // lip-to-wall gap so the lid can find the holes
fillet_r          = 1.6;
use_fillet        = true;     // outer edge rounding (minkowski — F6 slower)

// --- rear panel ports (−Y = back) -------------------------------------------
typec_w           = 11.0;     // was 9.5 — +1.5 mm so the plug fits
typec_h           = 5.3;      // was 3.8
typec_from_floor  = 7.0;      // was 3 — hole sat too low vs the inner floor
typec_z           = deck + floor_t + typec_from_floor + typec_h/2;
typec_from_right  = 35;       // centre to inner right wall (wall thickness excluded)

switch_w          = 20.0;     // 2.0 cm
switch_h          = 15.0;     // 1.5 cm
switch_from_floor = 4.5;      // was 0.5 — same +4 mm as Type-C
switch_z          = deck + floor_t + switch_from_floor + switch_h/2;
switch_from_left  = 25;       // centre to inner left wall (wall thickness excluded)

body_w            = 104;      // was 96; extra 4 mm each side for LCD + wiring
body_d            = 112;
lower_h           = 39;       // slope/screen height locked (do not use this to shorten)
slope_len         = 56;
tilt              = 15;
top_strip_h       = 4;        // +2 mm on the roof beam (holes unchanged)

slope_rise        = slope_len * cos(tilt);
slope_run         = slope_len * sin(tilt);
body_h            = lower_h + slope_rise + top_strip_h;

lid_seat_z        = deck + body_h - lid_t;
inner_top_z       = lid_seat_z - lid_lip;

axle_from_rear    = 35;       // shaft (large side hole) to outer rear face
axle_y            = -body_d/2 + axle_from_rear;
axle_x            = body_w/2 + wheel_w/2 - 2;
caster_y          = body_d/2 - 14;

// Front speaker grille + MEMS mic — shift with floor thickness (+5 mm from first print).
grille_z_from_deck = 11.5;    // was 6.5
mic_from_right    = 14;       // cluster centre to inner right wall (was 5 — too tight)
mic_z_from_deck   = 15;       // was 10
mic_hole_d        = 1.8;
mic_ring_r        = 2.6;

// Rear-port X: +X = robot right. Distances are from the inner side walls.
typec_x           =  (body_w/2 - wall) - typec_from_right;
switch_x          = -(body_w/2 - wall) + switch_from_left;

boss_d            = 7.0;      // 4 corner cylinders
boss_h            = 12;
boss_top_gap      = 0.6;
boss_wall_overlap = 1.2;      // embed into walls so they don't snap off
boss_id           = 2.9;      // M3 pilot
lid_hole_d        = 3.5;

// Lid screw centres — single source for chassis.scad + lid.scad
function lid_ix()       = body_w/2 - wall;
function lid_iy_back()  = -(body_d/2 - wall);
function lid_iy_front() = body_d/2 - slope_run - wall;

function lid_boss_cx(sx) = sx * (lid_ix() - boss_d/2 + boss_wall_overlap);
function lid_boss_cy(sy) = (sy < 0)
    ? lid_iy_back()  + boss_d/2 - boss_wall_overlap
    : lid_iy_front() - boss_d/2 + boss_wall_overlap;

module lid_boss_centres() {
    for (sx = [-1, 1], sy = [-1, 1])
        translate([lid_boss_cx(sx), lid_boss_cy(sy), 0]) children();
}

// --- display: 2.8″ ST7789 (measured, landscape, centred on the face) ---------
lcd_module_w      = 80;       // PCB envelope (approx — not measured)
lcd_module_h      = 50;
lcd_module_t      = 5.5;
lcd_aa_w          = 70;       // active area 7.0 × 4.5 cm
lcd_aa_h          = 45;
win_w             = lcd_aa_w; // front cutout = active area
win_h             = lcd_aa_h;
// Four M3 holes: centres form a 7.5 × 4.5 cm rectangle, same centre as AA.
lcd_hole_span_w   = 75;
lcd_hole_span_h   = 45;
lcd_hole_d        = 3.2;      // M3 clearance (oval width)
lcd_slot_extra    = 3.0;      // oval length along the slope (up/down play)
lcd_hole_up       = 3.0;      // shift the 4 holes up the face, toward the lid
lcd_behind        = 20;
face_t            = 2.4;
devkit_l          = 62.74;
devkit_w          = 25.40;
holder_l          = 75;
holder_w          = 20;
holder_h          = 19;
tp4056_l          = 28;
tp4056_w          = 17.5;
tp4056_h          = 4.5;
speaker_l         = 40;
speaker_w         = 20;
speaker_h         = 8;
caster_h          = 22;
caster_ball_d     = 16;

// All through-holes / ports get this extra so FDM sag doesn't pinch the opening.
// Applied at the cut, not to hole centres.
hole_extra        = 0.02;

$fn               = 48;
