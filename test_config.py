#!/usr/bin/env python3
"""Config tests: CANVAS_BASE_URL env override and the unit-outline domain check.

Run directly: python3 test_config.py
Imports happen in a subprocess because the env var must be set before import.
"""
import os
import subprocess
import sys

SNIPPET = """
import canvas_ed_mcp as m
from pydantic import ValidationError

def check(url):
    try:
        m.FetchUnitOutlineInput(unit_outline_url=url)
        return True
    except ValidationError:
        return False

print(m.CANVAS_BASE_URL)
print(check("https://www.sydney.edu.au/units/COMP3221/2026-S1C-ND-CC"))
print(check("https://sydney.edu.au/units/COMP3221"))
print(check("https://evil.com/x"))
print(check("https://notsydney.edu.au/x"))
print(check("https://www.unimelb.edu.au/units/X"))
"""


def run(env_url=None):
    env = {k: v for k, v in os.environ.items() if k != "CANVAS_BASE_URL"}
    if env_url:
        env["CANVAS_BASE_URL"] = env_url
    out = subprocess.run(
        [sys.executable, "-c", SNIPPET],
        capture_output=True, text=True, env=env,
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )
    assert out.returncode == 0, out.stderr
    return out.stdout.split()


# Default (no env var): Sydney, same behavior as before
base, syd_www, syd_bare, evil, fake_suffix, melb = run()
assert base == "https://canvas.sydney.edu.au/api/v1", base
assert syd_www == "True" and syd_bare == "True"
assert evil == "False"
assert fake_suffix == "False", "notsydney.edu.au must not pass the suffix check"
assert melb == "False"

# Env var set: base URL and the domain check both follow
base, syd_www, syd_bare, evil, fake_suffix, melb = run("https://canvas.unimelb.edu.au/api/v1")
assert base == "https://canvas.unimelb.edu.au/api/v1", base
assert melb == "True"
assert syd_www == "False"
assert evil == "False"

print("all config tests passed")
