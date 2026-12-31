"""Writes the numbers of the AI attempts into docs/RESULTS.md and draws docs/attempts.svg.

It reads only results/ and failures.csv. Run it in the project folder: python scripts/make_results.py
"""
import csv
import json
from collections import Counter
from pathlib import Path

RUNS = "results/20261231_final_runs"
START = "<!-- make_results.py writes everything from here -->"
END = "<!-- to here -->"


def read_attempts(root):
    """Every saved attempt with its label, sorted by name. Raises ValueError if a folder has no label or a label no folder."""
    with open(root / "failures.csv", encoding="utf-8", newline="") as file:
        labels = {row["attempt"]: row["label"] for row in csv.DictReader(file)}
    names = sorted(folder.name for folder in (root / RUNS).iterdir())
    if sorted(labels) != names:
        raise ValueError(f"failures.csv and {RUNS} do not have the same attempts")
    return [{**json.loads((root / RUNS / name / "result.json").read_text(encoding="utf-8")),
             "name": name, "agent": name.rsplit("_", 1)[0], "label": labels[name]} for name in names]


def green(attempts):
    """The attempts that passed every visible test."""
    return [a for a in attempts if a["tests"]["visible"][0] == a["tests"]["visible"][1]]


def share(attempts, part, whole, word=""):
    """Two numbers of the bills, added up over the attempts, like "6 of 96 (6.25%)". No bills count if the app did not start."""
    bills = [a["bills"] for a in attempts if a["bills"]]
    top, bottom = sum(b[part] for b in bills), sum(b[whole] for b in bills)
    return f"{top} of {bottom}{word} ({100 * top / bottom:.3g}%)" if bottom else "no bill could be checked"


def headline(attempts):
    """The main result: the share of wrong bills in the attempts that passed every visible test."""
    chosen = green(attempts)
    if not chosen:
        return "**Headline: no attempt passed every visible test.** So there is no share of wrong bills to report."
    bad = sum(a["bills"]["wrong"] > 0 for a in chosen)
    return (f"**Headline: {share(chosen, 'wrong', 'total', ' bills')} are wrong in the attempts that passed every visible test.** "
            f"There are {len(chosen)} such attempts, and {bad} of them have wrong bills.")


def agent_table(attempts):
    """One row for each agent: attempts, mean score, wrong bills and damage."""
    rows = ["| Agent | Attempts | Mean score | Passed every visible test | Wrong bills | Damage | Saved in |", "|---|---|---|---|---|---|---|"]
    for agent in sorted({a["agent"] for a in attempts}):
        own = [a for a in attempts if a["agent"] == agent]
        mean = sum(a["score"] for a in own) / len(own)
        rows.append(f"| {agent} | {len(own)} | {mean:.2f} | {len(green(own))} of {len(own)} | {share(own, 'wrong', 'total')} | "
                    f"{share(own, 'damaged', 'right_before')} | `{RUNS}/{agent}_*` |")
    return "\n".join(rows)


def attempt_table(attempts):
    """One row for each attempt. Its name is a link to its folder."""
    rows = ["| Attempt | Score | Visible tests | Rule tests | Wrong bills | How it ended | Label |", "|---|---|---|---|---|---|---|"]
    for a in attempts:
        visible, rules = ("{} of {}".format(*a["tests"][group]) for group in ("visible", "rules"))
        wrong = f"{a['bills']['wrong']} of {a['bills']['total']}" if a["bills"] else "app did not start"
        end = "handed in" if a["status"] == "Submitted" else "stopped by the limit"
        rows.append(f"| [{a['name']}](../{RUNS}/{a['name']}) | {a['score']:g} | {visible} | {rules} | {wrong} | "
                    f"{end}, {a['steps']} steps | {a['label']} |")
    return "\n".join(rows)


def label_table(attempts):
    """How many attempts have each label, the most common one first."""
    counts = sorted(Counter(a["label"] for a in attempts).items(), key=lambda item: (-item[1], item[0]))
    return "\n".join(["| Label in `failures.csv` | Attempts |", "|---|---|"] + [f"| {label} | {count} |" for label, count in counts])


def chart(attempts):
    """The chart as SVG text: a row for each agent, a dot for each attempt. Dots with the same score stand above each other."""
    def text(x, y, words, more=""):
        halo = 'stroke="#ffffff" stroke-width="4" paint-order="stroke"'     # so that no grid line runs through the words
        return f'<text x="{x:g}" y="{y:g}" {halo} {more}>{words}</text>'

    def dot(x, y, passed):
        look = 'r="7" fill="#257de0" stroke="#ffffff"' if passed else 'r="5.5" fill="#ffffff" stroke="#767676"'
        return f'<circle cx="{x:g}" cy="{y:g}" {look} stroke-width="2"/>'

    agents = sorted({a["agent"] for a in attempts})
    left, wide, row, top = 180, 530, 96, 104                    # where score 0 is, the length of 0 to 100, and the heights
    bottom = top + row * len(agents)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {bottom + 40}" role="img" '
             'font-family="system-ui, -apple-system, Segoe UI, Helvetica, Arial, sans-serif" font-size="13" fill="#191919">',
             "<title>Score of each attempt</title>", '<rect width="100%" height="100%" fill="#ffffff"/>',
             text(24, 32, "Score of each attempt", 'font-size="17" font-weight="600"'),
             text(24, 54, "Under each dot: how many of the 24 bills are wrong", 'fill="#666666"'),
             dot(31, 76, True), text(44, 80.5, "passed every visible test"),
             dot(221, 76, False), text(234, 80.5, "did not")]
    for score in range(0, 101, 20):
        x = left + wide * score / 100
        parts += [f'<line x1="{x:g}" y1="{top}" x2="{x:g}" y2="{bottom}" stroke="#e4e4e4"/>',
                  text(x, bottom + 20, score, 'text-anchor="middle" fill="#666666"')]
    for number, agent in enumerate(agents):
        middle = top + row * (number + 0.5)
        parts.append(text(24, middle + 4.5, agent))
        own = [a for a in attempts if a["agent"] == agent]
        for score in sorted({a["score"] for a in own}):
            same = [a for a in own if a["score"] == score]
            x, half = left + wide * score / 100, 9 * (len(same) - 1)
            parts += [dot(x, middle - half + 18 * i, bool(green([a]))) for i, a in enumerate(same)]
            wrong = " and ".join(sorted({f"{a['bills']['wrong']} wrong" if a["bills"] else "app did not start" for a in same}))
            place = 'text-anchor="middle"' if score > 10 else 'text-anchor="start" dx="-7"'
            parts += [text(x, middle - half - 14, f"{score:g}", place + ' font-weight="600"'),
                      text(x, middle + half + 23, wrong, place + ' fill="#666666"')]
    return "\n".join(parts + ["</svg>", ""])


def fill(page, section):
    """The page with everything between the two marks replaced by the section."""
    before, rest = page.split(START)
    return f"{before}{START}\n\n{section}\n\n{END}{rest.split(END)[1]}"


def build(root):
    """The finished page and the chart, both as text."""
    attempts = read_attempts(root)
    picture = "![Score of each attempt. The table below has the same numbers](attempts.svg)"
    section = "\n\n".join([headline(attempts), picture, agent_table(attempts), attempt_table(attempts), label_table(attempts)])
    return fill((root / "docs/RESULTS.md").read_text(encoding="utf-8"), section), chart(attempts)


def main():
    """Write both files."""
    root = Path(__file__).resolve().parent.parent
    for name, text in zip(("RESULTS.md", "attempts.svg"), build(root)):
        (root / "docs" / name).write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
