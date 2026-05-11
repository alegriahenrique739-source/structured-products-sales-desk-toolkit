"""Simple scenario analysis for the autocallable note."""

import pandas as pd

from src.pricing import price_autocallable_note
from src.product import AutocallableNote


def run_spot_scenarios(
    note: AutocallableNote,
    risk_free_rate: float,
    volatility: float,
    n_simulations: int,
    random_seed: int | None = None,
    current_spot: float | None = None,
) -> pd.DataFrame:
    """Reprice the note after simple spot shocks.

    Finance intuition:
    - A sales-trader wants to know how the note value changes if the underlying
      index/equity moves today.
    - The current spot is shocked, but the note's contractual barriers remain
      fixed relative to the original initial spot.
    """
    spot_shocks = [-0.20, -0.10, 0.00, 0.10, 0.20]
    base_spot = note.initial_spot if current_spot is None else current_spot
    rows = []

    for shock in spot_shocks:
        shocked_spot = base_spot * (1 + shock)

        results = price_autocallable_note(
            note=note,
            risk_free_rate=risk_free_rate,
            volatility=volatility,
            n_simulations=n_simulations,
            random_seed=random_seed,
            current_spot=shocked_spot,
        )

        rows.append(
            {
                "Scenario": f"Spot {shock:+.0%}",
                "Fair Value": results["fair_value"],
                "Price as % of Notional": results["price_percent_of_notional"],
            }
        )

    return pd.DataFrame(rows)


def run_volatility_scenarios(
    note: AutocallableNote,
    risk_free_rate: float,
    n_simulations: int,
    random_seed: int | None = None,
) -> pd.DataFrame:
    """Reprice the note under different volatility assumptions.

    Finance intuition:
    - Volatility changes how wide the simulated future spot distribution is.
    - For autocallables, volatility can strongly affect both call probability
      and the chance of breaching the protection barrier.
    """
    volatility_scenarios = [0.10, 0.20, 0.30, 0.40]
    rows = []

    for scenario_volatility in volatility_scenarios:
        results = price_autocallable_note(
            note=note,
            risk_free_rate=risk_free_rate,
            volatility=scenario_volatility,
            n_simulations=n_simulations,
            random_seed=random_seed,
        )

        rows.append(
            {
                "Scenario": f"Volatility {scenario_volatility:.0%}",
                "Fair Value": results["fair_value"],
                "Price as % of Notional": results["price_percent_of_notional"],
            }
        )

    return pd.DataFrame(rows)
