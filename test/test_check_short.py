import os, subprocess, sys, tempfile, textwrap

CHECK = os.path.join(os.path.dirname(__file__), "..", "pipeline", "check_short.py")
FACTS = "GoHighLevel $97 per month Starter. ClickFunnels $147 per month Basic. Verified 2026-12-07."

OK = '''
# demo short
## SHOTS
SCENE 1 — 0:00-0:03
LINE: "Ninety seven dollars or one forty seven. Same job."
[0:00-0:03] Shot S1a [STAT] (price card)
Value: $97 vs $147
Label: Monthly plan
Source: vendor pricing pages, read 2026-12-07
Bars: GoHighLevel|97|$97|win, ClickFunnels|147|$147
  NOUN: price
SCENE 2 — 0:03-0:09
LINE: "Here's the pricing page, and the invoices it replaces."
[0:03-0:06] Shot S2a [ASSET-SHOT] (public pricing page capture)
  NOUN: pricing page
  SCREEN-AGE: current
[0:06-0:09] Shot S2b [B-ROLL] (A freelancer compares two invoices at a wooden desk, slow push in, warm window light, calm pace.)
  NOUN: invoices
SCENE 3 — 0:09-0:15
LINE: "Most agency owners overpay for invoices they never use."
[0:09-0:12] Shot S3a [GEN-STILL] (An agency owner frowning at invoices on a laptop, soft office light, centered.)
  NOUN: agency owner
[0:12-0:15] Shot S3b [B-ROLL] (Hands sorting printed invoices into two piles, slow pan, bright desk, even light.)
  NOUN: invoices
SCENE 7 — 0:15-0:20
LINE: "Follow for more, the full video is linked under my name."
[0:15-0:20] Shot S7a [GEN-VIDEO] (Abstract calm gradient orbs, cinematic tech commercial style, shallow depth of field, 4K render quality.)
  NOUN: none
'''

def run(text, *args):
    with tempfile.TemporaryDirectory() as d:
        s, f = os.path.join(d, "s.md"), os.path.join(d, "f.md")
        open(s, "w", encoding="utf-8").write(textwrap.dedent(text).strip() + "\n")
        open(f, "w", encoding="utf-8").write(FACTS)
        r = subprocess.run([sys.executable, CHECK, s, f, "--destination", "video",
                            "--products", "GoHighLevel,ClickFunnels", *args], capture_output=True, text=True)
        return r.returncode, r.stdout

def failing(text, needle, *args):
    rc, out = run(text, *args)
    assert rc == 1 and needle in out, out

def test_ok_fixture_passes():
    rc, out = run(OK)
    assert rc == 0 and "SHORT_CHECK_OK" in out, out

def test_shot_without_noun_fails():
    failing(OK.replace("  NOUN: price\n", ""), "S1a: missing NOUN")

def test_noun_not_in_line_fails():
    failing(OK.replace("  NOUN: invoices\nSCENE 3", "  NOUN: rocket\nSCENE 3"), "S2b: noun 'rocket'")

def test_abstract_in_scene1_fails():
    failing(OK.replace("  NOUN: price\n", "  NOUN: none\n"), "abstract")

def test_two_abstract_shots_fail():
    bad = OK.replace("  NOUN: agency owner", "  NOUN: none")
    failing(bad, "at most 1 abstract")

def test_scene1_stock_broll_fails():
    bad = OK.replace("[0:00-0:03] Shot S1a [STAT] (price card)", "[0:00-0:03] Shot S1a [B-ROLL] (Hands holding invoices, slow push, bright desk, calm pace, even light.)")
    failing(bad, "Scene 1")

def test_generated_shot_over_3s_fails():
    bad = OK.replace("[0:06-0:09] Shot S2b", "[0:06-0:10] Shot S2b").replace("SCENE 3 — 0:09-0:15", "SCENE 3 — 0:10-0:15")
    failing(bad, "S2b: generated or stock shot over 3 s")

def test_stat_number_not_in_facts_fails():
    failing(OK.replace("Bars: GoHighLevel|97|$97|win, ClickFunnels|147|$147", "Bars: GoHighLevel|99|$99|win, ClickFunnels|147|$147"), "$99")

def test_older_footage_with_price_fails():
    bad = OK.replace("  SCREEN-AGE: current", "  SCREEN-AGE: older 2022\n  ON-SCREEN TEXT: $97 per month")
    failing(bad, "older footage")

def test_generated_ui_words_fail():
    bad = OK.replace("A freelancer compares two invoices at a wooden desk", "A freelancer clicks a dashboard button on screen at a wooden desk")
    failing(bad, "S2b: generated or stock description names interface")

def test_product_name_in_generated_fails():
    bad = OK.replace("An agency owner frowning at invoices", "An agency owner frowning at GoHighLevel invoices")
    failing(bad, "S3a")

def test_generated_shot_in_inside_product_scene_fails():
    bad = OK.replace('Here\'s the pricing page, and the invoices it replaces.', 'Inside the account you click settings.')
    failing(bad, "inside")

def test_cta_must_match_destination():
    failing(OK.replace("the full video is linked under my name", "link in my bio"), "CTA")

def test_click_below_fails():
    failing(OK.replace("Follow for more, the full video is linked under my name.", "Click below, the full video is linked under my name."), "click below")

def test_too_many_gen_video_fails():
    bad = OK.replace("[0:09-0:12] Shot S3a [GEN-STILL]", "[0:09-0:12] Shot S3a [GEN-VIDEO]").replace("[0:12-0:15] Shot S3b [B-ROLL]", "[0:12-0:15] Shot S3b [GEN-VIDEO]")
    failing(bad, "GEN-VIDEO")
