"""Simple Streamlit dashboard for the Autocallable Note toolkit."""

from pathlib import Path
import sys

import pandas as pd
import streamlit as st

# When Streamlit runs this file from the app/ folder, add the project root so
# imports from src/ work in the same way as the command-line script.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from src import config
from src.pricing import price_autocallable_note
from src.product import AutocallableNote
from src.scenarios import run_spot_scenarios, run_volatility_scenarios
from src.visualization import generate_all_charts


def format_currency(amount: float) -> str:
    """Format a number as a clean currency-style value."""
    return f"{amount:,.0f}"


def format_percent(value: float) -> str:
    """Format a decimal value like 0.1234 as 12.34%."""
    return f"{value:.2%}"


def display_scenario_table(table: pd.DataFrame) -> None:
    """Display scenario results with readable number formatting."""
    st.dataframe(
        table.style.format(
            {
                "Fair Value": "{:,.0f}",
                "Price as % of Notional": "{:.2%}",
            }
        ),
        use_container_width=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Autocallable Note Toolkit",
        page_icon="📈",
        layout="wide",
    )

    st.title("Autocallable Note Sales Desk Toolkit")

    st.sidebar.header("Market Inputs")
    spot = st.sidebar.number_input(
        "Spot",
        min_value=1.0,
        value=float(config.INITIAL_SPOT),
        step=1.0,
    )
    volatility = st.sidebar.slider(
        "Volatility",
        min_value=0.01,
        max_value=0.80,
        value=float(config.VOLATILITY),
        step=0.01,
        format="%.2f",
    )
    risk_free_rate = st.sidebar.slider(
        "Risk-free rate",
        min_value=0.00,
        max_value=0.10,
        value=float(config.RISK_FREE_RATE),
        step=0.005,
        format="%.3f",
    )

    st.sidebar.header("Product Terms")
    notional = st.sidebar.number_input(
        "Notional",
        min_value=1_000.0,
        value=float(config.NOTIONAL),
        step=50_000.0,
    )
    coupon = st.sidebar.slider(
        "Coupon",
        min_value=0.00,
        max_value=0.30,
        value=float(config.COUPON_RATE),
        step=0.005,
        format="%.3f",
    )
    autocall_barrier = st.sidebar.slider(
        "Autocall barrier",
        min_value=0.50,
        max_value=1.50,
        value=float(config.AUTOCALL_BARRIER_PERCENT),
        step=0.01,
        format="%.2f",
    )
    protection_barrier = st.sidebar.slider(
        "Protection barrier",
        min_value=0.20,
        max_value=1.00,
        value=float(config.PROTECTION_BARRIER_PERCENT),
        step=0.01,
        format="%.2f",
    )
    n_simulations = st.sidebar.number_input(
        "Number of simulations",
        min_value=1_000,
        max_value=100_000,
        value=int(config.N_SIMULATIONS),
        step=1_000,
    )

    # The note's initial spot is fixed at 100 in the contract. The sidebar Spot
    # input is the current market spot used for mark-to-market pricing.
    note = AutocallableNote(
        notional=notional,
        initial_spot=config.INITIAL_SPOT,
        maturity_years=config.MATURITY_YEARS,
        observation_years=config.OBSERVATION_YEARS,
        autocall_barrier_percent=autocall_barrier,
        coupon_rate=coupon,
        protection_barrier_percent=protection_barrier,
    )

    results = price_autocallable_note(
        note=note,
        risk_free_rate=risk_free_rate,
        volatility=volatility,
        n_simulations=n_simulations,
        random_seed=config.RANDOM_SEED,
        current_spot=spot,
    )

    spot_scenarios = run_spot_scenarios(
        note=note,
        risk_free_rate=risk_free_rate,
        volatility=volatility,
        n_simulations=n_simulations,
        random_seed=config.RANDOM_SEED,
    )
    volatility_scenarios = run_volatility_scenarios(
        note=note,
        risk_free_rate=risk_free_rate,
        n_simulations=n_simulations,
        random_seed=config.RANDOM_SEED,
    )

    chart_paths = generate_all_charts(
        note=note,
        spot_scenarios=spot_scenarios,
        volatility_scenarios=volatility_scenarios,
    )

    st.subheader("Product Summary")
    summary_col_1, summary_col_2, summary_col_3 = st.columns(3)
    summary_col_1.metric("Notional", format_currency(note.notional))
    summary_col_2.metric("Maturity", f"{note.maturity_years} years")
    summary_col_3.metric("Coupon if called", format_percent(note.coupon_rate))

    barrier_col_1, barrier_col_2, barrier_col_3 = st.columns(3)
    barrier_col_1.metric("Current spot", f"{spot:.2f}")
    barrier_col_2.metric("Autocall level", f"{note.autocall_barrier:.2f}")
    barrier_col_3.metric("Protection level", f"{note.protection_barrier:.2f}")

    st.subheader("Pricing Result")
    result_col_1, result_col_2, result_col_3 = st.columns(3)
    result_col_1.metric("Fair value", format_currency(results["fair_value"]))
    result_col_2.metric(
        "Price as % of notional",
        format_percent(results["price_percent_of_notional"]),
    )
    result_col_3.metric(
        "Probability of capital loss",
        format_percent(results["probability_of_capital_loss"]),
    )

    st.subheader("Autocall Probabilities by Year")
    probability_table = pd.DataFrame(
        {
            "Year": list(results["autocall_probabilities"].keys()),
            "Probability": list(results["autocall_probabilities"].values()),
        }
    )
    st.dataframe(
        probability_table.style.format({"Probability": "{:.2%}"}),
        use_container_width=True,
    )

    st.subheader("Scenario Analysis")
    spot_tab, vol_tab = st.tabs(["Spot shocks", "Volatility shocks"])

    with spot_tab:
        st.caption("Shows how the note value changes after simple spot moves.")
        display_scenario_table(spot_scenarios)

    with vol_tab:
        st.caption("Shows how the note value changes under different volatility assumptions.")
        display_scenario_table(volatility_scenarios)

    st.subheader("Charts")
    chart_col_1, chart_col_2 = st.columns(2)
    chart_col_1.image(str(chart_paths[0]), caption="Payoff diagram", use_container_width=True)
    chart_col_2.image(str(chart_paths[1]), caption="Spot scenario fair values", use_container_width=True)
    st.image(str(chart_paths[2]), caption="Volatility scenario fair values", use_container_width=True)


if __name__ == "__main__":
    main()
