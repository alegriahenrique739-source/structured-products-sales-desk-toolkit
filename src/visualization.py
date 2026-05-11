"""Clean matplotlib charts for explaining the autocallable note."""

from pathlib import Path

import matplotlib

# Use a non-interactive backend so charts can be saved from a script.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.product import AutocallableNote


CHART_DIR = Path("reports") / "charts"


def _prepare_chart_folder(output_dir: Path = CHART_DIR) -> Path:
    """Create the chart output folder if it does not exist yet."""
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir


def _save_chart(file_path: Path) -> None:
    """Apply final layout settings, save, and close the current figure."""
    plt.tight_layout()
    plt.savefig(file_path, dpi=150)
    plt.close()


def plot_payoff_diagram(note: AutocallableNote, output_dir: Path = CHART_DIR) -> Path:
    """Create a payoff diagram versus the final underlying level.

    Finance intuition:
    - Below the protection barrier, the investor participates in the downside.
    - Between the protection barrier and the autocall barrier, notional is repaid.
    - At or above the autocall barrier on the final observation date, the note
      is called and pays notional plus three years of coupon in this V1.
    """
    output_dir = _prepare_chart_folder(output_dir)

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

    plt.figure(figsize=(9, 5))
    plt.plot(final_spots, payoffs, color="#1f77b4", linewidth=2.5)
    plt.axvline(
        note.protection_barrier,
        color="#d62728",
        linestyle="--",
        linewidth=1.5,
        label="Protection barrier",
    )
    plt.axvline(
        note.autocall_barrier,
        color="#2ca02c",
        linestyle="--",
        linewidth=1.5,
        label="Autocall barrier",
    )
    plt.axhline(note.notional, color="#666666", linestyle=":", linewidth=1)

    plt.title("Autocallable Note Payoff at Final Observation")
    plt.xlabel("Final underlying level")
    plt.ylabel("Investor payoff")
    plt.legend()
    plt.grid(True, alpha=0.3)

    file_path = output_dir / "payoff_diagram.png"
    _save_chart(file_path)
    return file_path


def plot_spot_scenario_chart(
    spot_scenarios: pd.DataFrame, output_dir: Path = CHART_DIR
) -> Path:
    """Create a chart of fair value under spot shock scenarios.

    Finance intuition:
    - This shows the note's mark-to-market sensitivity to moves in the
      underlying today.
    - Higher spot usually increases autocall probability and supports value.
    """
    output_dir = _prepare_chart_folder(output_dir)

    plt.figure(figsize=(9, 5))
    plt.bar(
        spot_scenarios["Scenario"],
        spot_scenarios["Fair Value"],
        color="#4c78a8",
    )
    plt.title("Fair Value Under Spot Shock Scenarios")
    plt.xlabel("Spot scenario")
    plt.ylabel("Fair value")
    plt.grid(axis="y", alpha=0.3)

    file_path = output_dir / "spot_scenarios.png"
    _save_chart(file_path)
    return file_path


def plot_volatility_scenario_chart(
    volatility_scenarios: pd.DataFrame, output_dir: Path = CHART_DIR
) -> Path:
    """Create a chart of fair value under volatility assumptions.

    Finance intuition:
    - Volatility affects the chance of early autocall and the chance of a large
      downside move through the protection barrier.
    - For this payoff, higher volatility can reduce value because severe
      downside outcomes become more likely.
    """
    output_dir = _prepare_chart_folder(output_dir)

    plt.figure(figsize=(9, 5))
    plt.plot(
        volatility_scenarios["Scenario"],
        volatility_scenarios["Fair Value"],
        marker="o",
        color="#f58518",
        linewidth=2.5,
    )
    plt.title("Fair Value Under Volatility Scenarios")
    plt.xlabel("Volatility assumption")
    plt.ylabel("Fair value")
    plt.grid(True, alpha=0.3)

    file_path = output_dir / "volatility_scenarios.png"
    _save_chart(file_path)
    return file_path


def generate_all_charts(
    note: AutocallableNote,
    spot_scenarios: pd.DataFrame,
    volatility_scenarios: pd.DataFrame,
    output_dir: Path = CHART_DIR,
) -> list[Path]:
    """Generate every chart needed by the command-line report."""
    return [
        plot_payoff_diagram(note, output_dir),
        plot_spot_scenario_chart(spot_scenarios, output_dir),
        plot_volatility_scenario_chart(volatility_scenarios, output_dir),
    ]
