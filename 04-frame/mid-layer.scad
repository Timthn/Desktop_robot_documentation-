// Printable middle deck — a flat rectangle, not attached to the box.
// 80 × 50 × 5 mm (8 cm × 5 cm × 0.5 cm).
//
// Open in OpenSCAD → F6 → Export as STL
// Print the large face on the bed.

w = 80;
d = 50;
t = 5;

// XY centre; Z=0 is the bottom (print bed).
translate([-w/2, -d/2, 0])
    cube([w, d, t]);
