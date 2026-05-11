"""HTML sales note report generation."""

from pathlib import Path

import pandas as pd

from src.product import AutocallableNote
from src.visualization import generate_all_charts


REPORT_PATH = Path("reports") / "example_report.html"


def _format_currency(amount: float) -> str:
    """Format a number for sales-note style reporting."""
    return f"{amount:,.0f}"


def _format_percent(value: float) -> str:
    """Format a decimal as a percentage."""
    return f"{value:.2%}"


def _table_to_html(table: pd.DataFrame, formatters: dict | None = None) -> str:
    """Convert a DataFrame to simple HTML with optional formatting."""
    return table.to_html(index=False, border=0, classes="data-table", formatters=formatters)


def generate_sales_note_report(
    note: AutocallableNote,
    current_spot: float,
    risk_free_rate: float,
    volatility: float,
    n_simulations: int,
    pricing_results: dict,
    autocall_probability_table: pd.DataFrame,
    greeks_table: pd.DataFrame,
    spot_scenarios: pd.DataFrame,
    volatility_scenarios: pd.DataFrame,
    output_path: Path = REPORT_PATH,
) -> Path:
    """Generate a clean HTML sales note report.

    The report is intentionally simple: it summarizes product terms, pricing,
    risk metrics, scenarios, charts, and model limitations in one shareable
    file for a structured products sales/trading discussion.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    chart_paths = generate_all_charts(
        note=note,
        spot_scenarios=spot_scenarios,
        volatility_scenarios=volatility_scenarios,
    )

    product_terms = pd.DataFrame(
        [
            ["Notional", _format_currency(note.notional)],
            ["Initial spot", f"{note.initial_spot:.2f}"],
            ["Current spot", f"{current_spot:.2f}"],
            ["Maturity", f"{note.maturity_years} years"],
            ["Observation dates", ", ".join(f"Year {year}" for year in note.observation_years)],
            ["Coupon if called", _format_percent(note.coupon_rate)],
            ["Autocall barrier", f"{note.autocall_barrier:.2f}"],
            ["Protection barrier", f"{note.protection_barrier:.2f}"],
            ["Risk-free rate", _format_percent(risk_free_rate)],
            ["Volatility", _format_percent(volatility)],
            ["Simulations", _format_currency(n_simulations)],
        ],
        columns=["Term", "Value"],
    )

    pricing_summary = pd.DataFrame(
        [
            ["Fair value", _format_currency(pricing_results["fair_value"])],
            [
                "Price as % of notional",
                _format_percent(pricing_results["price_percent_of_notional"]),
            ],
            [
                "Expected discounted payoff",
                _format_currency(pricing_results["expected_discounted_payoff"]),
            ],
            [
                "Expected undiscounted payoff",
                _format_currency(pricing_results["expected_undiscounted_payoff"]),
            ],
            [
                "Probability of capital loss",
                _format_percent(pricing_results["probability_of_capital_loss"]),
            ],
            [
                "Expected loss if barrier breached",
                _format_currency(pricing_results["expected_loss_if_barrier_breached"]),
            ],
        ],
        columns=["Metric", "Value"],
    )

    html = f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Autocallable Note Sales Note</title>
    <style>
        body {{
            margin: 40px;
            color: #1f2933;
            font-family: Arial, sans-serif;
            line-height: 1.5;
        }}
        h1, h2 {{
            color: #102a43;
        }}
        .subtitle {{
            color: #52606d;
            margin-top: -10px;
        }}
        .section {{
            margin-top: 28px;
        }}
        .data-table {{
            border-collapse: collapse;
            width: 100%;
            margin-top: 10px;
            font-size: 14px;
        }}
        .data-table th {{
            background: #f0f4f8;
            text-align: left;
        }}
        .data-table th, .data-table td {{
            border-bottom: 1px solid #d9e2ec;
            padding: 8px 10px;
        }}
        .chart {{
            max-width: 900px;
            width: 100%;
            border: 1px solid #d9e2ec;
            margin-top: 10px;
        }}
        .note {{
            background: #f8fafc;
            border-left: 4px solid #486581;
            padding: 12px 16px;
        }}
    </style>
</head>
<body>
    <h1>Autocallable Note Sales Note</h1>
    <p class="subtitle">Structured Products Sales Desk Toolkit</p>

    <div class="section note">
        This report is an educational desk-style summary. It is intended to
        explain payoff behaviour, pricing intuition, scenarios, and key risks.
    </div>

    <div class="section">
        <h2>Product Terms</h2>
        {_table_to_html(product_terms)}
    </div>

    <div class="section">
        <h2>Pricing Result</h2>
        {_table_to_html(pricing_summary)}
    </div>

    <div class="section">
        <h2>Autocall Probabilities</h2>
        {_table_to_html(autocall_probability_table, {"Probability": _format_percent})}
    </div>

    <div class="section">
        <h2>Risk Metrics / Greeks</h2>
        <p>Greeks are simplified finite-difference estimates from bump-and-reprice analysis.</p>
        {_table_to_html(greeks_table, {"Value": _format_currency})}
    </div>

    <div class="section">
        <h2>Spot Scenarios</h2>
        {_table_to_html(
            spot_scenarios,
            {
                "Fair Value": _format_currency,
                "Price as % of Notional": _format_percent,
            },
        )}
    </div>

    <div class="section">
        <h2>Volatility Scenarios</h2>
        {_table_to_html(
            volatility_scenarios,
            {
                "Fair Value": _format_currency,
                "Price as % of Notional": _format_percent,
            },
        )}
    </div>

    <div class="section">
        <h2>Key Charts</h2>
        <h3>Payoff Diagram</h3>
        <img class="chart" src="charts/{chart_paths[0].name}" alt="Payoff diagram">
        <h3>Spot Scenario Sensitivity</h3>
        <img class="chart" src="charts/{chart_paths[1].name}" alt="Spot scenario chart">
        <h3>Volatility Scenario Sensitivity</h3>
        <img class="chart" src="charts/{chart_paths[2].name}" alt="Volatility scenario chart">
    </div>

    <div class="section">
        <h2>Model Limitations</h2>
        <ul>
            <li>Uses simplified Geometric Brownian Motion.</li>
            <li>No dividends, funding spread, credit spread, or volatility skew.</li>
            <li>Greeks are bump-and-reprice approximations.</li>
            <li>Single-underlying educational model, not a production trading system.</li>
            <li>Indicative outputs only; not investment advice.</li>
        </ul>
    </div>
</body>
</html>
"""

    output_path.write_text(html, encoding="utf-8")
    return output_path
