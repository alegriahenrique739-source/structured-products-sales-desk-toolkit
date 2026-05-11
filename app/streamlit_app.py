"""Simple Streamlit dashboard for the Autocallable Note toolkit."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

# When Streamlit runs this file from the app/ folder, add the project root so
# imports from src/ work in the same way as the command-line script.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from src import config
from src.pricing import price_autocallable_note
from src.product import AutocallableNote
from src.risk import calculate_greeks, greeks_to_dataframe
from src.reporting import generate_sales_note_report
from src.scenarios import run_spot_scenarios, run_volatility_scenarios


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


def create_payoff_figure(note: AutocallableNote) -> go.Figure:
    """Create an interactive payoff chart for the final observation date."""
    final_spots = np.linspace(0, note.initial_spot * 1.6, 200)
    payoffs = []

    for final_spot in final_spots:
        if final_spot >= note.autocall_barrier:
            payoff = note.notional * (1 + note.coupon_rate * note.maturity_years)
        elif final_spot >= note.protection_barrier:
            payoff = note.notional
        else:
            payoff = note.notional * (final_spot / note.initial_spot)
        payoffs.append(payoff)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=final_spots,
            y=payoffs,
            mode="lines",
            name="Investor payoff",
            line={"width": 3},
        )
    )
    fig.add_vline(
        x=note.protection_barrier,
        line_dash="dash",
        line_color="red",
        annotation_text="Protection barrier",
    )
    fig.add_vline(
        x=note.autocall_barrier,
        line_dash="dash",
        line_color="green",
        annotation_text="Autocall barrier",
    )
    fig.update_layout(
        title="Payoff at Final Observation",
        xaxis_title="Final underlying level",
        yaxis_title="Investor payoff",
        template="plotly_white",
    )
    return fig


def create_scenario_figure(table: pd.DataFrame, title: str) -> go.Figure:
    """Create an interactive fair value chart from a scenario table."""
    fig = go.Figure(
        go.Bar(
            x=table["Scenario"],
            y=table["Fair Value"],
            text=table["Price as % of Notional"].map(lambda value: f"{value:.2%}"),
            textposition="outside",
        )
    )
    fig.update_layout(
        title=title,
        xaxis_title="Scenario",
        yaxis_title="Fair value",
        template="plotly_white",
    )
    return fig


def create_greeks_figure(greeks_table: pd.DataFrame) -> go.Figure:
    """Create an interactive bar chart for Delta, Vega, and Rho."""
    fig = go.Figure(
        go.Bar(
            x=greeks_table["Metric"],
            y=greeks_table["Value"],
            text=greeks_table["Value"].map(lambda value: f"{value:,.0f}"),
            textposition="outside",
        )
    )
    fig.update_layout(
        title="Finite-Difference Greeks",
        xaxis_title="Risk metric",
        yaxis_title="Fair value sensitivity",
        template="plotly_white",
    )
    return fig


def main() -> None:
    st.set_page_config(
        page_title="Autocallable Note Toolkit",
        page_icon="SP",
        layout="wide",
    )

    st.title("Autocallable Note Sales Desk Toolkit")
    st.caption(
        "A compact pricing and risk dashboard for explaining an autocallable "
        "note before sales-trading or client discussions."
    )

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
        current_spot=spot,
    )
    volatility_scenarios = run_volatility_scenarios(
        note=note,
        risk_free_rate=risk_free_rate,
        n_simulations=n_simulations,
        random_seed=config.RANDOM_SEED,
    )
    greeks = calculate_greeks(
        note=note,
        current_spot=spot,
        risk_free_rate=risk_free_rate,
        volatility=volatility,
        n_simulations=n_simulations,
        random_seed=config.RANDOM_SEED,
    )
    greeks_table = greeks_to_dataframe(greeks)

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
    result_col_1, result_col_2, result_col_3, result_col_4 = st.columns(4)
    result_col_1.metric("Fair value", format_currency(results["fair_value"]))
    result_col_2.metric(
        "Price as % of notional",
        format_percent(results["price_percent_of_notional"]),
    )
    result_col_3.metric(
        "Probability of capital loss",
        format_percent(results["probability_of_capital_loss"]),
    )
    result_col_4.metric(
        "Expected loss if breached",
        format_currency(results["expected_loss_if_barrier_breached"]),
    )
    st.caption(
        "Fair value is the expected discounted payoff. Expected loss if "
        "breached is the average capital loss only in paths where the final "
        "protection barrier is broken."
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

    st.subheader("Risk Metrics / Greeks")
    st.caption(
        "These simplified Greeks use bump-and-reprice logic. They help a desk "
        "user estimate how the mark-to-market changes when one market input "
        "moves and all other inputs are held constant."
    )
    greek_col_1, greek_col_2, greek_col_3 = st.columns(3)
    greek_col_1.metric("Delta", format_currency(greeks["delta"]))
    greek_col_2.metric("Vega", format_currency(greeks["vega"]))
    greek_col_3.metric("Rho", format_currency(greeks["rho"]))
    st.dataframe(
        greeks_table.style.format({"Value": "{:,.0f}"}),
        use_container_width=True,
    )

    st.subheader("Scenario Analysis")
    spot_tab, vol_tab = st.tabs(["Spot shocks", "Volatility shocks"])

    with spot_tab:
        st.caption("Shows how the note value changes after simple spot moves.")
        display_scenario_table(spot_scenarios)

    with vol_tab:
        st.caption(
            "Shows how the note value changes under different volatility assumptions."
        )
        display_scenario_table(volatility_scenarios)

    st.subheader("Interactive Charts")
    st.plotly_chart(create_payoff_figure(note), use_container_width=True)

    chart_col_1, chart_col_2 = st.columns(2)
    with chart_col_1:
        st.plotly_chart(
            create_scenario_figure(
                spot_scenarios,
                "Fair Value Under Spot Shock Scenarios",
            ),
            use_container_width=True,
        )
    with chart_col_2:
        st.plotly_chart(
            create_scenario_figure(
                volatility_scenarios,
                "Fair Value Under Volatility Scenarios",
            ),
            use_container_width=True,
        )

    st.plotly_chart(create_greeks_figure(greeks_table), use_container_width=True)

    st.subheader("Sales Note Export")
    st.caption(
        "Generate a simple HTML report for internal desk discussion or a "
        "structured products sales note draft."
    )
    if st.button("Generate Sales Note Report"):
        report_path = generate_sales_note_report(
            note=note,
            current_spot=spot,
            risk_free_rate=risk_free_rate,
            volatility=volatility,
            n_simulations=n_simulations,
            pricing_results=results,
            autocall_probability_table=probability_table,
            greeks_table=greeks_table,
            spot_scenarios=spot_scenarios,
            volatility_scenarios=volatility_scenarios,
        )
        st.success(f"Report saved to {report_path}")

        report_html = report_path.read_text(encoding="utf-8")
        st.download_button(
            label="Download HTML Report",
            data=report_html,
            file_name="autocallable_sales_note.html",
            mime="text/html",
        )


if __name__ == "__main__":
    main()
