"""Batch 29 (TOOLS round 5): 25 pure deterministic tools - home energy (gas, diesel,
water tankers, inverters, cables, lighting), construction (stairs, fence, mortar,
rebar, wallpaper, curtains), kitchen (pizza dough, bulgur, Turkish coffee), electronics
(LED resistor, resistor/capacitor codes, battery packs) and everyday reference
(typing speed, tire codes, lawn seed, plant spacing, zakat al-fitr, phone charging).

Same contract as b25: ValueError on bad input (the brain then takes over), answers
state their assumptions, no network, no model calls. Names cross-checked against the
full registry (chat_actions.TOOLS union quick_answers._TOOLS union API_OPS): none
collide with an existing capability.
"""
from __future__ import annotations

import math
from typing import Any, Callable

from app.answer_tools import _fmt
from app.answer_tools_b9 import _pos


def gas_duration(a: dict[str, Any]) -> str:
    """Days a cooking-gas cylinder lasts."""
    kg = _pos(a.get("kg"), "kg")
    h = _pos(a.get("hours_day"), "hours_day")
    rate = 0.3  # kg per hour, one burner on a medium flame
    total = kg / rate
    return (f"a {_fmt(kg)} kg gas cylinder at {_fmt(h)} h/day (about {_fmt(rate)} kg/h on one medium burner): "
            f"~{_fmt(round(total, 1))} hours of flame, about {_fmt(round(total / h))} days")


def diesel_heat(a: dict[str, Any]) -> str:
    """Days a diesel (mazot) heater's fuel lasts."""
    liters = _pos(a.get("liters"), "liters")
    h = _pos(a.get("hours_day"), "hours_day")
    rate = 0.25  # L per hour, small diesel heater
    total = liters / rate
    return (f"{_fmt(liters)} L of diesel at {_fmt(h)} h/day (about {_fmt(rate)} L/h for a small heater): "
            f"~{_fmt(round(total, 1))} hours, about {_fmt(round(total / h))} days")


def water_tanker(a: dict[str, Any]) -> str:
    """Barrels a water tanker must deliver, with optional cost."""
    liters = _pos(a.get("liters"), "liters")
    barrel = 220  # L, the common tanker barrel
    barrels = math.ceil(liters / barrel)
    out = f"{_fmt(liters)} L is {barrels} tanker barrels (about {barrel} L each)"
    if a.get("price") not in (None, ""):
        p = _pos(a.get("price"), "price")
        out += f"; at {_fmt(p)} per barrel: {_fmt(barrels * p)}"
    return out


def phone_charge(a: dict[str, Any]) -> str:
    """Phone charge time from battery size and charger watts."""
    mah = _pos(a.get("mah"), "mah")
    w = _pos(a.get("watts"), "watts")
    wh = mah * 3.85 / 1000  # 3.85 V nominal Li-ion cell
    hours = wh / (w * 0.8)  # ~80% charging efficiency
    hh, mm = int(hours), round((hours - int(hours)) * 60)
    return (f"a {_fmt(mah)} mAh battery ({_fmt(round(wh, 1))} Wh) on a {_fmt(w)} W charger: "
            f"about {hh}h{mm:02d} (0-100%, ~80% charge efficiency; real time is longer near full)")


def inverter_va(a: dict[str, Any]) -> str:
    """Inverter/UPS size (VA) for a load in watts."""
    w = _pos(a.get("watts"), "watts")
    need = w / 0.8 * 1.25  # power factor 0.8 + 25% headroom
    size = next((s for s in (500, 650, 800, 1000, 1200, 1500, 2000, 3000, 5000) if s >= need), None)
    if size is None:
        raise ValueError("watts above 3200 need more than a 5000 VA unit")
    return (f"for {_fmt(w)} W you need at least {_fmt(round(need))} VA "
            f"(power factor 0.8 plus 25% headroom) - the nearest common size is {size} VA")


_CABLE = ((14, 1.5), (20, 2.5), (25, 4), (32, 6), (45, 10), (60, 16), (80, 25))


