"""Project-wide assumptions for the minimal autocallable pricer."""

# Product terms
NOTIONAL = 1_000_000
INITIAL_SPOT = 100.0
MATURITY_YEARS = 3
OBSERVATION_YEARS = [1, 2, 3]

# Barriers are expressed as percentages of the initial spot.
AUTOCALL_BARRIER_PERCENT = 1.00
PROTECTION_BARRIER_PERCENT = 0.60

# Coupon is 8% per year, paid only if the note autocalled in this simple V1.
COUPON_RATE = 0.08

# Market assumptions for the Monte Carlo model.
RISK_FREE_RATE = 0.03
VOLATILITY = 0.20

# Simulation settings.
N_SIMULATIONS = 10_000
RANDOM_SEED = 42
