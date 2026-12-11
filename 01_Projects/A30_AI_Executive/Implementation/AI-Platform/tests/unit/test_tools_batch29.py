"""Batch 29 (TOOLS round 5): 25 pure deterministic tools + api-ops catalog compaction.
One answer pin + route pin per tool (EN and AR), ValueError -> None handoff pins.
Names cross-checked against the full registry (226 tools after this batch) - zero collisions.
"""
import re
import sys
import unittest

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
for _pkg in ("apps/api", "apps/worker", "packages/domain", "packages/contracts", "packages/policies", "packages/providers"):
    _p = str(ROOT_DIR / _pkg)
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app import quick_answers as q  # noqa: E402
from app.answer_tools_b29 import TOOLS as answer_tools_b29_TOOLS  # noqa: E402


class TestBatch29Tools(unittest.TestCase):
    def test_gas_duration(self):
        self.assertEqual(q.answer("gas 10 kg 2 h a day"),
                         "a 10 kg gas cylinder at 2 h/day (about 0.3 kg/h on one medium burner): ~33.3 hours of flame, about 17 days")
        self.assertEqual(q.route("غاز 10 كيلو 2 ساعه باليوم"), ("gas.duration", {"kg": "10", "hours_day": "2"}))
        self.assertIsNone(q.answer("gas 10 kg 0 h a day"))

    def test_diesel_heat(self):
        self.assertEqual(q.answer("diesel 20 l 6 h a day"),
                         "20 L of diesel at 6 h/day (about 0.25 L/h for a small heater): ~80 hours, about 13 days")
        self.assertEqual(q.route("مازوت 20 ليتر 6 ساعه باليوم"), ("diesel.heat", {"liters": "20", "hours_day": "6"}))

    def test_water_tanker(self):
        self.assertEqual(q.answer("water tanker 1000 l at 50"),
                         "1000 L is 5 tanker barrels (about 220 L each); at 50 per barrel: 250")
        self.assertEqual(q.route("صهريج مي 1000 ليتر بـ 50"), ("water.tanker", {"liters": "1000", "price": "50"}))

    def test_phone_charge(self):
        self.assertEqual(q.answer("charge phone 5000 mah at 25 w"),
                         "a 5000 mAh battery (19.2 Wh) on a 25 W charger: about 0h58 (0-100%, ~80% charge efficiency; real time is longer near full)")
        self.assertEqual(q.route("شحن موبايل 5000 ملي امبير بشاحن 25 واط"), ("phone.charge", {"mah": "5000", "watts": "25"}))

    def test_inverter_va(self):
        self.assertEqual(q.answer("inverter for 800 w"),
                         "for 800 W you need at least 1250 VA (power factor 0.8 plus 25% headroom) - the nearest common size is 1500 VA")
        self.assertEqual(q.route("انفرتر لـ 800 واط"), ("inverter.va", {"watts": "800"}))
        self.assertIsNone(q.answer("inverter for 9000 w"))

    def test_cable_ampacity(self):
        self.assertEqual(q.answer("cable for 18 a"),
                         "for 18 A use at least 2.5 mm2 copper (conservative in-wall rating 20 A; long runs or conduit need the next size up)")
        self.assertEqual(q.route("سلك لـ 18 امبير"), ("cable.ampacity", {"amps": "18"}))
        self.assertIsNone(q.answer("cable for 200 a"))

    def test_lighting_lumens(self):
        self.assertEqual(q.answer("lighting for 20 m2 kitchen"),
                         "a 20 m2 kitchen room needs about 6000 lumens (300 lm/m2) - roughly 8 standard 800 lm LED bulbs")
        self.assertEqual(q.route("اضاءه لغرفه 20 متر مطبخ"), ("lighting.lumens", {"area_m2": "20", "kind": "kitchen"}))
        self.assertIsNone(q.answer("lighting for 20 m2 garage"))

    def test_wallpaper_rolls(self):
        self.assertEqual(q.answer("wallpaper for 30 m2"),
                         "for 30 m2 of wall: 7 standard rolls (one roll covers about 5.3 m2, plus 15% for pattern matching and trimming)")
        self.assertEqual(q.route("ورق جدران لـ 30 متر"), ("wallpaper.rolls", {"area_m2": "30"}))

    def test_curtain_fabric(self):
        self.assertEqual(q.answer("curtains for 3 m"),
                         "for a 3 m rail at 2x fullness: about 6.2 m of fabric (includes 20 cm for hems)")
        self.assertEqual(q.route("ستاير لعرض 3 متر"), ("curtain.fabric", {"width_m": "3"}))

    def test_stairs_calc(self):
        self.assertEqual(q.answer("stairs for 280 cm"),
                         "for 280 cm floor to floor: 16 risers of 17.5 cm; 15 treads of about 28 cm (going ~420 cm)")
        self.assertEqual(q.route("درج لارتفاع 280 سم"), ("stairs.calc", {"height_cm": "280"}))

    def test_fence_calc(self):
        self.assertEqual(q.answer("fence 20 m"), "for 20 m of fence with posts every 2.5 m: 9 posts (8 spans)")
        self.assertEqual(q.route("سور 20 متر"), ("fence.calc", {"length_m": "20"}))
        self.assertIn("7 posts", q.answer("fence 20 m spacing 3 m"))

    def test_mortar_calc(self):
        self.assertEqual(q.answer("mortar for 40 m2"),
                         "for 40 m2 of block wall: about 6 x 50 kg cement bags and 0.84 m3 of sand (estimate: 0.02 m3 of 1:6 mortar per m2)")
        self.assertEqual(q.route("مونه لجدار 40 متر"), ("mortar.calc", {"area_m2": "40"}))

    def test_rebar_estimate(self):
        self.assertEqual(q.answer("rebar for 5 m3 beam"),
                         "for 5 m3 of beam concrete: about 600 kg of rebar (rule of thumb 120 kg/m3; the engineer's drawings rule)")
        self.assertEqual(q.route("حديد لـ 5 متر مكعب بلاطه"), ("rebar.estimate", {"m3": "5", "kind": "slab"}))
        self.assertIsNone(q.answer("rebar for 5 m3 dome"))

    def test_pizza_dough(self):
        self.assertEqual(q.answer("pizza dough 4"),
                         "for 4 pizza(s) of 30 cm (250 g balls, 60% hydration): 613 g flour, 368 g water, 12.3 g salt, 6.1 g yeast")
        self.assertEqual(q.route("عجينه بيتزا 4"), ("pizza.dough", {"count": "4"}))
        self.assertIn("35 cm", q.answer("pizza dough 4 35 cm"))

    def test_bulgur_water(self):
        self.assertEqual(q.answer("bulgur 200 g fine"),
                         "for 200 g of fine bulgur: 300 ml water (1:1.5) and about 2 tsp salt")
        self.assertEqual(q.route("برغل 200 غرام ناعم"), ("bulgur.water", {"grams": "200", "kind": "fine"}))
        self.assertIn("400 ml", q.answer("bulgur 200 g coarse"))

    def test_coffee_turkish(self):
        self.assertEqual(q.answer("turkish coffee 3 cups medium"),
                         "for 3 cup(s) of Turkish coffee (medium): 225 ml water, 21 g coffee (1 heaped tsp per cup), 3 tsp sugar")
        self.assertEqual(q.route("قهوه تركيه 3 فناجين وسط"), ("coffee.turkish", {"cups": "3", "sweetness": "medium"}))
        self.assertIn("no sugar", q.answer("turkish coffee 2 cups sada"))

    def test_typing_wpm(self):
        self.assertEqual(q.answer("typing 1500 chars in 5 min"),
                         "1500 chars in 5 min is about 60 WPM (a word counts as 5 chars)")
        self.assertEqual(q.route("كتابه 1500 حرف بـ 5 دقيقه"), ("typing.wpm", {"chars": "1500", "minutes": "5"}))

    def test_tire_decode(self):
        self.assertEqual(q.answer("tire 205/55r16"),
                         "205/55R16: width 205 mm, sidewall 112.8 mm, rim 16 in, total diameter about 632 mm")
        self.assertEqual(q.route("عجله 205/55r16"), ("tire.decode", {"code": "205/55r16"}))
        self.assertIsNone(q.answer("tire 205-55-16"))

    def test_led_resistor(self):
        self.assertEqual(q.answer("led on 5 v"),
                         "LED (2 V, 20 mA) on 5 V: resistor >= 150 ohm, nearest E12 is 150 ohm (0.06 W dissipated - a 0.25 W part is fine)")
        self.assertIn("560 ohm", q.answer("led on 12 v"))
        self.assertEqual(q.route("ليد على 12 فولت"), ("led.resistor", {"supply_v": "12"}))
        self.assertIsNone(q.answer("led on 2 v led 3.2 v 20 ma"))

    def test_capacitor_code(self):
        self.assertEqual(q.answer("capacitor 104"), "capacitor code 104: 100 nF")
        self.assertEqual(q.route("مكثف 104"), ("capacitor.code", {"code": "104"}))
        self.assertIsNone(q.answer("capacitor 10"))

    def test_resistor_decode(self):
        self.assertEqual(q.answer("resistor brown black red gold"), "brown black red gold = 1 kohm +/-5%")
        self.assertEqual(q.answer("resistor yellow violet red gold"), "yellow violet red gold = 4.7 kohm +/-5%")
        self.assertIsNone(q.answer("resistor brown black pink gold"))

    def test_battery_pack(self):
        self.assertEqual(q.answer("battery pack 3.7 v 3000 mah 4s2p"),
                         "4S2P of 3.7 V 3000 mAh cells: 14.8 V, 6000 mAh (88.8 Wh)")
        self.assertEqual(q.route("بطاريات 3.7 فولت 3000 ملي امبير 4 تسلسل 2 توازي"),
                         ("battery.pack", {"cell_v": "3.7", "cell_mah": "3000", "series": "4", "parallel": "2"}))

    def test_lawn_seed(self):
        self.assertEqual(q.answer("lawn seed 50 m2"),
                         "for 50 m2 of new lawn: about 1.8 kg of seed (35 g/m2; overseeding an old lawn needs about half)")
        self.assertEqual(q.route("بذور عشب لـ 50 متر"), ("lawn.seed", {"area_m2": "50"}))

    def test_plant_spacing(self):
        self.assertEqual(q.answer("plants 20 m2 spacing 30 cm"),
                         "at 30 cm spacing (0.09 m2 per plant): 222 plants fit in 20 m2")
        self.assertEqual(q.route("زراعه 20 متر بمسافه 30 سم"), ("plant.spacing", {"area_m2": "20", "spacing_cm": "30"}))

    def test_zakat_fitr(self):
        self.assertEqual(q.answer("zakat fitr 5 at 10000"),
                         "zakat al-fitr for 5 person(s): about 15 kg of staple food (about 3 kg per person); at 10000 per kg: 150000")
        self.assertEqual(q.route("زكاه الفطر لـ 5 بسعر 10000"), ("zakat.fitr", {"persons": "5", "price_per_kg": "10000"}))
        self.assertNotIn("150000", q.answer("zakat fitr 5"))


