# Retail demand forecasting and inventory optimization

**Muhammad Usman · MS Data Science · Walmart M5**

[View the 15 slides](presentation/walmart-m5.pdf) · [Read the report](reports/project-report.pdf) · [Open the notebook](retail-demand.ipynb) · [Explore the charts](reports/results-guide.pdf)

A store has five units left and the next delivery takes five days. Should it order more today? I used historical Walmart sales to predict demand, then tested how different ordering rules affected costs and the number of units available to customers.

**Tuned LightGBM reduced weighted forecast error by 22.3%.** For buying stock, repeating last week's sales and ordering a fixed quantity gave the lowest simulated cost and the highest fill rate among the three plans I tested.

## Forecasting daily sales

I used all 30,490 product–store histories, covering 3,049 products in 10 stores across California, Texas and Wisconsin. The two sales files overlap. I checked their shared dates and counted each day once, giving 59,181,090 daily records from 29 January 2011 to 22 May 2016.

I kept the dates in order. The first 1,829 days were for training, the next 84 for validation and the final 28 for testing. I compared seven methods across three validation periods, then tested the best machine learning model and the best simple rule on 853,720 daily predictions.

| Final test, 25 April to 22 May 2016 | Average error in units (MAE) | Weighted error (WRMSSE) |
|---|---:|---:|
| Repeat last week | 1.24 | 0.870 |
| **Tuned LightGBM** | **1.04** | **0.676** |

MAE is the average size of a miss for one product in one store on one day. WRMSSE compares errors with typical sales changes across 12 levels of the business and gives more weight to higher-revenue groups. Lower scores are better for both measures.

![Validation scores, daily test sales, forecast errors and bias by forecast horizon](results/figures/06_model_comparison.png)

The model followed the weekly pattern but missed some of the busiest days. Total predicted sales were 4.44% below actual sales in the test period. After fitting the model on all 1,941 days, I forecast **1,237,284 units** for 23 May to 19 June 2016.

[Validation ranking](results/metrics/leaderboard.csv) · [Test scores](results/metrics/holdout.csv) · [Daily forecasts](results/predictions/forecast_total.csv) · [Training windows](results/metrics/splits.csv)

## Choosing an ordering rule

Economic order quantity (EOQ) sets a fixed order size that balances ordering fees against storage costs. A dynamic rule adjusts each order to expected demand and available stock. Fill rate measures the share of requested units the store could supply immediately.

| Forecast and ordering rule | Orders | Fill rate | Simulated cost over 28 days |
|---|---:|---:|---:|
| **Repeat last week + EOQ** | **68,153** | **94.23%** | **$1,083,683** |
| Repeat last week + dynamic orders | 189,643 | 93.54% | $1,672,830 |
| Tuned LightGBM + dynamic orders | 198,557 | 93.49% | $1,682,823 |

With the weekly forecast held fixed, switching from dynamic orders to EOQ saved about **$589,000** in the simulation. At $6 per order, the extra fees on frequent purchases outweighed the savings from storing fewer units.

In the opening example, the forecast for product `FOODS_1_001` at store `CA_1` was 3.3 units over five days. Adding 5.1 units of safety stock gave a reorder point of 8.4 units. Five units were on hand. The dynamic rule recommended **three cases of two units** to reach the target for delivery and the next review.

[Policy comparison](results/inventory/sensitivity_and_policy_metrics.csv) · [Simulation assumptions](results/inventory/simulated_assumptions.csv) · [Product-level recommendations](results/inventory/replenishment_recommendations.csv)

### Limits and next experiment

Recorded sales can understate demand when shelves are empty. The simulation used assumed starting stock, delivery times and costs. The dollar amounts represent simulated outcomes, not realized Walmart savings. EOQ was the least expensive plan in all ten additional scenarios. I would check supplier terms and test **tuned LightGBM with EOQ** before recommending a change in purchasing.

## Run the project

The notebook includes saved charts and results from the full run. To read them, open it directly. To run it yourself, use Python 3.11 or 3.12.

1. Download the [M5 dataset from Zenodo](https://zenodo.org/records/10203108). Place the [five extracted CSV files](data/README.md) directly in `data/`.
2. Open a terminal in the repository folder. On Windows, run the following commands.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab retail-demand.ipynb
```

Use `py -3.12` in the first command if you have Python 3.12. On macOS or Linux, create the environment with `python3 -m venv .venv` and use `.venv/bin/python` in the other commands.

3. Choose the run size in the first configuration cell, then select **Run → Run All Cells**.

| Mode | Product–store histories | Use |
|---|---:|---|
| QUICK | Up to 48 | Check the setup |
| STANDARD | Up to 600 | Try changes |
| FULL (default) | 30,490 | Reproduce the reported experiment |

FULL uses every product and store. To keep training manageable, it uses two target dates per pair at each four-week step. The final fit before testing used 4,024,680 training examples. Testing covers every day in the 28-day window.

The notebook writes new results, models and checkpoints under the data directory. The files in [results/](results/) are a separate snapshot from the full run. The repository omits the raw data, serialized model, large item-level forecasts and competition submission. The notebook generates these model outputs locally.

## Check the saved results

Run `python scripts/check_results.py` from the repository root with Python 3.11 or 3.12. This check uses only the standard library. It verifies the saved scores, sales totals, order costs and sensitivity results without retraining.

The [editable Word report](reports/project-report.docx) and [detailed results guide](reports/results-guide.pdf) explain the method, figures and assumptions. The [model settings](results/metrics/final_model.json) and [feature dictionary](results/metrics/feature_dictionary.csv) document the final forecast.
