"""Creates a MADE-UP sample catalogue so the project runs on day one: data/taxonomy.json, products.csv, reviews.csv
and eval/needs_labelled.csv. Replace it with real data later (see README, step 5)."""
import csv
import datetime
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rnd = random.Random(42)
POS = {"durability": ["Very sturdy, still working after months.", "Built to last and feels solid."],
       "comfort": ["Really comfortable even after hours.", "The support is great and I feel no pain."],
       "battery": ["Battery lasts all day.", "Charges fast and holds a lot of power."],
       "value": ["Great value for the price.", "Worth every dirham."],
       "ease": ["Easy to set up in minutes.", "Simple to use right away."],
       "build": ["Light and easy to carry.", "Compact size, fits in my bag."]}
NEG = {"durability": ["It broke after a few weeks.", "Feels flimsy and cheap, started to fray."],
       "comfort": ["Not comfortable after an hour.", "The cushion is hard and my back still hurts."],
       "battery": ["Battery drains too fast.", "Takes forever to charge."],
       "value": ["Too expensive for what you get.", "Not worth the price."],
       "ease": ["Hard to assemble, the instructions are confusing.", "Setup was a hassle."],
       "build": ["Heavy and bulky to carry.", "Too big for my bag."]}
# type: (aliases, problems, aspects, [(name, price_aed, quality 0-1)])
T = {
 "braided charging cable": (["reinforced cable", "nylon cable"], ["my phone cable keeps breaking", "charging wire frays where it bends", "cable stopped working"], ["durability", "ease"], [("TuffLink Braided Cable 2m", 35, .85), ("NyloCharge Braid 1m", 28, .75), ("ArmorWire Heavy Cable", 49, .9)]),
 "cable protector": (["spring protector", "cable guard"], ["wire cracks near the plug", "protect my cable from bending"], ["durability", "ease"], [("SpringGuard 6-pack", 12, .7), ("FlexSleeve Set", 9, .55), ("BendSafe Protectors", 15, .65)]),
 "ergonomic chair": (["office chair", "lumbar support chair"], ["my back hurts when I sit at my desk", "sitting all day causes pain", "bad posture while working"], ["comfort", "ease", "durability"], [("ErgoPro 400", 650, .85), ("DeskComfort Mesh", 480, .7), ("PostureMax Plus", 890, .9)]),
 "lumbar cushion": (["back support pillow"], ["lower back aches in my chair", "need support for my back"], ["comfort", "value"], [("LumbarLux Foam", 75, .75), ("BackBuddy Mesh", 55, .6), ("CloudSpine Pillow", 95, .8)]),
 "footrest": (["under desk foot stool"], ["my feet dangle under the desk", "legs get tired while sitting"], ["comfort", "build"], [("FootNest Adjustable", 70, .7), ("LegRest Pro", 90, .8), ("SimpleStep Footrest", 45, .55)]),
 "power bank": (["portable charger", "external battery"], ["my phone battery dies by evening", "phone runs out of charge when I travel"], ["battery", "build", "durability"], [("PowerPulse 10000", 90, .8), ("VoltGo 20000", 140, .85), ("SlimCharge 5000", 60, .65)]),
 "phone battery case": (["charging case"], ["I want my phone to last all day without carrying a charger"], ["battery", "build"], [("JuiceShell Case", 150, .65), ("PowerSkin Case", 180, .75), ("BatteryHug Case", 120, .55)]),
 "desk lamp": (["led lamp", "study light"], ["my eyes hurt when studying at night", "the room is too dark to read", "glare on my screen"], ["comfort", "ease", "value"], [("BrightStudy LED", 85, .8), ("EyeCare Lamp", 120, .85), ("BasicDesk Light", 40, .55)]),
 "noise cancelling headphones": (["anc headphones"], ["noisy dorm makes it hard to focus", "cannot concentrate with background noise"], ["comfort", "battery", "durability"], [("QuietZone ANC", 450, .85), ("FocusPods Over-Ear", 320, .7), ("SilentMax Pro", 780, .9)]),
 "laptop stand": (["notebook riser"], ["my neck hurts looking down at my laptop", "laptop gets hot on my lap"], ["build", "ease", "durability"], [("RiserLite Aluminium", 110, .8), ("FoldStand Portable", 80, .7), ("HeightPro Stand", 150, .85)]),
 "insulated water bottle": (["thermos bottle"], ["my drink gets warm in the heat", "water is not cold by afternoon"], ["durability", "value"], [("ColdKeep 750ml", 65, .8), ("ThermoSip 500ml", 45, .65), ("IceVault 1L", 95, .85)]),
 "school backpack": (["ergonomic backpack"], ["my child's school bag hurts their shoulders", "heavy bag causes back pain", "need a bag to carry a laptop around campus"], ["comfort", "build", "durability"], [("SpineSafe Backpack", 160, .8), ("CampusCarry 25L", 130, .7), ("LightLoad Pack", 95, .6)]),
 "slim laptop": (["ultrabook"], ["I need a laptop for coding and carrying around campus", "portable computer for studies and light gaming"], ["battery", "build", "value"], [("SlimBook 14 16GB", 2900, .8), ("LiteBook 8GB", 2100, .55), ("AirCode 15 16GB", 3300, .85)]),
 "usb hub": (["multiport adapter"], ["my laptop has too few ports", "cannot plug in my mouse and drive at once"], ["ease", "durability"], [("PortMax 7-in-1", 120, .75), ("HubLite 4-port", 55, .6), ("DockPro 10-in-1", 210, .85)]),
}
EVAL = [("my phone cable keeps breaking where it bends", "braided charging cable"), ("charger wire is frayed near the plug", "cable protector"),
        ("my back hurts after sitting all day", "ergonomic chair"), ("lower back aches in my chair", "lumbar cushion"),
        ("my feet dangle under my desk", "footrest"), ("my phone battery dies by evening", "power bank"),
        ("phone does not last all day when I travel", "power bank"), ("my eyes hurt when I study at night", "desk lamp"),
        ("my dorm is noisy and I cannot focus", "noise cancelling headphones"), ("my neck hurts from looking down at my laptop", "laptop stand"),
        ("my water is warm by afternoon", "insulated water bottle"), ("my kid's school bag hurts her shoulders", "school backpack"),
        ("I need a laptop for coding and campus", "slim laptop"), ("I need more ports for my laptop", "usb hub"),
        ("my laptop gets hot on my lap", "laptop stand"), ("my cable is cracking near the connector", "cable protector")]


