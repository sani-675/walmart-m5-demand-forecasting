# M5 data setup

Download the [M5 dataset, Zenodo record 10203108](https://zenodo.org/records/10203108) and follow the dataset's terms of use. Extract the following files into this folder, without a nested directory.

| File | Role |
|---|---|
| `sales_train_validation.csv` | Initial sales history through day 1,913 |
| `sales_train_evaluation.csv` | Extended history through day 1,941, including the original days |
| `calendar.csv` | Dates, weekdays and events |
| `sell_prices.csv` | Weekly prices by product and store |
| `sample_submission.csv` | Forecast layout for the next 28 days |

If the files already exist elsewhere, set the environment variable `M5_DATA_DIR` to their folder before launching Jupyter. The notebook needs write access there for processed data, checkpoints and outputs. Launch Jupyter from the repository root if you use the default folder.

Only this README is tracked under `data/`. Keep the five CSVs and the generated working files local.