def cable_ampacity(a: dict[str, Any]) -> str:
    """Copper wire cross-section for a current."""
    amps = _pos(a.get("amps"), "amps")
    fit = next(((mx, mm) for mx, mm in _CABLE if amps <= mx), None)
    if fit is None:
        raise ValueError("amps above 80 need a thicker cable than this table")
    mx, mm = fit
    return (f"for {_fmt(amps)} A use at least {_fmt(mm)} mm2 copper "
            f"(conservative in-wall rating {_fmt(mx)} A; long runs or conduit need the next size up)")


_LUX = {"living": 150, "bedroom": 120, "kitchen": 300, "office": 400, "bathroom": 200, "hallway": 100}


def lighting_lumens(a: dict[str, Any]) -> str:
    """Lumens and bulb count for a room."""
    area = _pos(a.get("area_m2"), "area_m2")
    kind = str(a.get("kind") or "living").lower()
    if kind not in _LUX:
        raise ValueError("kind must be one of living, bedroom, kitchen, office, bathroom, hallway")
    lumens = area * _LUX[kind]
    bulbs = math.ceil(lumens / 800)
    return (f"a {_fmt(area)} m2 {kind} room needs about {_fmt(round(lumens))} lumens "
            f"({_LUX[kind]} lm/m2) - roughly {bulbs} standard 800 lm LED bulbs")


def wallpaper_rolls(a: dict[str, Any]) -> str:
    """Wallpaper rolls for a wall area."""
    area = _pos(a.get("area_m2"), "area_m2")
    rolls = math.ceil(area * 1.15 / 5.3)
    return (f"for {_fmt(area)} m2 of wall: {rolls} standard rolls "
            f"(one roll covers about 5.3 m2, plus 15% for pattern matching and trimming)")


def curtain_fabric(a: dict[str, Any]) -> str:
    """Curtain fabric length for a window or rail width."""
    width = _pos(a.get("width_m"), "width_m")
    fullness = a.get("fullness")
    f = _pos(fullness, "fullness") if fullness not in (None, "") else 2.0
    meters = width * f + 0.2
    return (f"for a {_fmt(width)} m rail at {_fmt(f)}x fullness: about {_fmt(round(meters, 1))} m of fabric "
            f"(includes 20 cm for hems)")


def stairs_calc(a: dict[str, Any]) -> str:
    """Riser count and height for a floor-to-floor stair."""
    h = _pos(a.get("height_cm"), "height_cm")
    n = max(1, round(h / 17))
    riser = h / n
    note = "" if 16 <= riser <= 18 else " (outside the comfortable 16-18 cm range - adjust the design)"
    return (f"for {_fmt(h)} cm floor to floor: {n} risers of {_fmt(round(riser, 1))} cm{note}; "
            f"{n - 1} treads of about 28 cm (going ~{_fmt(round((n - 1) * 28))} cm)")


def fence_calc(a: dict[str, Any]) -> str:
    """Fence posts for a length and spacing."""
    length = _pos(a.get("length_m"), "length_m")
    spacing = a.get("spacing_m")
    sp = _pos(spacing, "spacing_m") if spacing not in (None, "") else 2.5
    posts = math.floor(length / sp) + 1
    return (f"for {_fmt(length)} m of fence with posts every {_fmt(sp)} m: {posts} posts "
            f"({math.ceil(length / sp)} spans)")


def mortar_calc(a: dict[str, Any]) -> str:
    """Cement and sand for laying a block wall."""
    area = _pos(a.get("area_m2"), "area_m2")
    bags = math.ceil(area * 0.14)
    sand = round(area * 0.021, 2)
    return (f"for {_fmt(area)} m2 of block wall: about {bags} x 50 kg cement bags and {_fmt(sand)} m3 of sand "
            f"(estimate: 0.02 m3 of 1:6 mortar per m2)")


_REBAR = {"slab": 80, "beam": 120, "column": 150}


def rebar_estimate(a: dict[str, Any]) -> str:
    """Rebar kilograms per concrete volume (rule-of-thumb)."""
    m3 = _pos(a.get("m3"), "m3")
    kind = str(a.get("kind") or "slab").lower()
    if kind not in _REBAR:
        raise ValueError("kind must be one of slab, beam, column")
    kg = m3 * _REBAR[kind]
    return (f"for {_fmt(m3)} m3 of {kind} concrete: about {_fmt(round(kg))} kg of rebar "
            f"(rule of thumb {_REBAR[kind]} kg/m3; the engineer's drawings rule)")


