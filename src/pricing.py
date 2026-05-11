"""Pricing engine for the minimal autocallable note project."""

import math

import numpy as np

from src.product import AutocallableNote
from src.simulation import simulate_gbm_paths


def price_autocallable_note(
    note: AutocallableNote,
    risk_free_rate: float,
    volatility: float,
    n_simulations: int,
    random_seed: int | None = None,
    current_spot: float | None = None,
) -> dict:
    """Price the note by simulating paths and averaging discounted payoffs."""
    # For the base case, current spot equals the note's initial spot.
    # For spot scenarios, current spot can move while the contractual barriers
    # still stay based on the original initial spot.
    starting_spot = note.initial_spot if current_spot is None else current_spot

    paths = simulate_gbm_paths(
        initial_spot=starting_spot,
        risk_free_rate=risk_free_rate,
        volatility=volatility,
        maturity_years=note.maturity_years,
        n_simulations=n_simulations,
        random_seed=random_seed,
    )

    discounted_payoffs = []
    undiscounted_payoffs = []
    capital_loss_amounts = []
    call_counts = {year: 0 for year in note.observation_years}
    capital_loss_count = 0

    for path in paths:
        # Convert NumPy row to a normal Python list to keep product.py simple.
        result = note.payoff(path.tolist())
        payoff = result["payoff"]

        if result["called"]:
            payment_year = result["call_year"]
            call_counts[payment_year] += 1
        else:
            payment_year = note.maturity_years

        if result["capital_loss"]:
            capital_loss_count += 1
            capital_loss_amounts.append(note.notional - payoff)

        # A payoff paid earlier is discounted for fewer years.
        discount_factor = math.exp(-risk_free_rate * payment_year)
        discounted_payoffs.append(payoff * discount_factor)
        undiscounted_payoffs.append(payoff)

    fair_value = float(np.mean(discounted_payoffs))
    average_undiscounted_payoff = float(np.mean(undiscounted_payoffs))
    expected_loss_if_barrier_breached = (
        float(np.mean(capital_loss_amounts)) if capital_loss_amounts else 0.0
    )

    autocall_probabilities = {
        year: call_counts[year] / n_simulations for year in note.observation_years
    }

    return {
        "fair_value": fair_value,
        "expected_discounted_payoff": fair_value,
        "price_percent_of_notional": fair_value / note.notional,
        "autocall_probabilities": autocall_probabilities,
        "probability_of_capital_loss": capital_loss_count / n_simulations,
        "average_undiscounted_payoff": average_undiscounted_payoff,
        "expected_undiscounted_payoff": average_undiscounted_payoff,
        "expected_loss_if_barrier_breached": expected_loss_if_barrier_breached,
    }
