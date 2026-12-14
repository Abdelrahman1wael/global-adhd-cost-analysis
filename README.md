# Real-Data ADHD Treatment & VR/Digital Therapy Cost Analysis

Multi-cell Jupyter notebooks analyzing **real, cited published data** on ADHD treatment costs and VR/digital therapeutics across **global countries** and **Arab / MENA countries** — with no synthetic or generated data.

## Project Structure

- `data/` — Verified real-data CSV files (each includes a `Source_Citation` column):
  - `real_adhd_costs_by_country.csv` — Direct healthcare and societal annual/monthly costs per patient across the US, Germany, UK, Netherlands, Denmark, and Australia.
  - `real_us_adhd_economic_burden.csv` — US economic burden breakdown (`Schein et al., 2022`, JMCP; MEPS/NIH direct medical composition).
  - `real_vr_digital_adhd_pricing.csv` — Published pricing for `EndeavorRx`, `EndeavorOTC`, and `Nesplora VR`.
  - `real_arab_mena_adhd_data.csv` — Arab/MENA prevalence and healthcare access benchmarks (`Al-Wardat et al., 2024`, *BMJ Open* 14(1):e078849, plus GCC, Saudi Arabia, Egypt, and Jordan studies).
- `notebooks/` — Executed multi-cell Jupyter notebooks (22 cells each, pure Python 3 + `numpy`):
  - `01_real_global_adhd_and_vr_costs.ipynb`
  - `02_arab_mena_and_cross_country_comparison.ipynb`
- `build_notebooks.py` — Script to rebuild and re-execute both notebooks with updated outputs.
- `output/` — JSON summaries exported from the real-data notebooks:
  - `global_real_summary.json`
  - `cross_country_real_summary.json`

## Re-run Notebooks

```bash
python build_notebooks.py
```

Open either `.ipynb` file in VS Code or Jupyter to view all 22 cells and their executed outputs.