def pizza_dough(a: dict[str, Any]) -> str:
    """Dough ingredients for a number of pizzas (60% hydration)."""
    count = int(_pos(a.get("count"), "count"))
    size = a.get("size_cm")
    cm = _pos(size, "size_cm") if size not in (None, "") else 30
    ball = round((cm / 30) ** 2 * 250)
    flour = round(count * ball / 1.63)
    water, salt, yeast = round(flour * 0.6), round(flour * 0.02, 1), round(flour * 0.01, 1)
    return (f"for {count} pizza(s) of {_fmt(cm)} cm ({ball} g balls, 60% hydration): "
            f"{_fmt(flour)} g flour, {_fmt(water)} g water, {_fmt(salt)} g salt, {_fmt(yeast)} g yeast")


def bulgur_water(a: dict[str, Any]) -> str:
    """Water for cooking bulgur."""
    grams = _pos(a.get("grams"), "grams")
    kind = str(a.get("kind") or "coarse").lower()
    if kind not in ("coarse", "fine"):
        raise ValueError("kind must be coarse or fine")
    ratio = 2.0 if kind == "coarse" else 1.5
    return (f"for {_fmt(grams)} g of {kind} bulgur: {_fmt(round(grams * ratio))} ml water "
            f"(1:{_fmt(ratio)}) and about {_fmt(round(grams / 100, 1))} tsp salt")


_SWEET = {"sada": 0, "medium": 1, "sweet": 2}


def coffee_turkish(a: dict[str, Any]) -> str:
    """Turkish coffee for a number of cups."""
    cups = int(_pos(a.get("cups"), "cups"))
    kind = str(a.get("sweetness") or "sada").lower()
    if kind not in _SWEET:
        raise ValueError("sweetness must be one of sada, medium, sweet")
    return (f"for {cups} cup(s) of Turkish coffee ({kind}): {_fmt(cups * 75)} ml water, "
            f"{_fmt(cups * 7)} g coffee (1 heaped tsp per cup)" +
            (f", {cups * _SWEET[kind]} tsp sugar" if _SWEET[kind] else ", no sugar"))


def typing_wpm(a: dict[str, Any]) -> str:
    """Typing speed in words per minute."""
    chars = _pos(a.get("chars"), "chars")
    minutes = _pos(a.get("minutes"), "minutes")
    wpm = chars / 5 / minutes
    return (f"{_fmt(chars)} chars in {_fmt(minutes)} min is about {_fmt(round(wpm))} WPM "
            f"(a word counts as 5 chars)")


_TIRE_RE = __import__("re").compile(r"^(\d{3})/(\d{2})[rR](\d{2})$")


def tire_decode(a: dict[str, Any]) -> str:
    """Decode a tire size like 205/55R16."""
    m = _TIRE_RE.match(str(a.get("code") or "").strip())
    if not m:
        raise ValueError("use a tire code like 205/55R16")
    width, ratio, rim = int(m.group(1)), int(m.group(2)), int(m.group(3))
    sidewall = width * ratio / 100
    diameter = rim * 25.4 + 2 * sidewall
    return (f"{m.group(0).upper()}: width {width} mm, sidewall {_fmt(round(sidewall, 1))} mm, "
            f"rim {rim} in, total diameter about {_fmt(round(diameter))} mm")


_E12 = (10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82)


def _e12(r: float) -> float:
    """Next standard E12 value at or above r."""
    exp = math.floor(math.log10(r))
    base = r / 10 ** exp * 10  # normalize into [10, 100), the _E12 decade
    pick = next((b for b in _E12 if b >= base), None)
    return pick * 10 ** (exp - 1) if pick else 10 * 10 ** exp


