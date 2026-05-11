"""Simplified risk metrics for the autocallable note.

These are finite-difference Greeks. In plain English, we slightly move one
market input, reprice the note, and measure how much the value changes.
"""

import pandas as pd

from src.pricing import price_autocallable_note
from src.product import AutocallableNote


def calculate_greeks(
    note: AutocallableNote,
    current_spot: float,
    risk_free_rate: float,
    volatility: float,
    n_simulations: int,
    random_seed: int | None = None,
    spot_bump: float = 1.0,
    volatility_bump: float = 0.01,
    rate_bump: float = 0.01,
) -> dict:
    """Calculate Delta, Vega, and Rho with simple bump-and-reprice logic.

    Delta:
        Approximate fair value change for a 1-point move in the underlying.

    Vega:
        Approximate fair value change for a 1 percentage point move in
        volatility. Example: 20% volatility to 21% volatility.

    Rho:
        Approximate fair value change for a 1 percentage point move in the
        risk-free rate. Example: 3% rate to 4% rate.
    """
    spot_down = max(0.01, current_spot - spot_bump)
    vol_down = max(0.0001, volatility - volatility_bump)
    rate_down = max(0.0, risk_free_rate - rate_bump)

    base = price_autocallable_note(
        note=note,
        risk_free_rate=risk_free_rate,
        volatility=volatility,
        n_simulations=n_simulations,
        random_seed=random_seed,
        current_spot=current_spot,
    )["fair_value"]

    spot_up_price = price_autocallable_note(
        note=note,
        risk_free_rate=risk_free_rate,
        volatility=volatility,
        n_simulations=n_simulations,
        random_seed=random_seed,
        current_spot=current_spot + spot_bump,
    )["fair_value"]
    spot_down_price = price_autocallable_note(
        note=note,
        risk_free_rate=risk_free_rate,
        volatility=volatility,
        n_simulations=n_simulations,
        random_seed=random_seed,
        current_spot=spot_down,
    )["fair_value"]

    vol_up_price = price_autocallable_note(
        note=note,
        risk_free_rate=risk_free_rate,
        volatility=volatility + volatility_bump,
        n_simulations=n_simulations,
        random_seed=random_seed,
        current_spot=current_spot,
    )["fair_value"]
    vol_down_price = price_autocallable_note(
        note=note,
        risk_free_rate=risk_free_rate,
        volatility=vol_down,
        n_simulations=n_simulations,
        random_seed=random_seed,
        current_spot=current_spot,
    )["fair_value"]

    rate_up_price = price_autocallable_note(
        note=note,
        risk_free_rate=risk_free_rate + rate_bump,
        volatility=volatility,
        n_simulations=n_simulations,
        random_seed=random_seed,
        current_spot=current_spot,
    )["fair_value"]
    rate_down_price = price_autocallable_note(
        note=note,
        risk_free_rate=rate_down,
        volatility=volatility,
        n_simulations=n_simulations,
        random_seed=random_seed,
        current_spot=current_spot,
    )["fair_value"]

    return {
        "base_fair_value": base,
        "delta": (spot_up_price - spot_down_price) / (2 * spot_bump),
        "vega": (vol_up_price - vol_down_price) / 2,
        "rho": (rate_up_price - rate_down_price) / 2,
    }


def greeks_to_dataframe(greeks: dict) -> pd.DataFrame:
    """Return Greeks in a dashboard-friendly table."""
    return pd.DataFrame(
        [
            {
                "Metric": "Delta",
                "Value": greeks["delta"],
                "Interpretation": "Fair value change for a 1-point spot move",
            },
            {
                "Metric": "Vega",
                "Value": greeks["vega"],
                "Interpretation": "Fair value change for a 1 percentage point vol move",
            },
            {
                "Metric": "Rho",
                "Value": greeks["rho"],
                "Interpretation": "Fair value change for a 1 percentage point rate move",
            },
        ]
    )
