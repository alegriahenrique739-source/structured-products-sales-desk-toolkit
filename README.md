# Structured Products Sales Desk Toolkit

A beginner-friendly but professional Python project for pricing and explaining
a simple **Autocallable Note**. The project combines Monte Carlo simulation,
scenario analysis, clean visualizations, and an interactive Streamlit dashboard.

The goal is to show the kind of practical Python work that can support a
structured products sales-trading desk: pricing, risk intuition, automation,
and clear communication of results.

---

## Project Overview

This toolkit prices a yearly-observed autocallable structured product linked to
one underlying equity or index.

The project answers practical desk questions such as:

- What is the estimated fair value of the note?
- What is the price as a percentage of notional?
- How likely is the note to be called in Year 1, Year 2, or Year 3?
- What is the probability of capital loss?
- How does the value change when spot or volatility moves?
- How can the payoff be explained visually to a sales or client-facing audience?

---

## Product Explanation

The product is a simple **Autocallable Note** with annual observation dates.

Base terms:

| Term | Value |
| --- | ---: |
| Notional | 1,000,000 |
| Initial spot | 100 |
| Maturity | 3 years |
| Observation dates | Yearly |
| Autocall barrier | 100% of initial spot |
| Coupon | 8% per year if called |
| Protection barrier | 60% of initial spot |

### Payoff Logic

At each yearly observation date:

- If the underlying is at or above the autocall barrier, the note is called.
- The investor receives notional plus accrued coupons.

Example:

| Call Year | Investor Receives |
| --- | ---: |
| Year 1 | 1,080,000 |
| Year 2 | 1,160,000 |
| Year 3 | 1,240,000 |

If the note is never called:

- If the final spot is at or above 60, the investor receives 100% of notional.
- If the final spot is below 60, the investor participates in the downside loss.

Example:

```text
Initial spot = 100
Final spot = 50
Investor receives 50% of notional = 500,000
```

In simple terms, the investor receives attractive coupons if the underlying
performs well enough, but takes downside risk if the underlying falls heavily.

---

## Monte Carlo Methodology

The pricing engine uses a Monte Carlo simulation with yearly observation dates.

The model:

```text
Geometric Brownian Motion
```

The simulation process is:

1. Start from the current spot level.
2. Simulate many possible future paths for the underlying.
3. Check each yearly observation date for an autocall event.
4. Calculate the payoff for every simulated path.
5. Discount each payoff back to today using the risk-free rate.
6. Average the discounted payoffs to estimate fair value.

This is not intended to be a full bank production model. It is designed to be
clear, educational, and realistic enough to demonstrate structured products
pricing intuition.

---

## Features

- Autocallable Note payoff engine
- Monte Carlo pricing with yearly observations
- Fair value and price as percentage of notional
- Autocall probability by year
- Probability of capital loss
- Expected loss conditional on protection barrier breach
- Simplified Greeks: Delta, Vega, and Rho
- Spot shock scenario analysis
- Volatility scenario analysis
- Payoff diagram
- Interactive Plotly charts in the dashboard
- Matplotlib chart export from the command-line report
- HTML sales note report export
- Streamlit dashboard for interactive analysis
- Clean modular Python structure

---

## Example Outputs

Example command-line output:

```text
Autocallable Note Pricing Summary
---------------------------------
Fair value: 999,400
Price as % of notional: 99.94%

Autocall probabilities by year:
  Year 1: 51.58%
  Year 2: 13.53%
  Year 3: 6.46%

Probability of capital loss: 5.07%
Average undiscounted payoff: 1,054,291
Expected loss if barrier breached: 475,840
```

Example spot scenario table:

| Scenario | Fair Value | Price as % of Notional |
| --- | ---: | ---: |
| Spot -20% | 901,853 | 90.19% |
| Spot -10% | 960,803 | 96.08% |
| Spot +0% | 999,400 | 99.94% |
| Spot +10% | 1,023,725 | 102.37% |
| Spot +20% | 1,036,433 | 103.64% |

Example volatility scenario table:

| Scenario | Fair Value | Price as % of Notional |
| --- | ---: | ---: |
| Volatility 10% | 1,034,295 | 103.43% |
| Volatility 20% | 999,400 | 99.94% |
| Volatility 30% | 940,926 | 94.09% |
| Volatility 40% | 878,601 | 87.86% |

Example Greeks table:

| Metric | Value | Interpretation |
| --- | ---: | --- |
| Delta | 3,320 | Fair value change for a 1-point spot move |
| Vega | -5,576 | Fair value change for a 1 percentage point vol move |
| Rho | -9,534 | Fair value change for a 1 percentage point rate move |

---

## Dashboard Screenshots

Add screenshots here after running the Streamlit dashboard locally.

```text
docs/screenshots/dashboard_overview.png
docs/screenshots/scenario_analysis.png
docs/screenshots/payoff_chart.png
```

