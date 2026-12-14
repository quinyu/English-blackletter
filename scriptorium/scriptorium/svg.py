from __future__ import annotations
from html import escape


def to_svg(shapes: list[dict], width: float, height: float, labels: list[tuple[float, float, str]] = (),
           ink: str = "#1a1410", paper: str = "#f6f1e6") -> str:
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
           f'width="{width}" height="{height}">',
           f'<rect width="100%" height="100%" fill="{paper}"/>', f'<g fill="{ink}" stroke="none">']
    # One path for all swept hulls: a single nonzero fill rasterizes as one coverage mask,
    # so adjacent hulls don't leave anti-aliasing seams.
    d = []
    for sh in shapes:
        if sh["type"] == "polygon" and len(sh["points"]) >= 3:
            (x0, y0), *rest = sh["points"]
            d.append(f"M{x0:.2f} {y0:.2f}" + "".join(f"L{x:.2f} {y:.2f}" for x, y in rest) + "Z")
    if d:
        out.append(f'<path fill-rule="nonzero" d="{"".join(d)}"/>')
    out.append(f'</g><g stroke="{ink}" stroke-linecap="round" fill="none">')
    for sh in shapes:
        if sh["type"] == "line":
            (x0, y0), (x1, y1) = sh["a"], sh["b"]
            out.append(f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" '
                       f'stroke-width="{sh["width"]:.2f}" stroke-opacity="{sh["opacity"]:.2f}"/>')
    out.append('</g><g font-family="Georgia, serif" font-size="13" fill="#6b5d4f">')
    for x, y, text in labels:
        out.append(f'<text x="{x}" y="{y}">{escape(text)}</text>')
    out.append("</g></svg>")
    return "\n".join(out)
