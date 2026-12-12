"""Mesta hub summary — faqat pozitsiya, yordamchi bilan mos."""

from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YROOT = os.path.join(os.path.dirname(ROOT), "davlat-yordamchi-bot")
sys.path.insert(0, ROOT)
sys.path.insert(0, YROOT)

from daily_report_card import score_bot_summary


def test_hub_poz_only():
    summary = "Mesta: poz 42"
    assert score_bot_summary("mesta", summary) == (42, 0)


if __name__ == "__main__":
    test_hub_poz_only()
    print("PASS test_mesta_hub_parity")