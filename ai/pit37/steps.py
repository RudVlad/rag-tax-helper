from collections.abc import Callable
from dataclasses import dataclass


@dataclass
class Step:
    name: str
    question: str
    help: str
    condition: Callable[[dict], bool] = lambda facts: True


STEPS = [
    Step(
        "income",
        "Jaki był Twój przychód?",
        help="Przychód to cała kwota brutto z umowy o pracę za rok, przed odjęciem kosztów, "
        "składek i podatku. Znajdziesz ją w PIT-11 od pracodawcy.",
    ),
    Step(
        "costs",
        "Jakie były koszty uzyskania przychodu?",
        help="To kwota, którą odejmuje się od przychodu przed policzeniem podatku. Przy umowie "
        "o pracę zwykle jest stała i nie trzeba zbierać rachunków. Znajdziesz ją w PIT-11.",
    ),
    Step(
        "has_children",
        "Czy chcesz rozliczyć ulgę na dzieci?",
        help="Ulga zmniejsza podatek osób, które wychowują dzieci. Odpowiedz „tak” albo „nie”.",
    ),
    Step(
        "children_count",
        "Ile masz dzieci?",
        help="Podaj liczbę dzieci, na które chcesz rozliczyć ulgę.",
        condition=lambda f: f.get("has_children"),
    ),
    Step(
        "contributions",
        "Jaka była łączna kwota składek na ubezpieczenia społeczne w PIT-11?",
        help="To składki emerytalne, rentowe i chorobowe potrącone z Twojej pensji przez cały rok. "
        "Nie wliczaj składki zdrowotnej. Sumę znajdziesz w PIT-11.",
    ),
    Step(
        "advances",
        "Jaka była łączna kwota zaliczek na podatek pobranych przez pracodawcę w PIT-11?",
        help="Pracodawca w ciągu roku odprowadza z Twojej pensji część podatku. Potrzebna jest "
        "suma za cały rok, a nie jedna zaliczka. Znajdziesz ją w PIT-11.",
    ),
]


def next_step(facts):
    for step in STEPS:
        if step.condition(facts) and step.name not in facts:
            return step
    return None