Suggested GitHub layout:

```markdown
![Dashboard overview](docs/screenshots/dashboard_overview.png)
![Scenario analysis](docs/screenshots/scenario_analysis.png)
![Payoff chart](docs/screenshots/payoff_chart.png)
```

---

## Sales Note Report Export

The Streamlit dashboard includes a **Generate Sales Note Report** button.

The report is saved to:

```text
reports/example_report.html
```

It summarizes:

- Product terms
- Pricing result
- Autocall probabilities
- Delta, Vega, and Rho
- Spot and volatility scenarios
- Key charts
- Model limitations

This creates a simple desk-style HTML report that can be reviewed before a
client discussion or used as a portfolio demonstration artifact.

---

## Project Structure

```text
structured-products-sales-desk-toolkit/
|
|-- app/
|   `-- streamlit_app.py        Interactive dashboard
|
|-- reports/
|   |-- charts/                 Generated payoff and scenario charts
|   `-- example_report.html     Generated sales note report
|
|-- scripts/
|   `-- run_pricing.py          Command-line entry point
|
|-- src/
|   |-- __init__.py
|   |-- config.py               Default assumptions and product terms
|   |-- pricing.py              Monte Carlo pricing engine
|   |-- product.py              Autocallable Note payoff logic
|   |-- risk.py                 Finite-difference Greeks
|   |-- scenarios.py            Spot and volatility scenario analysis
|   |-- simulation.py           Geometric Brownian Motion simulation
|   `-- visualization.py        Matplotlib chart generation
|
|-- README.md
`-- requirements.txt
```

---

## How to Run Locally

Clone the repository and move into the project folder:

```bash
git clone <your-repository-url>
cd structured-products-sales-desk-toolkit
```

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the command-line pricing report:

```bash
python scripts/run_pricing.py
```

Run the Streamlit dashboard:

```bash
streamlit run app/streamlit_app.py
```

Then open:

```text
http://localhost:8501
```

---

## Streamlit Community Cloud Deployment

This project is ready for Streamlit Community Cloud deployment.

Deployment settings:

| Setting | Value |
| --- | --- |
| Repository | Your GitHub repository |
| Branch | `main` |
| App file / entrypoint | `app/streamlit_app.py` |
| Dependencies file | `requirements.txt` |
| Python version | Python 3.12 or another currently supported version |

Steps:

1. Push this project to a public GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io).
3. Click **Create app**.
4. Choose **Yup, I have an app**.
5. Select your GitHub repository.
6. Set the branch to `main`.
7. Set the app file path to:

```text
app/streamlit_app.py
```

8. Keep the default dependency handling. Streamlit will install packages from:

```text
requirements.txt
```

9. Click **Deploy**.
10. When deployment finishes, Streamlit will give you a public `.streamlit.app`
    URL that you can share.

No secrets or API keys are required for this project.

---

## Why This Project Is Relevant for a Structured Products Sales-Trading Desk

Sales-trading teams need tools that turn product terms, market assumptions, and
risk scenarios into clear outputs quickly.

This project demonstrates:

- Understanding of structured product payoff mechanics
- Ability to build a pricing tool in Python
- Scenario analysis for spot and volatility moves
- Communication of risk through tables and charts
- Dashboarding for non-technical users
- Clean code organization suitable for extension

The project is intentionally simple, but the workflow is realistic: define the
product, simulate market outcomes, price the payoff, run scenarios, and present
the result clearly.

---

## Desk Use Case

Before a client discussion, a sales-trader could use the dashboard to:

1. Input the latest spot, volatility, and rate assumptions.
2. Check the indicative fair value and price as a percentage of notional.
3. Review autocall probabilities to explain when the client might be redeemed.
4. Look at capital loss probability and expected loss if the protection barrier
   is breached.
5. Use spot and volatility scenarios to answer "what if the market moves?"
6. Use Delta, Vega, and Rho as quick intuition for market sensitivity.
7. Show the payoff chart to explain the trade-off between coupon potential and
   downside barrier risk.
8. Export a sales note report to summarize the discussion in HTML format.

This is the kind of lightweight internal tool that can support faster pricing
discussion, cleaner client explanations, and better desk communication.

---

## Possible Future Improvements

- Add historical market data loading
- Add more scenario types such as rate shocks and barrier shifts
- Add more advanced Greeks and path-level risk diagnostics
- Add downloadable HTML or PDF reports
- Add unit tests for payoff logic and pricing outputs
- Add multiple underlying assets
- Add memory coupon or phoenix-style payoff features
- Improve dashboard styling and add real screenshots
- Compare Monte Carlo price against simplified analytical intuition

---

## Disclaimer

This project is for educational and portfolio purposes only. It is not intended
for live trading, investment advice, or production risk management.
