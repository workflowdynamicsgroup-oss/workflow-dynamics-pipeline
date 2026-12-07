import json, subprocess, sys, tempfile, os, textwrap

PARSER = os.path.join(os.path.dirname(__file__), "..", "pipeline", "parse_script.py")

def run(script, *flags):
    with tempfile.TemporaryDirectory() as d:
        src, out = os.path.join(d, "s.md"), os.path.join(d, "o.json")
        open(src, "w", encoding="utf-8").write(textwrap.dedent(script).strip() + "\n")
        r = subprocess.run([sys.executable, PARSER, src, out, *flags], capture_output=True, text=True)
        data = json.load(open(out)) if os.path.exists(out) else None
        return r.returncode, r.stdout, data

STAT3 = """
[0:00-0:03] Shot S1a [STAT] (price card)
Value: $97 vs $147
Label: Monthly plan
Source: vendor pricing pages, read 2026-12-07
"""

def test_short_flag_allows_3s_stat():
    rc, out, _ = run(STAT3, "--short")
    assert rc == 0 and "SCRIPT_OK" in out

def test_long_form_still_rejects_3s_stat():
    rc, out, _ = run(STAT3)
    assert rc == 1 and "9-16 s" in out

def test_bars_line_parses_to_items():
    script = STAT3 + "Bars: GoHighLevel|97|$97|win, ClickFunnels|147|$147\n"
    rc, out, data = run(script, "--short")
    assert rc == 0
    bars = data[0]["stat"]["bars"]
    assert bars == [
        {"label": "GoHighLevel", "value": 97.0, "display": "$97", "win": True},
        {"label": "ClickFunnels", "value": 147.0, "display": "$147", "win": False},
    ]

def test_bars_without_source_fails():
    script = """
    [0:00-0:03] Shot S1a [STAT] (price card)
    Value: $97 vs $147
    Label: Monthly plan
    Bars: A|97|$97|win, B|147|$147
    """
    rc, out, _ = run(script, "--short")
    assert rc == 1 and "no source" in out

def test_short_flag_allows_gen_still_2_to_5s():
    rc, out, _ = run("[0:00-0:03] Shot S1a [GEN-STILL] (concept picture)\n", "--short")
    assert rc == 0 and "SCRIPT_OK" in out

def test_short_flag_rejects_gen_still_over_5s():
    rc, out, _ = run("[0:00-0:10] Shot S1a [GEN-STILL] (concept picture)\n", "--short")
    assert rc == 1 and "2-5 s" in out

def test_existing_long_script_still_ok():
    script = """
    [0:00-0:05] Shot 1a [GEN-VIDEO] (clip)
    [0:05-0:15] Shot 2a [STAT] (card)
    Value: 40%
    Label: Recurring commission
    Source: vendor page
    """
    rc, out, _ = run(script)
    assert rc == 0 and "SCRIPT_OK" in out

def test_three_bars_fail():
    script = STAT3 + "Bars: A|1|$1, B|2|$2, C|3|$3\n"
    rc, out, _ = run(script, "--short")
    assert rc == 1 and "exactly 2" in out
