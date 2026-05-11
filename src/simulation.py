"""Monte Carlo simulation for yearly underlying spot paths."""

import numpy as np


def simulate_gbm_paths(
    initial_spot: float,
    risk_free_rate: float,
    volatility: float,
    maturity_years: int,
    n_simulations: int,
    random_seed: int | None = None,
) -> np.ndarray:
    """Simulate yearly spot paths using Geometric Brownian Motion.

    Finance intuition:
    - Geometric Brownian Motion is a standard simple model for an equity/index.
    - The spot moves with a drift and a random shock.
    - Higher volatility creates a wider range of possible future prices.

    Python intuition:
    - The returned array has one row per simulation.
    - The columns are Year 1, Year 2, ..., maturity year.
    """
    rng = np.random.default_rng(random_seed)
    dt = 1.0

    paths = np.zeros((n_simulations, maturity_years))
    current_spots = np.full(n_simulations, initial_spot)

    for year_index in range(maturity_years):
        random_shocks = rng.standard_normal(n_simulations)

        # GBM yearly step:
        # S_next = S_now * exp((r - 0.5 * vol^2) * dt + vol * sqrt(dt) * Z)
        growth_factor = np.exp(
            (risk_free_rate - 0.5 * volatility**2) * dt
            + volatility * np.sqrt(dt) * random_shocks
        )

        current_spots = current_spots * growth_factor
        paths[:, year_index] = current_spots

    return paths