def led_resistor(a: dict[str, Any]) -> str:
    """Series resistor for an LED."""
    vs = _pos(a.get("supply_v"), "supply_v")
    vf = a.get("led_v")
    vf = _pos(vf, "led_v") if vf not in (None, "") else 2.0
    ma = a.get("ma")
    ma = _pos(ma, "ma") if ma not in (None, "") else 20
    if vs <= vf:
        raise ValueError("supply_v must be above the LED forward voltage")
    r = (vs - vf) / (ma / 1000)
    pick = _e12(r)
    watts = (ma / 1000) ** 2 * pick
    return (f"LED ({_fmt(vf)} V, {_fmt(ma)} mA) on {_fmt(vs)} V: resistor >= {_fmt(round(r))} ohm, "
            f"nearest E12 is {_fmt(pick)} ohm ({_fmt(round(watts, 3))} W dissipated - a 0.25 W part is fine)"
            if watts <= 0.25 else
            f"LED ({_fmt(vf)} V, {_fmt(ma)} mA) on {_fmt(vs)} V: resistor >= {_fmt(round(r))} ohm, "
            f"nearest E12 is {_fmt(pick)} ohm ({_fmt(round(watts, 2))} W - use at least a 0.5 W part)")


def capacitor_code(a: dict[str, Any]) -> str:
    """Decode a 3-digit ceramic capacitor code like 104."""
    code = str(a.get("code") or "").strip()
    if not (len(code) == 3 and code[:2].isdigit() and code[2].isdigit()):
        raise ValueError("use a 3-digit code like 104")
    pf = int(code[:2]) * 10 ** int(code[2])
    if pf >= 1_000_000:
        val = f"{_fmt(round(pf / 1_000_000, 3))} uF"
    elif pf >= 1000:
        val = f"{_fmt(round(pf / 1000, 3))} nF"
    else:
        val = f"{pf} pF"
    return f"capacitor code {code}: {val}"


_RC_D = {"black": 0, "brown": 1, "red": 2, "orange": 3, "yellow": 4, "green": 5, "blue": 6, "violet": 7, "grey": 8, "gray": 8, "white": 9}
_RC_M = {"black": 1, "brown": 10, "red": 100, "orange": 1000, "yellow": 10000, "green": 100000, "blue": 1000000, "gold": 0.1, "silver": 0.01}
_RC_T = {"brown": "1%", "red": "2%", "gold": "5%", "silver": "10%"}


def resistor_decode(a: dict[str, Any]) -> str:
    """Decode 4-band resistor colors like 'brown black red gold'."""
    bands = str(a.get("bands") or "").lower().split()
    if len(bands) != 4:
        raise ValueError("give 4 band colors like brown black red gold")
    if bands[0] not in _RC_D or bands[1] not in _RC_D or bands[2] not in _RC_M or bands[3] not in _RC_T:
        raise ValueError("unknown band color; digits black-white, multiplier black-blue/gold/silver, tolerance brown/red/gold/silver")
    ohms = (_RC_D[bands[0]] * 10 + _RC_D[bands[1]]) * _RC_M[bands[2]]
    if ohms >= 1_000_000:
        val = f"{_fmt(round(ohms / 1_000_000, 3))} Mohm"
    elif ohms >= 1000:
        val = f"{_fmt(round(ohms / 1000, 3))} kohm"
    else:
        val = f"{_fmt(round(ohms, 2))} ohm"
    return f"{' '.join(bands)} = {val} +/-{_RC_T[bands[3]]}"


def battery_pack(a: dict[str, Any]) -> str:
    """Pack voltage and capacity from cells in series and parallel."""
    v = _pos(a.get("cell_v"), "cell_v")
    mah = _pos(a.get("cell_mah"), "cell_mah")
    s = int(_pos(a.get("series"), "series"))
    p = int(_pos(a.get("parallel"), "parallel"))
    pv, pmah = v * s, mah * p
    wh = pv * pmah / 1000
    return (f"{s}S{p}P of {_fmt(v)} V {_fmt(mah)} mAh cells: {_fmt(round(pv, 1))} V, "
            f"{_fmt(pmah)} mAh ({_fmt(round(wh, 1))} Wh)")


def lawn_seed(a: dict[str, Any]) -> str:
    """Grass seed for a new lawn."""
    area = _pos(a.get("area_m2"), "area_m2")
    kg = area * 35 / 1000
    return (f"for {_fmt(area)} m2 of new lawn: about {_fmt(round(kg, 1))} kg of seed "
            f"(35 g/m2; overseeding an old lawn needs about half)")


