import turtle as t
from math import ceil
from svgpathtools import svg2paths2
import numpy as np

# --- Đọc SVG ---
def read_svg(path="input.svg", seg_unit=8):
    paths, attrs, svg_attr = svg2paths2(path)
    svg_size = (float(svg_attr['width'].replace('px','')),
                float(svg_attr['height'].replace('px','')) )
    viewbox = [float(f) for f in svg_attr['viewBox'].split(' ')]
    polys = []
    for path in paths:
        poly = []
        for subpaths in path.continuous_subpaths():
            points = []
            for seg in subpaths:
                interp_num = max(2, ceil(seg.length()/seg_unit))
                points.append(seg.point(np.arange(interp_num)/interp_num))
            points = np.concatenate(points)
            points = np.append(points, points[0])
            poly.append(points)
        polys.append([[(p.real, p.imag) for p in pl] for pl in poly])
    return polys, attrs, svg_size, viewbox

# --- Fix màu ---
def fix_color(c):
    if c is None or str(c).lower() == 'none' or str(c).strip() == '':
        return '#000000'
    return c

def head_to(t, x, y, draw=True):
    wasdown = t.isdown()
    t.pen(pendown=draw)
    t.goto(x, y)
    t.pen(pendown=wasdown)

def draw_polygon(t, poly, fill='black', stroke='black', update_every=50):
    fill = fix_color(fill)
    stroke = fix_color(stroke)
    t.color(stroke, fill)
    if fill != 'none':
        t.begin_fill()
    count = 0
    head_to(t, poly[0][0], -poly[0][1], draw=False)
    for p in poly[1:]:
        head_to(t, p[0], -p[1])
        count += 1
        if count % update_every == 0:
            t.update()
    if fill != 'none':
        t.end_fill()

def draw_multipolygon(t, mpoly, fill='black', stroke='black', update_every=50):
    for poly in mpoly:
        draw_polygon(t, poly, fill, stroke, update_every)

# --- Vẽ SVG ---
def draw_svg(polys, attrs, update_every=50):
    t.clear()
    for poly, attr in zip(polys, attrs):
        if 'style' in attr.keys():
            attr.update({s.split(':')[0]: s.split(':')[1] for s in attr['style'].split(';') if ':' in s})
        if 'stroke' not in attr.keys():
            attr['stroke'] = attr.get('fill', '#000000')
        draw_multipolygon(t, poly, fill=attr.get('fill', '#000000'),
                          stroke=attr.get('stroke', '#000000'),
                          update_every=update_every)
    t.update()

# --- Main ---
def main():
    seg_unit = 10
    update_every = 50

    polys, attrs, svg_size, viewbox = read_svg(seg_unit=seg_unit)

    # --- Window full màn hình ---
    window = t.Screen()
    window.title("SVG Viewer")
    window.setup(width=0.3, height=0.8 )      # cửa sổ full màn hình
    # canvas lớn để vẽ mượt
    screen_w = window.window_width()
    screen_h = window.window_height()
    window.screensize(screen_w, screen_h)

    # Tâm và kích thước viewbox
    cx = (viewbox[0] + viewbox[2]) / 2
    cy = (viewbox[1] + viewbox[3]) / 2
    width = viewbox[2] - viewbox[0]
    height = viewbox[3] - viewbox[1]

    # Thêm padding 10%
    padding = 0.1
    half_w = width/2 * (1 + padding)
    half_h = height/2 * (1 + padding)

    # Căn chỉnh cửa sổ thế giới
    t.reset()
    t.speed(0)
    t.mode('world')
    t.tracer(0,0)
    t.setworldcoordinates(cx - half_w, -(cy + half_h),
                          cx + half_w, -(cy - half_h))

    # Vẽ SVG
    draw_svg(polys, attrs, update_every)

    t.done()

if __name__ == "__main__":
    main()
