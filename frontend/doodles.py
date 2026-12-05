# doodles.py
# PURPOSE: Our hand-drawn doodles, stored as SVG drawing instructions.
# SVG describes a picture with text, like "draw a line from here to there".
# Each doodle is a few shapes drawn on a 24 x 24 grid.
# Inside each "d" attribute: M = move to a point, L = line to, Q = curve to,
# a = arc (part of a circle), h/v = horizontal/vertical line, Z = close the shape.

# One doodle per food (the keys match our class names exactly)
FOOD_DOODLES = {
    "pizza": '<path d="M3 5 Q12 1 21 5 L12 22 Z"/><path d="M3.6 6.6 Q12 3 20.4 6.6"/><circle cx="10" cy="9" r="1.4"/><circle cx="14.5" cy="11" r="1.4"/><circle cx="11.5" cy="14.5" r="1.1"/>',
    "hamburger": '<path d="M4 11 Q4 4 12 4 Q20 4 20 11 Z"/><path d="M3 13 q1.5 -1.5 3 0 t3 0 t3 0 t3 0 t3 0"/><path d="M4 15.5 h16"/><path d="M4 17.5 h16 v1 a2.5 2.5 0 0 1 -2.5 2.5 h-11 a2.5 2.5 0 0 1 -2.5 -2.5 z"/><path d="M9 7 l.6 .6 M13 6 l.6 .6 M16 8 l.6 .6"/>',
    "french_fries": '<path d="M6 10 L8 21 H16 L18 10 Z"/><path d="M9 10 L8.5 4 M12 10 V3 M15 10 L15.5 4 M17 10 L18 5.5"/><path d="M9.5 14 q2.5 2 5 0"/>',
    "samosa": '<path d="M3.5 19 L12 4.5 L20.5 19 Z"/><path d="M6 19 v-1.6 M8.5 19 v-1.6 M11 19 v-1.6 M13.5 19 v-1.6 M16 19 v-1.6 M18.5 19 v-1.6"/><path d="M12 4.5 L10.5 15"/>',
    "chicken_curry": '<path d="M2.5 12.5 H21.5 A9.5 7.5 0 0 1 2.5 12.5 Z"/><path d="M8 9.5 q-1.2 -2 0 -4 M12 9.5 q-1.2 -2 0 -4 M16 9.5 q-1.2 -2 0 -4"/><circle cx="9" cy="15" r="1"/><circle cx="13" cy="16" r="1"/><circle cx="15.5" cy="14.5" r=".8"/>',
    "fried_rice": '<path d="M2.5 12.5 H21.5 A9.5 7.5 0 0 1 2.5 12.5 Z"/><path d="M5 12.5 q2 -3 4 -1.5 q2 -3 4 -.5 q2 -3 4 .5 q1.5 -1 2.5 1.5"/><path d="M14 2 L22 9 M16.5 1.5 L23 7"/>',
    "omelette": '<path d="M2 18 h20"/><path d="M3.5 16 Q12 4 20.5 16 Z"/><path d="M7 13 Q12 9 17 13"/><path d="M10 11 l.5 .5 M13.5 10.5 l.5 .5"/>',
    "spaghetti_bolognese": '<ellipse cx="11" cy="17" rx="9" ry="3.5"/><path d="M5 16 q2 -7 5 -3 q3 4 5 -3 q1 -2 2 1"/><path d="M8 15 q3 -4 6 0"/><path d="M19 2 v7 M17.5 2 v3 a1.5 1.5 0 0 0 3 0 v-3 M19 9 v6"/>',
    "ice_cream": '<path d="M7 11 a5 5 0 0 1 10 0 Z"/><path d="M7.5 11 L12 22 L16.5 11"/><path d="M9.5 14 l4.5 3 M14.5 14 l-4.5 3"/><path d="M12 4 q1 -2 2.5 -1.5"/>',
    "chocolate_cake": '<path d="M3 12 h14 v8 h-14 z"/><path d="M3 12 L9 7 H21 L17 12"/><path d="M17 20 L21 15.5 V7"/><path d="M3 16 h14"/><circle cx="13" cy="4.5" r="1.5"/>',
}

# Extra doodles used to decorate the page
DECORATION_DOODLES = {
    "sparkle": '<path d="M12 3 v5 M12 16 v5 M3 12 h5 M16 12 h5"/>',
    "lightbulb": '<path d="M9 18 h6 M10 21 h4"/><path d="M12 3 a6 6 0 0 0 -3.5 10.9 c.6 .5 1 1.2 1 2.1 h5 c0 -.9 .4 -1.6 1 -2.1 A6 6 0 0 0 12 3 z"/><path d="M4 4 l1.5 1.5 M20 4 l-1.5 1.5 M2.5 11 h2 M19.5 11 h2"/>',
    "plate_question": '<ellipse cx="12" cy="15" rx="10" ry="5"/><ellipse cx="12" cy="15" rx="6" ry="2.6"/><path d="M9.8 5.5 a2.2 2.2 0 1 1 3 2 c-.6 .3 -.8 .7 -.8 1.3 M12 11 v.2"/>',
    "unsure_face": '<circle cx="12" cy="12" r="9"/><path d="M8.5 15.5 q1.7 -1.2 3.5 0 t3.5 0"/><path d="M8.5 9.5 h.1 M15.5 9.5 h.1"/><path d="M18 3.5 q1.5 -1 2.5 .5"/>',
    "cutlery": '<path d="M7 3 v7 M5 3 v4 a2 2 0 0 0 4 0 v-4 M7 10 v11"/><path d="M17 3 a2.5 4 0 1 0 .1 0 M17 11 v10"/>',
}


def doodle_html(name, size=64, color="#2E7D32", tilt=0):
    # Returns one complete <svg> picture as text, ready to show in Streamlit.
    # name  = which doodle, size = width/height in pixels,
    # color = line colour, tilt = rotate a few degrees for a hand-drawn feel
    if name in FOOD_DOODLES:
        shapes = FOOD_DOODLES[name]
    elif name in DECORATION_DOODLES:
        shapes = DECORATION_DOODLES[name]
    else:
        return ""          # unknown name: show nothing instead of crashing

    # Everything on ONE line, because Streamlit's markdown can misread line breaks
    return ('<svg width="' + str(size) + '" height="' + str(size) + '" viewBox="0 0 24 24" '
            'fill="none" stroke="' + color + '" stroke-width="1.5" stroke-linecap="round" '
            'stroke-linejoin="round" style="transform: rotate(' + str(tilt) + 'deg)" '
            'aria-hidden="true">' + shapes + '</svg>')