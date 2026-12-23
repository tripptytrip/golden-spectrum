"""Turn the published 16 by 15 signs into an explicit integer system for Lean."""
from pathlib import Path


def statement():
    rows = Path("data/standard16.txt").read_text().splitlines()
    assert len(rows)==16 and all(len(s)==15 and set(s)<={"+","-"} for s in rows)
    variables = [f"x{i}" for i in range(1,17)]
    equations = []
    for col in zip(*rows):
        def side(sign):
            return "+".join(x for x,s in zip(variables,col) if s==sign)
        equations.append("    "+side("+")+" = "+side("-"))
    conditions = " ∧\n".join(equations)
    values = " ∧\n".join(f"    x{i} = {i}*x1" for i in range(2,17))
    return ("theorem sixteen ("+" ".join(variables)+" : ℤ) :\n"
            +"  (\n"+conditions+") ↔\n  (\n"+values+") := by")


if __name__ == "__main__":
    assert statement() in Path("lean/Doubling.lean").read_text()
    print("The Lean equivalence uses the same 15 equations as data/standard16.txt.")
