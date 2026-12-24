def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ---------- cairo helpers
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def font(c, name, size): c.select_font_face(name); c.set_font_size(size)
def tw(c, s): return c.text_extents(s)[4]
def text(c, s, x, y, col=(1, 1, 1), a=1., align='l', stroke=0):
    w = tw(c, s); x -= w / 2 if align == 'c' else w if align == 'r' else 0
    if stroke:
        c.move_to(x, y); c.text_path(s); c.set_source_rgba(0, 0, 0, .85 * a); c.set_line_width(stroke); c.set_line_join(C.LINE_JOIN_ROUND); c.stroke()
    c.move_to(x, y); c.set_source_rgba(*col, a); c.show_text(s); c.new_path()
class pop:
    """scale about a point with a little overshoot, and fade"""
    def __init__(s, c, x, y, k): s.c, s.x, s.y, s.k = c, x, y, max(k, .001)
    def __enter__(s): s.c.save(); s.c.translate(s.x, s.y); s.c.scale(s.k, s.k); s.c.translate(-s.x, -s.y)
    def __exit__(s, *a): s.c.restore()

def card(c, x, y, w, h, r=30, col=(1, 1, 1), a=1.):
    rr(c, x + 6, y + 10, w, h, r); c.set_source_rgba(0, 0, 0, .28 * a); c.fill()
    rr(c, x, y, w, h, r); c.set_source_rgba(*col, a); c.fill()
def pill(c, s, y, col, fg, k, size=46, cx=W / 2):
    font(c, 'Inter Bold', size); w = tw(c, s) + 70
    with pop(c, cx, y, k):
        rr(c, cx - w / 2, y - 44, w, 88, 44); c.set_source_rgb(*col); c.fill(); text(c, s, cx, y + size * .35, fg, 1, 'c')

