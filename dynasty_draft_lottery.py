import random
from datetime import date
from pathlib import Path

# Lottery weights, matched by position after sorting teams by points
# (index 0 = fewest points = most tickets).
WEIGHTS = [35, 22, 15, 10, 7, 5, 4, 2]

# Number of times the lottery is drawn; the final draw is the official result.
NUM_DRAWS = 10

# Non-playoff teams and their point totals. Edit these.
TEAMS = [
    ("lakarp", 1597.82),
    ("jinger", 1631.9),
    ("manting", 1749.2),
    ("sarunachalam", 1778.32),
    ("malachitony", 1832.62),
    ("K****", 1890.58),
    ("Vulminous", 2000.08),
    ("sanjohnsilvers", 2119.48),
]

OUTPUT_FILE = Path("draft_order_history.md")

def write_draft_order_md(result, ordered, weights, path=OUTPUT_FILE):
    """Append this run's draft order to a single history file, under a section titled with the year."""
    total = sum(weights)
    points = {name: pts for name, pts in ordered}
    tickets = {name: w for (name, _), w in zip(ordered, weights)}

    today = date.today()
    path = Path(path)

    lines = []

    # Brand-new file: add a title at the top.
    if not path.exists() or path.stat().st_size == 0:
        lines += ["# Draft Order History", ""]

    lines += [
        f"## {today.year}",
        "",
        f"*Lottery run on {today.isoformat()}*",
        "",
        "| Pick | Team | Points | Tickets | Odds at #1 |",
        "|------|------|--------|---------|------------|",
    ]
    for pick_num, team in result:
        w = tickets[team]
        lines.append(
            f"| {pick_num} | {team} | {points[team]:g} | {w} | {100 * w / total:.1f}% |"
        )
    lines.append("")

    with path.open("a", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return path

def order_teams(entries):
    """Sort by points, least to greatest. Ties keep the order they appear in TEAMS."""
    return sorted(entries, key=lambda e: e[1])


def print_odds_table(entries, weights):
    total = sum(weights)
    print(f"{'Rank':<6}{'Team':<35}{'Points':<10}{'Tickets':<10}{'Odds (top pick)'}")
    print("-" * 78)
    for i, ((team, pts), w) in enumerate(zip(entries, weights), start=1):
        pct = 100 * w / total
        print(f"{i:<6}{team:<35}{pts:<10g}{w:<10}{pct:.1f}%")
    print()


def run_lottery(teams, weights):
    """
    Draws the full pick order (1st through Nth). Each remaining team's weight
    determines their odds of winning the NEXT available pick. Once a team is
    drawn, they're removed from the pool and the process repeats.
    """
    pool = list(zip(teams, weights))
    draft_order = []

    pick_num = 1
    while pool:
        names, wts = zip(*pool)
        winner = random.choices(names, weights=wts, k=1)[0]
        draft_order.append((pick_num, winner))
        pool = [(n, w) for n, w in pool if n != winner]
        pick_num += 1

    return draft_order

def dramatic_reveal(result):
    """Reveal the draft order from the last pick up to #1, one pick per Enter press."""
    print("\n=== THE FINAL DRAFT ORDER ===")
    print("Press Enter to reveal each pick, starting from the end...\n")

    for pick_num, team in reversed(result):
        input()
        print(f"  Pick #{pick_num}:  {team}")

    print("\nAnd that's the order!\n")


def print_draft_order(result):
    print(f"{'Pick #':<10}{'Team'}")
    print("-" * 40)
    for pick_num, team in result:
        print(f"{pick_num:<10}{team}")
    print()


if __name__ == "__main__":
    if len(TEAMS) != len(WEIGHTS):
        raise ValueError(
            f"TEAMS has {len(TEAMS)} entries but WEIGHTS has {len(WEIGHTS)}; they must match."
        )

    ordered = order_teams(TEAMS)
    team_names = [name for name, _ in ordered]

    print("\n=== LOTTERY ODDS (chance at the #1 overall pick) ===\n")
    print_odds_table(ordered, WEIGHTS)

    # Run the lottery NUM_DRAWS times; only the last result counts.
    result = None
    for draw in range(1, NUM_DRAWS + 1):
        result = run_lottery(team_names, WEIGHTS)
        if draw < NUM_DRAWS:
            print(f"Draw {draw}/{NUM_DRAWS} complete")

    print(f"Draw {NUM_DRAWS}/{NUM_DRAWS} complete. This one counts!")

    dramatic_reveal(result)

    path = write_draft_order_md(result, ordered, WEIGHTS)
    print(f"Saved to {path}")