def plant_spacing(a: dict[str, Any]) -> str:
    """Plant count for an area and spacing."""
    area = _pos(a.get("area_m2"), "area_m2")
    spacing = _pos(a.get("spacing_cm"), "spacing_cm")
    per = (spacing / 100) ** 2
    return (f"at {_fmt(spacing)} cm spacing ({_fmt(round(per, 2))} m2 per plant): "
            f"{math.floor(area / per)} plants fit in {_fmt(area)} m2")


def zakat_fitr(a: dict[str, Any]) -> str:
    """Zakat al-fitr for a household."""
    persons = int(_pos(a.get("persons"), "persons"))
    kg = 3  # about one saa of staple food per person
    total = persons * kg
    out = f"zakat al-fitr for {persons} person(s): about {total} kg of staple food (about {kg} kg per person)"
    if a.get("price_per_kg") not in (None, ""):
        p = _pos(a.get("price_per_kg"), "price_per_kg")
        out += f"; at {_fmt(p)} per kg: {_fmt(total * p)}"
    return out


TOOLS: dict[str, tuple[str, Callable[[dict[str, Any]], str]]] = {
    "gas.duration": ('{"kg": n, "hours_day": n}  (days a cooking-gas cylinder lasts)', gas_duration),
    "diesel.heat": ('{"liters": n, "hours_day": n}  (days diesel-heater fuel lasts)', diesel_heat),
    "water.tanker": ('{"liters": n, "price": optional per barrel}  (tanker barrels and cost)', water_tanker),
    "phone.charge": ('{"mah": n, "watts": n}  (phone charge time)', phone_charge),
    "inverter.va": ('{"watts": n}  (inverter/UPS VA size)', inverter_va),
    "cable.ampacity": ('{"amps": n}  (copper wire mm2)', cable_ampacity),
    "lighting.lumens": ('{"area_m2": n, "kind": living|bedroom|kitchen|office|bathroom|hallway}  (lumens and bulbs)', lighting_lumens),
    "wallpaper.rolls": ('{"area_m2": n}  (wallpaper rolls)', wallpaper_rolls),
    "curtain.fabric": ('{"width_m": n, "fullness": optional n default 2}  (curtain fabric meters)', curtain_fabric),
    "stairs.calc": ('{"height_cm": n}  (stair risers and treads)', stairs_calc),
    "fence.calc": ('{"length_m": n, "spacing_m": optional n default 2.5}  (fence posts)', fence_calc),
    "mortar.calc": ('{"area_m2": n}  (cement and sand for block walls)', mortar_calc),
    "rebar.estimate": ('{"m3": n, "kind": slab|beam|column}  (rebar kg estimate)', rebar_estimate),
    "pizza.dough": ('{"count": n, "size_cm": optional n default 30}  (pizza dough ingredients)', pizza_dough),
    "bulgur.water": ('{"grams": n, "kind": coarse|fine}  (water for bulgur)', bulgur_water),
    "coffee.turkish": ('{"cups": n, "sweetness": sada|medium|sweet}  (Turkish coffee amounts)', coffee_turkish),
    "typing.wpm": ('{"chars": n, "minutes": n}  (typing speed)', typing_wpm),
    "tire.decode": ('{"code": like 205/55R16}  (tire size decoded)', tire_decode),
    "led.resistor": ('{"supply_v": n, "led_v": optional n, "ma": optional n}  (LED series resistor)', led_resistor),
    "capacitor.code": ('{"code": 3 digits}  (capacitor code decoded)', capacitor_code),
    "resistor.decode": ('{"bands": 4 colors}  (resistor color bands decoded)', resistor_decode),
    "battery.pack": ('{"cell_v": n, "cell_mah": n, "series": n, "parallel": n}  (battery pack specs)', battery_pack),
    "lawn.seed": ('{"area_m2": n}  (grass seed kg)', lawn_seed),
    "plant.spacing": ('{"area_m2": n, "spacing_cm": n}  (plant count)', plant_spacing),
    "zakat.fitr": ('{"persons": n, "price_per_kg": optional n}  (zakat al-fitr amount)', zakat_fitr),
}