class TestBatch29Registry(unittest.TestCase):
    def test_all_registered(self):
        for name in answer_tools_b29_TOOLS:
            self.assertIn(name, q._TOOLS, name)

    def test_no_name_collisions(self):
        from app import chat_actions
        self.assertEqual(len(chat_actions.TOOLS), 226)

    def test_family_purposes_exist(self):
        from app import brain_catalog, chat_actions
        for name in answer_tools_b29_TOOLS:
            fam = brain_catalog.family_of(name)
            self.assertIn(fam, brain_catalog.FAMILY_PURPOSE, fam)
            self.assertTrue(brain_catalog.FAMILY_PURPOSE[fam].strip())
        live = {brain_catalog.family_of(t) for t in chat_actions.TOOLS if t != "api"}
        live |= {op.split(".")[0] for op in chat_actions.API_OPS}
        live.add("api")
        dead = set(brain_catalog.FAMILY_PURPOSE) - live
        self.assertEqual(dead, set(), f"dead families: {dead}")

    def test_ops_prefix_compaction(self):
        # batch 29: api ops drop the repeated family prefix and the JSON braces/quotes.
        from app import chat_actions
        slim = chat_actions.TOOLS_PROMPT
        self.assertIn("contacts: ", slim)
        self.assertNotIn("contacts.list = ", slim)
        # simple arg lists are dequoted; complex hints (colon/pipe content) keep braces intact.
        self.assertIn("create = body name(required),email,phone,notes", slim)
        self.assertIn('decide = path approval_id body {"decision": "approve"|"reject","reason"}', slim)
        for op in chat_actions.API_OPS:
            fam, rest = op.split(".", 1)
            self.assertRegex(slim, r"(?s)" + re.escape(fam) + r": [^;]*\b" + re.escape(rest) + r" = ", op)

    def test_prompt_size(self):
        from app import brain, chat_actions, phone_nl
        self.assertLess(len(chat_actions.TOOLS_PROMPT), 11500)
        # 19938 measured on b29 with 226 tools; the budget is 20000.
        self.assertLess(len(phone_nl._SYSTEM + brain.now_line()), 20000)


if __name__ == "__main__":
    unittest.main()
