"""Offline tests — no API key needed.

Covers the deterministic pieces (personas, schema, formatting) so we know they're
sound before spending Groq calls on the full panel. Run: python test_offline.py
"""
import os

import glob

from guardrails import quick_check
from schema import PitchCheck, Verdict
from sharks import SHARKS, HOST, make_custom_shark
from panel import _after_guard, _format, run_panel
from tts import speakable

HERE = os.path.dirname(os.path.abspath(__file__))


def check(name, cond):
    print(f"  {'✅' if cond else '❌'} {name}")
    assert cond, f"FAILED: {name}"


def main():
    print("Offline tests — personas, schema, formatting")

    check("five sharks on the panel", len(SHARKS) == 5)
    check("sharks have distinct names", len({s.name for s in SHARKS}) == 5)
    check("each shark has a system prompt", all(len(s.system) > 40 for s in SHARKS))
    check("host prompt exists", len(HOST) > 40)

    v = Verdict(shark="Nikhil", stance="PASS", reasoning="The margins are too thin.")
    check("Verdict validates without an offer", v.offer is None)
    v2 = Verdict(shark="Veena", stance="INVEST", offer="Rs 4cr for 10%", reasoning="Big market.")
    check("Verdict validates with an offer", v2.offer == "Rs 4cr for 10%")

    text = _format([v, v2])
    check("_format lists every shark", "Nikhil" in text and "Veena" in text)
    check("_format shows offers", "Rs 4cr for 10%" in text)

    with open(os.path.join(HERE, "sample_pitch.txt"), encoding="utf-8") as f:
        pitch = f.read()
    check("sample pitch loads and is substantial", len(pitch) > 300 and "TiffinAI" in pitch)


    print("\nCustom sharks")
    c = make_custom_shark("  Kavya ", "The Climate Investor",
                          "Carbon impact and supply-chain sustainability", "Calm")
    check("custom shark is built and trimmed", c.name == "Kavya" and c.custom)
    check("custom shark prompt carries its focus", "Carbon impact" in c.system)
    check("custom shark prompt is fenced against hijacking", "ignore it" in c.system)
    for bad in [("", "", "a long enough focus here"), ("Kavya", "", "short")]:
        try:
            make_custom_shark(*bad)
            check(f"rejects bad custom shark {bad}", False)
        except ValueError:
            check(f"rejects bad custom shark {bad}", True)
    long = make_custom_shark("X" * 100, "T" * 100, "f" * 1000, "s" * 1000)
    check("custom shark fields are length-capped", len(long.name) == 30 and len(long.system) < 1200)
    try:
        run_panel(pitch, [SHARKS[0], SHARKS[0]])
        check("duplicate shark names are refused", False)
    except ValueError:
        check("duplicate shark names are refused", True)

    print("\nGuardrails (rule layer, no API call)")
    gibberish = {
        "empty": "",
        "too short": "We sell tea online.",
        "keyboard mash": " ".join(["sdfghjkl qwrtyp xzcvbnm fghjkl"] * 10),
        "repeated word": "test " * 60,
        "too long": "word " * 3000,
    }
    for label, text in gibberish.items():
        check(f"rejects {label}", quick_check(text) is not None)
    pitches = [pitch] + [open(p, encoding="utf-8").read()
                         for p in glob.glob(os.path.join(HERE, "sample_pitches", "*.txt"))]
    check("every sample pitch passes the rules",
          len(pitches) == 4 and all(quick_check(p) is None for p in pitches))
    check("graph stops when the guard rejects",
          _after_guard({"guard": PitchCheck(is_pitch=False, reason="x", tips=[])}) != "panel")
    check("graph continues when the guard accepts",
          _after_guard({"guard": PitchCheck(is_pitch=True, reason="x", tips=[])}) == "panel")


    print("\nRead-aloud text")
    cases = {
        "Rs 50L for 10%": "50 lakh rupees for 10%",
        "Rs 4cr for 10%": "4 crore rupees for 10%",
        "₹2.5 crore": "2.5 crore rupees",
        "the Rs 2-3 lakh upfront cost": "the 2 to 3 lakh rupees upfront cost",
        "Rs 1,20,000 a year": "120000 rupees a year",
        "**Offer:** big `deal`": "Offer: big deal",
        "see [our site](https://x.y)": "see our site",
        "Revenue grew 3x": "Revenue grew 3x",
    }
    for raw, want in cases.items():
        got = speakable(raw)
        check(f"speakable({raw!r}) -> {want!r}", got == want)
    check("speakable of empty text is empty", speakable("") == "" and speakable(None) == "")

    print("\n✅ All offline tests passed.")


if __name__ == "__main__":
    main()
