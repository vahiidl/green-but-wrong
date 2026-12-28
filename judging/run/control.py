"""Only the organiser runs this. Never mounted for a writer or a test."""
import sys
from checks import CASES, check

name, side = sys.argv[1:]
fn, error, ordinary = CASES[name]
for args, expected in (error, ordinary):
    assert check(fn(*args), expected)[0] == ("miss" if side == "old" and args == error[0] else "match")