def main():
    d = ROOT / "data"
    d.mkdir(exist_ok=True)
    (ROOT / "eval").mkdir(exist_ok=True)
    tax, prods, revs, pid = [], [], [], 0
    for typ, (aliases, problems, aspects, items) in T.items():
        tax.append({"type": typ, "aliases": aliases, "problems": problems})
        for name, price, q in items:
            pid += 1
            p = f"P{pid:03d}"
            texts, ratings = [], []
            for _ in range(14):
                picks = rnd.sample(aspects, k=min(len(aspects), rnd.choice([1, 2])))
                good = [rnd.random() < q for _ in picks]
                texts.append(" ".join(rnd.choice((POS if g else NEG)[a]) for a, g in zip(picks, good)))
                ratings.append(5 if all(good) else 4 if any(good) else rnd.choice([1, 2]))
            if pid % 5 == 0:  # plant some suspicious reviews so the detector has something to find
                texts += ["BEST PRODUCT EVER!!! BUY NOW!!!"] * 3
                ratings += [5, 5, 5]
            revs += [{"product_id": p, "rating": r, "text": t} for t, r in zip(texts, ratings)]
            prods.append({"product_id": p, "name": name, "product_type": typ, "price_aed": price,
                          "avg_rating": round(sum(ratings) / len(ratings), 2), "rating_count": len(ratings),
                          "description": f"{name}. {typ}. {' '.join(aliases)}.", "image_path": "", "url": "",
                          "updated": datetime.date.today().isoformat()})
    json.dump(tax, open(d / "taxonomy.json", "w", encoding="utf-8"), indent=1)
    for fn, rows in (("products.csv", prods), ("reviews.csv", revs)):
        with open(d / fn, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    with open(ROOT / "eval" / "needs_labelled.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["need", "correct_type"]); w.writerows(EVAL)
    print(f"wrote {len(tax)} types, {len(prods)} products, {len(revs)} reviews, {len(EVAL)} eval rows")


if __name__ == "__main__":
    main()
