"""Temporary review check for Moqri-Lab/hospitals#24 (fork only, not for upstream).
Parses the live cms-hpt.txt of each hospital on my list with the old and the new parser, then fails on
purpose so the report shows in the CI log."""
import csv
import sys
import types
from pathlib import Path

from hpthub import hpttxt as new

D = Path(__file__).parent / "review24"
old = types.ModuleType("old_hpttxt")
sys.modules["old_hpttxt"] = old  # dataclasses look the module up here
exec(compile((D / "old_hpttxt_src.txt").read_text(encoding="utf-8"), "old_hpttxt", "exec"), old.__dict__)


def summary(mod, text):
    f = mod.parse(text)
    return f.entries, f.issues


def test_report():
    out = []
    for ccn, name, state, domain, kind in csv.reader(open(D / "hospitals.csv", encoding="utf-8")):
        p = D / f"{domain}.txt"
        text = p.read_bytes().decode("utf-8", "replace")
        oe, _ = summary(old, text)
        ne, ni = summary(new, text)
        out.append(f"== {ccn} {name} ({state}) {domain} [{kind}]")
        out.append(f"   old: {len(oe)} entries, {sum(1 for e in oe if e.mrf_url)} with link | "
                   f"new: {len(ne)} entries, {sum(1 for e in ne if e.mrf_url)} with link")
        for e in ne:
            out.append(f"   new entry: {e.location_name[:60]!r} | link: {'yes ' + e.mrf_url[:70] if e.mrf_url else 'NO'}")
    assert False, "REVIEW24 REPORT\n" + "\n".join(out)
