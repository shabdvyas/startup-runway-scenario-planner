"""Startup Runway Scenario Planner

Model startup cash runway under base, optimistic and pessimistic scenarios with hiring plans, revenue growth and a fundraise trigger date.
Pure standard-library Python. Run directly for a self-contained demo.
"""
from __future__ import annotations
import math
from dataclasses import dataclass, field
from datetime import date, timedelta
from statistics import mean, median

def inr(amount: float) -> str:
    """Format rupees in Indian digit grouping (lakh/crore style)."""
    sign = "-" if amount < 0 else ""
    whole = int(abs(round(amount)))
    s = str(whole)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        s = ",".join(parts + [tail])
    return f"{sign}\u20b9{s}"

def pct(part: float, whole: float) -> float:
    return 0.0 if whole == 0 else part / whole * 100

def bar(value: float, maximum: float, width: int = 28) -> str:
    if maximum <= 0: return ""
    filled = max(0, min(width, round(value / maximum * width)))
    return "#" * filled + "-" * (width - filled)

def growth(start: float, rate_pct: float, periods: int) -> list[float]:
    values, current = [], start
    for _ in range(periods):
        current *= 1 + rate_pct / 100
        values.append(current)
    return values

@dataclass
class Scenario:
    name: str; revenue: float; growth_pct: float; costs: float; cost_growth: float
    def simulate(self, cash: float, months: int = 36) -> tuple[int, list[float]]:
        balances = []
        rev, cost = self.revenue, self.costs
        for month in range(1, months + 1):
            cash += rev - cost
            balances.append(cash)
            rev *= 1 + self.growth_pct / 100
            cost *= 1 + self.cost_growth / 100
            if cash <= 0:
                return month, balances
        return months, balances

def run_demo() -> list[str]:
    cash = 24000000  # Rs 2.4 crore
    scenarios = [Scenario("Pessimistic", 900000, 2, 2100000, 3),
                 Scenario("Base", 900000, 6, 2000000, 2),
                 Scenario("Optimistic", 900000, 11, 1950000, 1.5)]
    lines = [f"Cash in bank: {inr(cash)} | starting revenue {inr(900000)}/month", ""]
    today = date(2026, 12, 1)
    for s in scenarios:
        runway, balances = s.simulate(cash)
        cash_out = today + timedelta(days=runway * 30)
        trigger = max(runway - 6, 0)
        lines.append(f"{s.name:<12} runway {runway} months | cash-out ~{cash_out:%b %Y} | start fundraise by month {trigger}")
        lines.append(f"  {bar(runway, 36)}")
    lines += ["", "Hiring 3 engineers @ " + inr(150000) + "/month each cuts base runway:",
              f"  Base with hiring: {Scenario('Base+Hiring',900000,6,2450000,2).simulate(cash)[0]} months"]
    return lines


def main() -> None:
    print("=" * 64)
    print("Startup Runway Scenario Planner")
    print("=" * 64)
    for line in run_demo():
        print(line)
    print("-" * 64)
    print("Author: Shabd Vyas \u2014 AI Engineer | https://shabdvyas.in")

if __name__ == "__main__":
    main()
