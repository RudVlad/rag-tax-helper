from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Step:
    name: str
    question: str
    condition: Callable[[dict], bool] = lambda facts: True


STEPS = [
    Step("income", "Jaki był Twój przychód?"),
    Step("costs", "Jakie były koszty uzyskania przychodu?"),
    Step("has_children", "Czy chcesz rozliczyć ulgę na dzieci?"),
    Step("children_count", "Ile masz dzieci?", condition=lambda f: f.get("has_children")),
    Step("contributions", "Ile wyniosły składki na ubezpieczenia społeczne z PIT-11?"),
    Step("advances", "Ile zaliczek na podatek pobrał pracodawca według PIT-11?"),
]


def next_step(facts):
    for step in STEPS:
        if step.condition(facts) and step.name not in facts:
            return step
    return None
