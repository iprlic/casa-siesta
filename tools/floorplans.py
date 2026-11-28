"""Floor plans for the apartment galleries: docs/img/plans/<lang>/{mar,brisa,sol}.svg.

Run from the repo root: python3 tools/floorplans.py

Walls come from a horizontal cut through the owners' FreeCAD model
(~/Projects/PasmanKuca/FreeCAD/Kuca_Nevidane_v2.FCStd, metres) at 0.6 m (ground floor)
and 3.5 m (upper floor), saved in floorplans-walls.json. The ground floor was corrected
by hand on 2026-11-28 (the wall above Sol's kitchen runs straight through, so the
bathroom is bigger); the model itself still has the old wall. Brisa's back terrace is
the owner's estimate and is not in the model either.
Brisa's bathroom's bottom outer wall is 1.6 cm thick in the model; here it is 30 cm like
the other outer walls. Room areas are net, inside walls.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(os.path.join(ROOT, "tools", "floorplans-walls.json")))

S = 52  # px per metre
SEA, INK, PINE = "#0d4a57", "#16252a", "#3d5a3a"
PAPER = "#ffffff"
ON = "#f2dca8"       # rooms of the apartment shown
OFF = "#eceee8"      # rooms of the other apartment on the same floor
OUT_ON = "#dfe6d3"   # its own terrace or balcony
OUT_OFF = "#f3f4f0"

# Room boxes in model coordinates (x0, y0, x1, y1); the back of the house is at the top.
SOL = [
    ("bedroom", (0.30, 3.93, 3.56, 6.98), 10.2),
    ("bedroom", (3.56, 3.93, 6.25, 6.98), 7.5),
    ("bath", (6.36, 3.93, 8.33, 6.98), 6.0),
    ("living", (0.30, 0.30, 3.56, 3.82), 11.8),
    ("kitchen_dining", (3.56, 0.30, 8.33, 3.82), 15.9),
]
SOL_OUT = [("terrace", (-2.6, 0.0, 0.0, 7.28))]
BRISA = [
    ("living_kitchen", (8.63, 2.93, 11.83, 6.98), 13.0),
    ("bedroom", (8.63, -1.50, 11.83, 2.81), 13.8),
    ("bath", (12.0, 4.46, 13.15, 6.98), 2.7),
]
BRISA_OUT = [("terrace", (8.63, 7.28, 11.83, 10.28))]
MAR = [
    ("bedroom", (0.30, 3.69, 3.75, 6.98), 11.2),
    ("bedroom", (0.30, 0.30, 3.75, 3.58), 11.2),
    ("living_kitchen", (3.79, 0.30, 8.35, 4.73), 20.0),
    ("storage", (3.88, 4.77, 5.34, 6.98), None),
    ("bath", (5.45, 4.77, 8.35, 6.98), 6.3),
]
MAR_OUT = [("roof_terrace", (8.66, -1.8, 13.45, 7.28)), ("balcony", (-1.19, 0.0, 0.0, 7.28))]

L = {
    "en": dict(bedroom="Bedroom", bath="Bathroom", living="Living room", kitchen_dining="Kitchen, dining",
               living_kitchen="Living room, kitchen", storage="Storage", terrace="Terrace", roof_terrace="Roof terrace",
               balcony="Balcony", ground="Ground floor", upper="Upper floor", dec="."),
    "hr": dict(bedroom="Spavaća soba", bath="Kupaonica", living="Dnevni boravak", kitchen_dining="Kuhinja, blagovaonica",
               living_kitchen="Boravak, kuhinja", storage="Ostava", terrace="Terasa", roof_terrace="Krovna terasa",
               balcony="Balkon", ground="Prizemlje", upper="Kat", dec=","),
    "sl": dict(bedroom="Spalnica", bath="Kopalnica", living="Dnevna soba", kitchen_dining="Kuhinja, jedilnica",
               living_kitchen="Dnevna soba, kuhinja", storage="Shramba", terrace="Terasa", roof_terrace="Strešna terasa",
               balcony="Balkon", ground="Pritličje", upper="Nadstropje", dec=","),
    "de": dict(bedroom="Schlafzimmer", bath="Bad", living="Wohnzimmer", kitchen_dining="Küche, Essbereich",
               living_kitchen="Wohnraum, Küche", storage="Abstellraum", terrace="Terrasse", roof_terrace="Dachterrasse",
               balcony="Balkon", ground="Erdgeschoss", upper="Obergeschoss", dec=","),
    "cs": dict(bedroom="Ložnice", bath="Koupelna", living="Obývací pokoj", kitchen_dining="Kuchyně, jídelna",
               living_kitchen="Obývák, kuchyně", storage="Komora", terrace="Terasa", roof_terrace="Střešní terasa",
               balcony="Balkon", ground="Přízemí", upper="Patro", dec=","),
    "it": dict(bedroom="Camera", bath="Bagno", living="Soggiorno", kitchen_dining="Cucina, pranzo",
               living_kitchen="Soggiorno, cucina", storage="Ripostiglio", terrace="Terrazza", roof_terrace="Terrazza sul tetto",
               balcony="Balcone", ground="Piano terra", upper="Piano superiore", dec=","),
    "pl": dict(bedroom="Sypialnia", bath="Łazienka", living="Salon", kitchen_dining="Kuchnia, jadalnia",
               living_kitchen="Salon, kuchnia", storage="Schowek", terrace="Taras", roof_terrace="Taras na dachu",
               balcony="Balkon", ground="Parter", upper="Piętro", dec=","),
}


def label(name, area, b, tx, ty):
    """Room name and area, centred; wrapped at the comma, or turned sideways in narrow rooms."""
    fs = 15
    w, h = (b[2] - b[0]) * S - 12, (b[3] - b[1]) * S - 12
    wide = lambda txt: len(txt) * fs * 0.6
    lines = [name]
    if wide(name) > w and ", " in name:
        a, c = name.split(", ", 1)
        lines = [a + ",", c]
    lines.append(area) if area else None
    cx, cy = tx((b[0] + b[2]) / 2), ty((b[1] + b[3]) / 2)
    rot = max(wide(l) for l in lines) > w and h > w
    top = cy - (len(lines) - 1) * 9 + 5
    o = [f'<g transform="rotate(-90 {cx:.0f} {cy:.0f})">'] if rot else []
    for i, l in enumerate(lines):
        last = area and i == len(lines) - 1
        o.append(f'<text x="{cx:.0f}" y="{top + i * 18:.0f}" text-anchor="middle" font-size="{fs - 2 if last else fs}" '
                 f'font-weight="{400 if last else 700}" fill="{PINE if last else INK}">{l}</text>')
    return o + ["</g>"] if rot else o


def plan(walls, box, shown, other, t, title):
    x0, x1, y0, y1 = box
    W, H = (x1 - x0) * S, (y1 - y0) * S + 40
    tx = lambda x: (x - x0) * S
    ty = lambda y: (y1 - y) * S + 40
    rect = lambda b, fill: (f'<rect x="{tx(b[0]):.1f}" y="{ty(b[3]):.1f}" width="{(b[2]-b[0])*S:.1f}" '
                            f'height="{(b[3]-b[1])*S:.1f}" fill="{fill}"/>')
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{2*W:.0f}" height="{2*H:.0f}" '
         f'font-family="Bricolage Grotesque, Helvetica, Arial, sans-serif">',
         f'<rect width="100%" height="100%" fill="{PAPER}"/>',
         f'<text x="12" y="28" font-size="20" font-weight="700" fill="{SEA}">{title}</text>']
    rooms, outs = shown
    o += [rect(b, OUT_ON) for _, b in outs]
    o += [rect(b, ON) for _, b, _ in rooms]
    if other:
        o += [rect(b, OUT_OFF) for b in other[1]]
        o += [rect(b, OFF) for b in other[2]]
    for face in walls:
        d = " ".join("M " + " L ".join(f"{tx(x):.1f} {ty(y):.1f}" for x, y in w) + " Z" for w in face)
        o.append(f'<path d="{d}" fill="{SEA}" fill-rule="evenodd"/>')
    for key, b, m2 in rooms:
        o += label(t[key], f"{m2:.1f}".replace(".", t["dec"]) + " m²" if m2 else "", b, tx, ty)
    for key, b in outs:
        o.append(f'<text x="{tx((b[0]+b[2])/2):.0f}" y="{ty((b[1]+b[3])/2) + 5:.0f}" text-anchor="middle" '
                 f'font-size="15" font-weight="600" fill="{PINE}">{t[key]}</text>')
    if other:
        name, outs_o, rooms_o = other
        b = max(rooms_o, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))  # name goes in its biggest room
        o.append(f'<text x="{tx((b[0]+b[2])/2):.0f}" y="{ty((b[1]+b[3])/2) + 8:.0f}" text-anchor="middle" '
                 f'font-size="22" font-weight="700" fill="#9aa39c">{name}</text>')
    o.append("</svg>")
    return "\n".join(o)


boxes = lambda r: [b for _, b, *_ in r]
for lang, t in L.items():
    d = os.path.join(ROOT, "docs", "img", "plans", lang)
    os.makedirs(d, exist_ok=True)
    gw, uw = P["ground"]["walls"], P["upper"]["walls"]
    ground = (-2.8, 13.7, -2.0, 10.5)
    out = {
        "sol": plan(gw, ground, (SOL, SOL_OUT), ("Brisa", boxes(BRISA_OUT), boxes(BRISA)), t, f'Sol · {t["ground"]}'),
        "brisa": plan(gw, ground, (BRISA, BRISA_OUT), ("Sol", boxes(SOL_OUT), boxes(SOL)), t, f'Brisa · {t["ground"]}'),
        "mar": plan(uw, (-1.4, 13.7, -2.0, 7.5), (MAR, MAR_OUT), None, t, f'Mar · {t["upper"]}'),
    }
    for name, svg in out.items():
        open(os.path.join(d, f"{name}.svg"), "w").write(svg + "\n")
print("ok")
