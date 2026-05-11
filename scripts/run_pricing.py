"""Run the minimal V1 autocallable note pricer from the command line."""

from pathlib import Path
import sys

# When this file is executed as "python scripts/run_pricing.py", Python starts
# inside the scripts/ folder. This adds the project root to the import path so
# imports like "from src import config" work reliably for beginners.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from src import config
from src.pricing import price_autocallable_note
from src.product import AutocallableNote
from src.risk import calculate_greeks, greeks_to_dataframe
from src.scenarios import run_spot_scenarios, run_volatility_scenarios
from src.visualization import generate_all_charts


def format_currency(amount: float) -> str:
    """Format a number as a currency-style string with no decimals."""
    return f"{amount:,.0f}"


def format_percent(value: float) -> str:
    """Format a decimal value like 0.1234 as 12.34%."""
    return f"{value:.2%}"


def print_scenario_table(title: str, table) -> None:
    """Print a small pandas scenario table with readable formatting."""
    print()
    print(title)
    print("-" * len(title))
    print(
        table.to_string(
            index=False,
            formatters={
                "Fair Value": format_currency,
                "Price as % of Notional": format_percent,
            },
        )
    )


def main() -> None:
    note = AutocallableNote(
        notional=config.NOTIONAL,
        initial_spot=config.INITIAL_SPOT,
        maturity_years=config.MATURITY_YEARS,
        observation_years=config.OBSERVATION_YEARS,
        autocall_barrier_percent=config.AUTOCALL_BARRIER_PERCENT,
        coupon_rate=config.COUPON_RATE,
        protection_barrier_percent=config.PROTECTION_BARRIER_PERCENT,
    )

    results = price_autocallable_note(
        note=note,
        risk_free_rate=config.RISK_FREE_RATE,
        volatility=config.VOLATILITY,
        n_simulations=config.N_SIMULATIONS,
        random_seed=config.RANDOM_SEED,
    )

    print("Autocallable Note Pricing Summary")
    print("---------------------------------")
    print(f"Fair value: {format_currency(results['fair_value'])}")
    print(
        "Price as % of notional: "
        f"{format_percent(results['price_percent_of_notional'])}"
    )
    print()
    print("Autocall probabilities by year:")
    for year, probability in results["autocall_probabilities"].items():
        print(f"  Year {year}: {format_percent(probability)}")
    print()
    print(
        "Probability of capital loss: "
        f"{format_percent(results['probability_of_capital_loss'])}"
    )
    print(
        "Average undiscounted payoff: "
        f"{format_currency(results['average_undiscounted_payoff'])}"
    )
    print(
        "Expected loss if barrier breached: "
        f"{format_currency(results['expected_loss_if_barrier_breached'])}"
    )

    greeks = calculate_greeks(
        note=note,
        current_spot=config.INITIAL_SPOT,
        risk_free_rate=config.RISK_FREE_RATE,
        volatility=config.VOLATILITY,
        n_simulations=config.N_SIMULATIONS,
        random_seed=config.RANDOM_SEED,
    )
    greeks_table = greeks_to_dataframe(greeks)

    spot_scenarios = run_spot_scenarios(
        note=note,
        risk_free_rate=config.RISK_FREE_RATE,
        volatility=config.VOLATILITY,
        n_simulations=config.N_SIMULATIONS,
        random_seed=config.RANDOM_SEED,
    )
    volatility_scenarios = run_volatility_scenarios(
        note=note,
        risk_free_rate=config.RISK_FREE_RATE,
        n_simulations=config.N_SIMULATIONS,
        random_seed=config.RANDOM_SEED,
    )

    print_scenario_table("Spot Scenario Analysis", spot_scenarios)
    print_scenario_table("Volatility Scenario Analysis", volatility_scenarios)

    print()
    print("Risk Metrics / Greeks")
    print("---------------------")
    print(
        greeks_table.to_string(
            index=False,
            formatters={"Value": format_currency},
        )
    )

    chart_paths = generate_all_charts(
        note=note,
        spot_scenarios=spot_scenarios,
        volatility_scenarios=volatility_scenarios,
    )

    print()
    print("Charts saved:")
    for chart_path in chart_paths:
        print(f"  {chart_path}")


if __name__ == "__main__":
    main()
