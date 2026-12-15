# Vasicek and CIR Interest-Rate Forecasting

Calibrating the Vasicek and Cox-Ingersoll-Ross (CIR) short-rate models to the 10-year Treasury constant maturity rate and evaluating rolling one-step-ahead forecasts on post-2021 data.

A quantitative finance homework assignment in classical stochastic modelling: two one-factor short-rate models estimated by ordinary least squares and compared out of sample.

## Problem

Can two standard one-factor short-rate models, calibrated only on pre-2021 data, forecast the daily 10-year Treasury yield one business day ahead during 2021-2024, and does the CIR model's square-root diffusion improve on Vasicek's Gaussian diffusion at that horizon?

## Data

- Series: DGS10, market yield on US Treasury securities at 10-year constant maturity, quoted in percent per annum, daily (business days).
- Source: Board of Governors of the Federal Reserve System (H.15), retrieved via FRED, Federal Reserve Bank of St. Louis. Series page: https://fred.stlouisfed.org/series/DGS10
- Sample used here: 6 March 2007 to 5 September 2024. The raw file has 4,568 rows; 186 rows carry FRED's `.` missing-value marker (holidays and non-publication days) and are dropped, leaving 4,382 observations.
- Split: chronological at 1 January 2021. Training (calibration) sample: 3,461 observations, 2007-2020. Test sample: 921 observations, 4 January 2021 to 5 September 2024.
- The CSV is not committed to this repository. Run the download script below to recreate `data/DGS10.csv` with columns `DATE,IR`. The script defaults to the exact sample window above so the stored results can be reproduced; widening the window changes the sample and the numbers.

## Method

Both models describe the short rate $r_t$ (here proxied by the 10-year yield, in percent) with mean reversion speed $a$, long-run mean $b$, and volatility $\sigma$. The time step is fixed at $\Delta t = 1/252$ years for business-day data, ignoring weekend and holiday gaps.

**Vasicek (1977)** has Gaussian diffusion:

$$dr_t = a(b - r_t)\,dt + \sigma\,dW_t$$

Discretized, $\Delta r_t = (ab\Delta t) + (-a\Delta t)\,r_{t-1} + \varepsilon_t$, so OLS of yield changes on the lagged yield recovers $a$ and $b$ from the slope and intercept, and $\sigma$ from the residual variance divided by $\Delta t$. The one-step forecast mean uses the Euler step $r_{t-1} + a(b - r_{t-1})\Delta t$ with standard deviation $\sigma\sqrt{\Delta t}$.

**CIR (1985)** scales diffusion by the square root of the rate:

$$dr_t = a(b - r_t)\,dt + \sigma\sqrt{r_t}\,dW_t$$

Dividing the discretized equation by $\sqrt{r_{t-1}}$ gives a no-intercept regression of $\Delta r_t / \sqrt{r_{t-1}}$ on $\Delta t / \sqrt{r_{t-1}}$ and $-\Delta t\sqrt{r_{t-1}}$, whose coefficients identify $ab$ and $a$; $\sigma$ again comes from the residual variance. Forecasts use the exact CIR conditional mean $r_{t-1}e^{-a\Delta t} + b(1 - e^{-a\Delta t})$ and the corresponding conditional variance.

Calibration uses the training sample only. Evaluation is rolling one-step-ahead: each test-day forecast conditions on the actual previous day's yield.

## Results

Calibrated parameters (training sample, yield in percent):

| Model | $a$ (mean reversion) | $b$ (long-run mean, %) | $\sigma$ (pp per sqrt-year) |
|---|---:|---:|---:|
| Vasicek | 0.5176 | 2.0751 | 0.9009 |
| CIR | 0.5356 | 2.0921 | 0.5890 |

One-step-ahead test performance (921 observations, 2021-2024):

| Model | MSE (pp^2) | RMSE (pp) | R^2 |
|---|---:|---:|---:|
| Vasicek | 0.004327 | 0.0658 | 0.996893 |
| CIR | 0.004327 | 0.0658 | 0.996893 |

The two models perform identically one step ahead at this precision: their MSEs differ only in the ninth significant figure. The notebook plots actual versus forecast yields and the Vasicek plus/minus one-standard-deviation band.

## Scope

Parameters calibrated on 2007-2020 are held fixed through the test period, the time step is a constant $\Delta t = 1/252$, and the 10-year yield is used as the short rate in a single chronological split.

## How to run

```bash
pip install -r requirements.txt
python scripts/download_dgs10.py
jupyter notebook vasicek_cir_interest_rate_forecasting.ipynb
```

Then run all cells top to bottom. The download script fetches DGS10 from FRED's public CSV endpoint (no API key) for 2007-03-06 to 2024-09-05 and writes `data/DGS10.csv`. Use `--start` and `--end` to change the window, noting that results will no longer match the table above. If FRED has revised historical values since the original download, small differences in the last decimal places are possible.

## Repository structure

```
.
├── vasicek_cir_interest_rate_forecasting.ipynb   # calibration, forecasting, evaluation, plots
├── data/
│   └── README.md                                 # data source, schema, expected file
├── scripts/
│   └── download_dgs10.py                         # fetch DGS10 from FRED into data/DGS10.csv
├── requirements.txt
└── README.md
```

## References

- Board of Governors of the Federal Reserve System. Market Yield on U.S. Treasury Securities at 10-Year Constant Maturity (DGS10), retrieved from FRED, Federal Reserve Bank of St. Louis. https://fred.stlouisfed.org/series/DGS10
- Vasicek, O. (1977). An equilibrium characterization of the term structure. *Journal of Financial Economics*, 5(2), 177-188.
- Cox, J. C., Ingersoll, J. E., & Ross, S. A. (1985). A theory of the term structure of interest rates. *Econometrica*, 53(2), 385-407.
