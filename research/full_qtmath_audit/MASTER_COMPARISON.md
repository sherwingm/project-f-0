# Full qtmath audit — detailed comparison

367 existing strategy/cell and screening rows; 341 computed. A row has separate 1x and 2x results. ₹500,000 base. These are research backtests, not verified live fills.

Liquidity screen is retrospective and requires exact positive-volume entry and exit marks; it is not a causal trading filter. Rows marked raw only have no valid liquidity comparison. Fees, exit execution and source coverage vary: see CSV notes and scripts. 2x on holding studies and Arms A/B is fixed-decision stress, not a changed-stop replay. PSR/DSR assume their statistical model and 10/50 are hypothetical trial counts, not established actual search size. Kelly is a mathematical output, not a sizing recommendation. Best regime is descriptive and may be based on limited data.

| Strategy | Existing cell | Mode | Trades 1x/2x | Annual 1x/2x | Sharpe 1x/2x | PSR 1x/2x | DSR10 1x/2x | DSR50 1x/2x | Max DD 1x/2x | Best regime 1x/2x | Half Kelly 1x/2x | Status |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---|
| Arm A | LIVE-CLOSE | raw | 140.00 / 140.00 | -34.1% / -42.3% | -0.92 / -1.06 | 11.3% / 8.2% | 0.3% / 0.2% | 0.0% / 0.0% | 58.6% / 61.9% | high / high | -125.1% / -133.8% | computed |
| Arm A | LIVE-CLOSE | volume | 80.00 / 80.00 | -52.4% / -57.6% | -2.88 / -2.96 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 62.7% / 66.2% | high / high | -788.8% / -759.8% | computed |
| Arm B | LIVE-CLOSE | raw | 55.00 / 55.00 | -6.3% / -8.1% | -0.48 / -0.60 | 25.7% / 20.5% | 1.2% / 0.8% | 0.2% / 0.1% | 20.9% / 22.4% | high / high | -181.8% / -224.3% | computed |
| Arm B | LIVE-CLOSE | volume | 31.00 / 31.00 | -11.4% / -12.2% | -1.57 / -1.65 | 1.8% / 1.3% | 0.0% / 0.0% | 0.0% / 0.0% | 19.1% / 20.4% | low / low | -1078.8% / -1116.9% | computed |
| Arm A+B deduplicated | LIVE-CLOSE | raw | 140.00 / 140.00 | -34.1% / -42.3% | -0.92 / -1.06 | 11.3% / 8.2% | 0.3% / 0.2% | 0.0% / 0.0% | 58.6% / 61.9% | high / high | -125.1% / -133.8% | computed |
| Arm A+B deduplicated | LIVE-CLOSE | volume | 80.00 / 80.00 | -52.4% / -57.6% | -2.88 / -2.96 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 62.7% / 66.2% | high / high | -788.8% / -759.8% | computed |
| G1-F | existing baseline | raw | 154.00 / 154.00 | 20.4% / 18.2% | 1.65 / 1.45 | 99.8% / 99.3% | 82.7% / 72.1% | 53.4% / 40.3% | 6.6% / 7.8% | low / low | 665.1% / 581.2% | computed |
| G1-F | existing baseline | volume | 154.00 / 154.00 | 20.4% / 18.2% | 1.65 / 1.45 | 99.8% / 99.3% | 82.7% / 72.1% | 53.4% / 40.3% | 6.6% / 7.8% | low / low | 665.1% / 581.2% | computed |
| NIFTY B1 | primary recorded | raw | 488.00 / 488.00 | -16.0% / -29.5% | -1.37 / -2.22 | 3.9% / 0.3% | 0.1% / 0.0% | 0.0% / 0.0% | 33.6% / 49.8% | high / low | -582.5% / -834.4% | computed |
| NIFTY B1 | primary recorded | volume | 488.00 / 488.00 | -16.0% / -29.5% | -1.37 / -2.22 | 3.9% / 0.3% | 0.1% / 0.0% | 0.0% / 0.0% | 33.6% / 49.8% | high / low | -582.5% / -834.4% | computed |
| NIFTY B2 | primary recorded | raw | 435.00 / 435.00 | -17.4% / -29.2% | -1.96 / -2.97 | 1.0% / 0.1% | 0.0% / 0.0% | 0.0% / 0.0% | 31.8% / 45.8% | low / low | -1102.3% / -1506.2% | computed |
| NIFTY B2 | primary recorded | volume | 435.00 / 435.00 | -17.4% / -29.2% | -1.96 / -2.97 | 1.0% / 0.1% | 0.0% / 0.0% | 0.0% / 0.0% | 31.8% / 45.8% | low / low | -1102.3% / -1506.2% | computed |
| NIFTY G1 | primary recorded | raw | 34.00 / 34.00 | -1.5% / -2.2% | -0.39 / -0.57 | 31.8% / 25.5% | 3.5% / 2.7% | 0.8% / 0.6% | 7.2% / 8.2% | low / low | -508.0% / -751.2% | computed |
| NIFTY G1 | primary recorded | volume | 34.00 / 34.00 | -1.5% / -2.2% | -0.39 / -0.57 | 31.8% / 25.5% | 3.5% / 2.7% | 0.8% / 0.6% | 7.2% / 8.2% | low / low | -508.0% / -751.2% | computed |
| NIFTY P4 | primary recorded | raw | 58.00 / 58.00 | -4.6% / -6.5% | -1.46 / -2.05 | 9.0% / 3.1% | 0.3% / 0.0% | 0.0% / 0.0% | 7.5% / 8.5% | high / high | -2316.0% / -3212.3% | computed |
| NIFTY P4 | primary recorded | volume | 58.00 / 58.00 | -4.6% / -6.5% | -1.46 / -2.05 | 9.0% / 3.1% | 0.3% / 0.0% | 0.0% / 0.0% | 7.5% / 8.5% | high / high | -2316.0% / -3212.3% | computed |
| S3_D3_1lot | primary | raw | 186.00 / 186.00 | -7.9% / -23.4% | -3.05 / -7.81 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 8.3% / 20.7% | high / high | -5861.1% / -13061.3% | computed |
| S3_D3_1lot | primary | volume | 186.00 / 186.00 | -7.9% / -23.4% | -3.05 / -7.81 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 8.3% / 20.7% | high / high | -5861.1% / -13061.3% | computed |
| S3_D3_5lot | primary | raw | 186.00 / 186.00 | -26.5% / -137.1% | -1.98 / -6.13 | 1.7% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 30.4% / 75.9% | high / high | -738.2% / -1370.2% | computed |
| S3_D3_5lot | primary | volume | 186.00 / 186.00 | -26.5% / -137.1% | -1.98 / -6.13 | 1.7% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 30.4% / 75.9% | high / high | -738.2% / -1370.2% | computed |
| S3_P1 | primary | raw | 37.00 / 37.00 | -3.3% / -5.4% | -1.43 / -2.16 | 7.5% / 1.0% | 0.1% / 0.0% | 0.0% / 0.0% | 3.4% / 5.2% | low / low | -3069.5% / -4329.5% | computed |
| S3_P1 | primary | volume | 37.00 / 37.00 | -3.3% / -5.4% | -1.43 / -2.16 | 7.5% / 1.0% | 0.1% / 0.0% | 0.0% / 0.0% | 3.4% / 5.2% | low / low | -3069.5% / -4329.5% | computed |
| S3_P2 | primary | raw | 52.00 / 52.00 | -3.2% / -4.5% | -1.38 / -1.95 | 9.5% / 3.2% | 0.2% / 0.0% | 0.0% / 0.0% | 3.3% / 4.5% | high / high | -3039.6% / -4235.9% | computed |
| S3_P2 | primary | volume | 52.00 / 52.00 | -3.2% / -4.5% | -1.38 / -1.95 | 9.5% / 3.2% | 0.2% / 0.0% | 0.0% / 0.0% | 3.3% / 4.5% | high / high | -3039.6% / -4235.9% | computed |
| S3_P2s | primary | raw | 51.00 / 51.00 | -0.6% / -2.7% | -0.33 / -1.55 | 37.2% / 7.1% | 3.0% / 0.1% | 0.5% / 0.0% | 1.7% / 3.2% | low / low | -982.6% / -4476.9% | computed |
| S3_P2s | primary | volume | 51.00 / 51.00 | -0.6% / -2.7% | -0.33 / -1.55 | 37.2% / 7.1% | 3.0% / 0.1% | 0.5% / 0.0% | 1.7% / 3.2% | low / low | -982.6% / -4476.9% | computed |
| S3_P6 | primary | raw | 51.00 / 51.00 | 1.1% / -0.2% | 0.47 / -0.10 | 67.0% / 46.1% | 14.9% / 4.5% | 4.4% / 0.8% | 2.1% / 2.6% | low / low | 999.8% / -203.7% | computed |
| S3_P6 | primary | volume | 51.00 / 51.00 | 1.1% / -0.2% | 0.47 / -0.10 | 67.0% / 46.1% | 14.9% / 4.5% | 4.4% / 0.8% | 2.1% / 2.6% | low / low | 999.8% / -203.7% | computed |
| S3_P7 | primary | raw | 51.00 / 51.00 | 2.3% / -1.6% | 0.20 / -0.13 | 57.6% / 44.6% | 9.0% / 4.1% | 2.2% / 0.7% | 11.6% / 13.2% | low / low | 86.2% / -56.0% | computed |
| S3_P7 | primary | volume | 51.00 / 51.00 | 2.3% / -1.6% | 0.20 / -0.13 | 57.6% / 44.6% | 9.0% / 4.1% | 2.2% / 0.7% | 11.6% / 13.2% | low / low | 86.2% / -56.0% | computed |
| S3_R1a_1lot | primary | raw | 50.00 / 50.00 | -1.4% / -2.9% | -0.47 / -0.94 | 31.6% / 15.9% | 1.8% / 0.4% | 0.2% / 0.0% | 3.2% / 3.5% | low / low | -784.1% / -1532.3% | computed |
| S3_R1a_1lot | primary | volume | 50.00 / 50.00 | -1.4% / -2.9% | -0.47 / -0.94 | 31.6% / 15.9% | 1.8% / 0.4% | 0.2% / 0.0% | 3.2% / 3.5% | low / low | -784.1% / -1532.3% | computed |
| S3_R1a_5lots | primary | raw | 50.00 / 50.00 | -2.3% / -5.7% | -0.15 / -0.36 | 44.1% / 35.6% | 4.1% / 2.4% | 0.7% / 0.3% | 15.1% / 15.9% | low / low | -48.3% / -115.8% | computed |
| S3_R1a_5lots | primary | volume | 50.00 / 50.00 | -2.3% / -5.7% | -0.15 / -0.36 | 44.1% / 35.6% | 4.1% / 2.4% | 0.7% / 0.3% | 15.1% / 15.9% | low / low | -48.3% / -115.8% | computed |
| S3_R1b | primary | raw | 49.00 / 49.00 | -4.3% / -5.6% | -1.60 / -2.07 | 8.9% / 4.4% | 0.4% / 0.1% | 0.1% / 0.0% | 4.7% / 5.9% | low / low | -2970.1% / -3804.9% | computed |
| S3_R1b | primary | volume | 49.00 / 49.00 | -4.3% / -5.6% | -1.60 / -2.07 | 8.9% / 4.4% | 0.4% / 0.1% | 0.1% / 0.0% | 4.7% / 5.9% | low / low | -2970.1% / -3804.9% | computed |
| S3_R1c | primary | raw | 49.00 / 49.00 | -13.2% / -18.2% | -0.81 / -1.07 | 19.3% / 11.9% | 0.5% / 0.2% | 0.0% / 0.0% | 18.7% / 21.5% | low / low | -249.8% / -317.2% | computed |
| S3_R1c | primary | volume | 49.00 / 49.00 | -13.2% / -18.2% | -0.81 / -1.07 | 19.3% / 11.9% | 0.5% / 0.2% | 0.0% / 0.0% | 18.7% / 21.5% | low / low | -249.8% / -317.2% | computed |
| S3_R1d_1lot | primary | raw | 187.00 / 187.00 | -9.9% / -27.3% | -3.72 / -8.87 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 9.8% / 23.8% | high / high | -7007.2% / -14437.9% | computed |
| S3_R1d_1lot | primary | volume | 186.00 / 186.00 | -9.9% / -27.2% | -3.73 / -8.84 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 9.8% / 23.7% | high / high | -7021.6% / -14387.2% | computed |
| S3_R1d_5lots | primary | raw | 187.00 / 187.00 | -38.9% / -225.1% | -2.81 / -7.47 | 0.2% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 36.3% / 89.9% | high / high | -1016.6% / -1239.1% | computed |
| S3_R1d_5lots | primary | volume | 186.00 / 186.00 | -39.1% / -222.6% | -2.82 / -7.47 | 0.2% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 36.4% / 89.6% | high / high | -1020.0% / -1252.4% | computed |
| S3_R2_B1 | primary | raw | 486.00 / 486.00 | -24.0% / -41.5% | -1.93 / -2.74 | 0.8% / 0.1% | 0.0% / 0.0% | 0.0% / 0.0% | 46.3% / 63.6% | low / low | -777.4% / -905.1% | computed |
| S3_R2_B1 | primary | volume | 483.00 / 483.00 | -23.6% / -40.7% | -1.91 / -2.72 | 0.9% / 0.1% | 0.0% / 0.0% | 0.0% / 0.0% | 45.7% / 62.9% | low / low | -776.6% / -912.8% | computed |
| S3_R2_G1 | primary | raw | 35.00 / 35.00 | -1.2% / -1.9% | -0.44 / -0.71 | 27.5% / 17.2% | 1.8% / 0.8% | 0.3% / 0.1% | 5.8% / 6.8% | low / low | -809.2% / -1309.9% | computed |
| S3_R2_G1 | primary | volume | 35.00 / 35.00 | -1.2% / -1.9% | -0.44 / -0.71 | 27.5% / 17.2% | 1.8% / 0.8% | 0.3% / 0.1% | 5.8% / 6.8% | low / low | -809.2% / -1309.9% | computed |
| S3_E1 | primary | raw | 31.00 / 31.00 | -2.1% / -3.4% | -0.38 / -0.60 | 31.2% / 23.3% | 2.8% / 1.9% | 0.6% / 0.4% | 10.0% / 11.7% | high / high | -343.2% / -531.2% | computed |
| S3_E1 | primary | volume | 31.00 / 31.00 | -2.1% / -3.4% | -0.38 / -0.60 | 31.2% / 23.3% | 2.8% / 1.9% | 0.6% / 0.4% | 10.0% / 11.7% | high / high | -343.2% / -531.2% | computed |
| S3_P3 | primary | raw | 49.00 / 49.00 | -0.5% / -3.0% | -0.36 / -2.09 | 35.6% / 1.0% | 2.4% / 0.0% | 0.4% / 0.0% | 1.3% / 3.2% | low / low | -1309.8% / -7180.6% | computed |
| S3_P3 | primary | volume | 49.00 / 49.00 | -0.5% / -3.0% | -0.36 / -2.09 | 35.6% / 1.0% | 2.4% / 0.0% | 0.4% / 0.0% | 1.3% / 3.2% | low / low | -1309.8% / -7180.6% | computed |
| S3_Q1 | primary | raw | 34.00 / 34.00 | -3.2% / -4.4% | -0.50 / -0.68 | 24.2% / 16.9% | 1.2% / 0.6% | 0.2% / 0.1% | 12.3% / 14.3% | low / low | -387.7% / -525.4% | computed |
| S3_Q1 | primary | volume | 34.00 / 34.00 | -3.2% / -4.4% | -0.50 / -0.68 | 24.2% / 16.9% | 1.2% / 0.6% | 0.2% / 0.1% | 12.3% / 14.3% | low / low | -387.7% / -525.4% | computed |
| S3_R2_E1 | primary | raw | 31.00 / 31.00 | -0.8% / -2.0% | -0.13 / -0.31 | 43.2% / 34.4% | 4.6% / 3.4% | 0.9% / 0.7% | 9.2% / 10.8% | high / high | -97.9% / -241.5% | computed |
| S3_R2_E1 | primary | volume | 27.00 / 27.00 | -2.1% / -3.2% | -0.38 / -0.57 | 31.9% / 25.7% | 3.4% / 2.7% | 0.8% / 0.6% | 7.7% / 9.2% | high / high | -344.3% / -504.0% | computed |
| S3_R2_Q1 | primary | raw | 31.00 / 31.00 | -4.7% / -5.9% | -0.90 / -1.10 | 10.1% / 5.7% | 0.2% / 0.1% | 0.0% / 0.0% | 14.3% / 16.1% | high / high | -848.0% / -1035.7% | computed |
| S3_R2_Q1 | primary | volume | 25.00 / 25.00 | -8.2% / -9.1% | -1.71 / -1.89 | 0.5% / 0.2% | 0.0% / 0.0% | 0.0% / 0.0% | 17.7% / 19.2% | high / high | -1797.0% / -1962.2% | computed |
| S3_V1 | primary | raw | 51.00 / 51.00 | -11.5% / -15.8% | -0.30 / -0.40 | 38.1% / 34.2% | 3.2% / 2.5% | 0.5% / 0.4% | 33.4% / 36.3% | low / low | -39.0% / -51.2% | computed |
| S3_V1 | primary | volume | 51.00 / 51.00 | -11.5% / -15.8% | -0.30 / -0.40 | 38.1% / 34.2% | 3.2% / 2.5% | 0.5% / 0.4% | 33.4% / 36.3% | low / low | -39.0% / -51.2% | computed |
| S3_L1 | primary | raw | 29.00 / 29.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| S3_L1 | primary | volume | 29.00 / 29.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| S3_X1 | primary | raw | 142.00 / 142.00 | -3.1% / -4.0% | -0.67 / -0.87 | 15.5% / 10.1% | 0.7% / 0.4% | 0.1% / 0.0% | 14.3% / 16.3% | high / high | -734.9% / -930.6% | computed |
| S3_X1 | primary | volume | 142.00 / 142.00 | -3.1% / -4.0% | -0.67 / -0.87 | 15.5% / 10.1% | 0.7% / 0.4% | 0.1% / 0.0% | 14.3% / 16.3% | high / high | -734.9% / -930.6% | computed |
| R01 | fade0.5 | raw | 145.00 / 145.00 | -4.0% / -10.2% | -0.26 / -0.63 | 35.3% / 18.1% | 2.6% / 0.7% | 0.4% / 0.1% | 16.6% / 24.0% | low / low | -83.8% / -193.7% | computed; in-process qtmath CLI; discovery sample only |
| R01 | fade0.75 | raw | 75.00 / 75.00 | -12.3% / -15.9% | -0.93 / -1.16 | 9.6% / 5.3% | 0.2% / 0.1% | 0.0% / 0.0% | 27.6% / 32.3% | low / low | -355.4% / -425.4% | computed; in-process qtmath CLI; discovery sample only |
| R01 | fade1.0 | raw | 42.00 / 42.00 | -12.3% / -14.3% | -1.28 / -1.45 | 2.4% / 1.1% | 0.0% / 0.0% | 0.0% / 0.0% | 24.8% / 27.3% | low / low | -667.3% / -735.6% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop0_skip0 | raw | 145.00 / 145.00 | -4.9% / -11.3% | -0.33 / -0.72 | 31.2% / 14.4% | 1.9% / 0.4% | 0.3% / 0.0% | 26.1% / 34.6% | low / low | -111.8% / -227.2% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop0_skip1 | raw | 121.00 / 121.00 | -8.7% / -14.3% | -0.60 / -0.95 | 18.7% / 7.9% | 0.7% / 0.1% | 0.1% / 0.0% | 27.1% / 35.3% | low / low | -209.0% / -312.6% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop1_skip0 | raw | 145.00 / 145.00 | -0.5% / -6.2% | -0.07 / -0.76 | 46.0% / 15.6% | 4.9% / 0.7% | 0.9% / 0.1% | 8.7% / 18.1% | low / low | -44.4% / -460.6% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop1_skip1 | raw | 121.00 / 121.00 | -0.1% / -4.7% | -0.01 / -0.60 | 49.5% / 20.8% | 5.6% / 1.2% | 1.1% / 0.2% | 7.9% / 15.2% | low / low | -6.2% / -385.0% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop0_skip0 | raw | 75.00 / 75.00 | 6.2% / 3.7% | 0.61 / 0.36 | 81.2% / 70.0% | 25.1% / 15.0% | 8.6% / 4.2% | 13.3% / 15.1% | high / low | 303.8% / 176.3% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop0_skip1 | raw | 65.00 / 65.00 | 3.1% / 0.8% | 0.31 / 0.08 | 67.4% / 54.8% | 13.3% / 7.4% | 3.5% / 1.6% | 15.4% / 17.0% | low / low | 155.1% / 40.8% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop1_skip0 | raw | 75.00 / 75.00 | 5.8% / 3.3% | 0.91 / 0.52 | 94.7% / 79.9% | 38.8% / 18.4% | 12.9% / 4.7% | 6.0% / 7.5% | high / low | 721.0% / 401.5% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop1_skip1 | raw | 65.00 / 65.00 | 6.0% / 3.9% | 0.95 / 0.61 | 95.7% / 84.4% | 41.5% / 22.2% | 14.1% / 6.0% | 5.8% / 7.2% | high / low | 758.6% / 479.9% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop0_skip0 | raw | 42.00 / 42.00 | 7.8% / 6.5% | 1.04 / 0.87 | 94.7% / 90.7% | 47.9% / 37.5% | 21.3% / 14.7% | 5.6% / 6.5% | high / high | 695.2% / 578.3% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop0_skip1 | raw | 39.00 / 39.00 | 7.4% / 6.1% | 0.99 / 0.83 | 93.8% / 89.7% | 45.0% / 35.4% | 19.2% / 13.5% | 5.2% / 5.9% | high / high | 670.4% / 559.3% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop1_skip0 | raw | 42.00 / 42.00 | 5.4% / 4.1% | 0.98 / 0.73 | 97.0% / 90.2% | 42.7% / 27.2% | 13.5% / 7.3% | 4.0% / 4.6% | high / high | 882.8% / 660.3% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop1_skip1 | raw | 39.00 / 39.00 | 5.6% / 4.3% | 1.01 / 0.79 | 97.5% / 92.0% | 45.2% / 30.2% | 14.7% / 8.4% | 4.0% / 4.6% | high / high | 913.6% / 709.4% | computed; in-process qtmath CLI; discovery sample only |
| R01 | fade0.5 | raw | 186.00 / 186.00 | 0.5% / -8.0% | 0.03 / -0.36 | 51.5% / 29.6% | 6.2% / 1.7% | 1.3% / 0.2% | 18.4% / 29.5% | low / low | 6.3% / -83.4% | computed; in-process qtmath CLI; discovery sample only |
| R01 | fade0.75 | raw | 105.00 / 105.00 | -7.9% / -13.4% | -0.39 / -0.63 | 28.3% / 17.9% | 1.6% / 0.6% | 0.2% / 0.1% | 27.6% / 31.5% | low / low | -98.4% / -149.5% | computed; in-process qtmath CLI; discovery sample only |
| R01 | fade1.0 | raw | 64.00 / 64.00 | -11.9% / -15.4% | -0.72 / -0.90 | 14.4% / 9.0% | 0.4% / 0.2% | 0.0% / 0.0% | 27.4% / 32.3% | low / low | -217.0% / -260.7% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop0_skip0 | raw | 186.00 / 186.00 | -13.2% / -24.9% | -0.50 / -0.82 | 23.2% / 11.6% | 1.1% / 0.3% | 0.1% / 0.0% | 45.5% / 56.7% | high / high | -94.9% / -134.8% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop0_skip1 | raw | 142.00 / 142.00 | -5.8% / -13.1% | -0.27 / -0.57 | 34.5% / 20.2% | 2.4% / 0.8% | 0.4% / 0.1% | 28.9% / 38.9% | high / high | -63.6% / -123.4% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop1_skip0 | raw | 186.00 / 186.00 | 4.6% / -3.1% | 0.33 / -0.21 | 69.0% / 38.2% | 13.1% / 3.2% | 3.2% / 0.6% | 12.5% / 23.6% | high / high | 118.4% / -70.2% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop1_skip1 | raw | 142.00 / 142.00 | 5.8% / 0.2% | 0.45 / 0.02 | 75.3% / 51.0% | 17.0% / 6.0% | 4.6% / 1.2% | 12.4% / 16.9% | high / high | 173.4% / 6.5% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop0_skip0 | raw | 105.00 / 105.00 | 1.7% / -2.7% | 0.10 / -0.15 | 55.8% / 41.3% | 7.7% / 3.6% | 1.7% / 0.6% | 26.9% / 31.3% | high / high | 29.1% / -42.1% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop0_skip1 | raw | 85.00 / 85.00 | 0.4% / -3.2% | 0.03 / -0.20 | 51.7% / 38.7% | 6.3% / 3.1% | 1.3% / 0.5% | 20.8% / 24.3% | high / high | 9.3% / -61.1% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop1_skip0 | raw | 105.00 / 105.00 | 9.6% / 5.9% | 0.86 / 0.51 | 91.5% / 78.5% | 36.8% / 19.5% | 13.6% / 5.5% | 8.3% / 13.4% | high / high | 389.4% / 226.2% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop1_skip1 | raw | 85.00 / 85.00 | 8.0% / 4.9% | 0.76 / 0.46 | 88.4% / 75.7% | 30.7% / 17.2% | 10.4% / 4.7% | 10.2% / 13.8% | high / high | 358.2% / 211.4% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop0_skip0 | raw | 64.00 / 64.00 | 6.8% / 4.4% | 0.50 / 0.32 | 77.3% / 68.3% | 19.8% / 13.4% | 6.0% / 3.5% | 17.4% / 19.3% | high / high | 187.9% / 118.0% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop0_skip1 | raw | 54.00 / 54.00 | 5.3% / 3.3% | 0.43 / 0.26 | 74.0% / 65.2% | 17.0% / 11.6% | 4.8% / 2.9% | 12.0% / 13.4% | high / high | 174.6% / 105.3% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop1_skip0 | raw | 64.00 / 64.00 | 8.9% / 6.6% | 0.85 / 0.62 | 91.2% / 83.4% | 35.7% / 24.1% | 12.9% / 7.4% | 8.4% / 9.1% | high / high | 403.0% / 293.5% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop1_skip1 | raw | 54.00 / 54.00 | 8.0% / 6.1% | 0.81 / 0.61 | 90.1% / 82.9% | 33.4% / 23.4% | 11.6% / 7.1% | 9.3% / 10.6% | high / high | 404.1% / 302.1% | computed; in-process qtmath CLI; discovery sample only |
| R01 | fade0.5 | raw | 144.00 / 144.00 | -8.9% / -15.8% | -0.50 / -0.83 | 23.3% / 11.5% | 1.1% / 0.3% | 0.1% / 0.0% | 28.0% / 36.0% | low / low | -140.6% / -218.3% | computed; in-process qtmath CLI; discovery sample only |
| R01 | fade0.75 | raw | 71.00 / 71.00 | -4.3% / -7.2% | -0.35 / -0.57 | 30.5% / 20.6% | 2.0% / 0.9% | 0.3% / 0.1% | 15.5% / 20.7% | high / high | -143.6% / -225.5% | computed; in-process qtmath CLI; discovery sample only |
| R01 | fade1.0 | raw | 35.00 / 35.00 | -6.1% / -7.5% | -0.79 / -0.96 | 11.1% / 6.6% | 0.2% / 0.1% | 0.0% / 0.0% | 16.4% / 18.2% | low / low | -514.0% / -607.4% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop0_skip0 | raw | 144.00 / 144.00 | 0.0% / -5.5% | 0.00 / -0.36 | 50.2% / 29.8% | 5.8% / 1.8% | 1.2% / 0.2% | 18.0% / 23.5% | high / low | 1.0% / -118.5% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop0_skip1 | raw | 123.00 / 123.00 | -3.1% / -8.1% | -0.21 / -0.54 | 37.7% / 21.4% | 3.0% / 0.9% | 0.5% / 0.1% | 18.2% / 24.0% | low / low | -74.6% / -180.4% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop1_skip0 | raw | 144.00 / 144.00 | 3.7% / -1.4% | 0.42 / -0.15 | 74.3% / 41.3% | 15.5% / 3.9% | 3.9% / 0.7% | 10.1% / 12.3% | low / low | 239.6% / -84.0% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.5_stop1_skip1 | raw | 123.00 / 123.00 | 3.5% / -0.8% | 0.41 / -0.10 | 73.9% / 44.5% | 15.1% / 4.5% | 3.8% / 0.9% | 10.3% / 13.1% | low / low | 242.5% / -54.7% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop0_skip0 | raw | 71.00 / 71.00 | 0.3% / -2.3% | 0.03 / -0.20 | 51.7% / 38.3% | 6.3% / 3.0% | 1.3% / 0.5% | 15.8% / 19.0% | low / low | 13.0% / -88.1% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop0_skip1 | raw | 59.00 / 59.00 | -1.8% / -4.1% | -0.17 / -0.38 | 39.9% / 28.7% | 3.3% / 1.5% | 0.5% / 0.2% | 14.4% / 17.1% | low / low | -82.3% / -175.0% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop1_skip0 | raw | 71.00 / 71.00 | 4.1% / 1.7% | 0.64 / 0.26 | 85.0% / 65.5% | 24.0% / 10.9% | 6.9% / 2.5% | 9.5% / 11.6% | low / low | 494.4% / 200.2% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap0.75_stop1_skip1 | raw | 59.00 / 59.00 | 2.4% / 0.4% | 0.40 / 0.06 | 73.5% / 53.8% | 14.5% / 6.7% | 3.5% / 1.4% | 11.7% / 13.6% | low / low | 327.7% / 51.4% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop0_skip0 | raw | 35.00 / 35.00 | 3.6% / 2.4% | 0.54 / 0.36 | 79.4% / 70.6% | 20.9% / 14.4% | 6.2% / 3.8% | 7.6% / 8.4% | high / high | 406.1% / 270.7% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop0_skip1 | raw | 33.00 / 33.00 | 3.6% / 2.5% | 0.56 / 0.39 | 80.4% / 72.0% | 21.7% / 15.2% | 6.5% / 4.0% | 5.9% / 6.6% | high / high | 436.6% / 301.0% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop1_skip0 | raw | 35.00 / 35.00 | 1.6% / 0.3% | 0.37 / 0.08 | 72.2% / 54.8% | 13.2% / 7.0% | 3.0% / 1.4% | 5.3% / 6.5% | high / high | 440.9% / 95.6% | computed; in-process qtmath CLI; discovery sample only |
| R01 | gap1.0_stop1_skip1 | raw | 33.00 / 33.00 | 2.0% / 0.9% | 0.48 / 0.20 | 78.1% / 62.2% | 16.5% / 9.2% | 4.0% / 2.0% | 5.3% / 6.5% | high / high | 570.7% / 242.0% | computed; in-process qtmath CLI; discovery sample only |
| R02 | intraday_all | raw | 541.00 / — | -24.0% / — | -0.27 / — | 34.8% / — | 2.4% / — | 0.4% / — | 92.4% / — | high / nan | -14.7% / — | equity exhausted |
| R02 | intraday_prevup | raw | 278.00 / 278.00 | 2.4% / -8.8% | 0.14 / -0.47 | 58.2% / 24.2% | 8.6% / 1.1% | 1.9% / 0.1% | 16.0% / 29.2% | high / high | 41.8% / -127.2% | computed; in-process qtmath CLI; discovery sample only |
| R02 | intraday_vixhigh | raw | 180.00 / 180.00 | -23.2% / -35.4% | -0.94 / -1.27 | 8.2% / 3.0% | 0.1% / 0.0% | 0.0% / 0.0% | 45.3% / 59.1% | low / low | -190.9% / -226.6% | computed; in-process qtmath CLI; discovery sample only |
| R02 | intraday_vixlow | raw | 180.00 / 180.00 | 2.0% / -5.2% | 0.19 / -0.45 | 60.8% / 25.0% | 9.8% / 1.2% | 2.3% / 0.1% | 13.2% / 23.2% | high / high | 89.0% / -199.1% | computed; in-process qtmath CLI; discovery sample only |
| R02 | intraday_all | raw | 541.00 / — | -20.5% / — | -0.28 / — | 33.9% / — | 2.3% / — | 0.4% / — | 81.5% / — | high / nan | -19.6% / — | equity exhausted |
| R02 | intraday_prevup | raw | 289.00 / 289.00 | -7.5% / -24.9% | -0.28 / -0.77 | 34.1% / 13.3% | 2.4% / 0.4% | 0.4% / 0.0% | 39.5% / 60.5% | high / high | -52.3% / -117.8% | computed; in-process qtmath CLI; discovery sample only |
| R02 | intraday_vixhigh | raw | 180.00 / 180.00 | -4.6% / -13.4% | -0.18 / -0.47 | 39.7% / 24.6% | 3.3% / 1.2% | 0.6% / 0.2% | 33.5% / 45.5% | low / low | -34.8% / -82.4% | computed; in-process qtmath CLI; discovery sample only |
| R02 | intraday_vixlow | raw | 180.00 / 180.00 | -4.8% / -14.6% | -0.28 / -0.75 | 33.9% / 13.7% | 2.4% / 0.4% | 0.4% / 0.0% | 29.4% / 43.6% | high / high | -84.2% / -195.0% | computed; in-process qtmath CLI; discovery sample only |
| R02 | intraday_all | raw | 541.00 / — | -23.5% / — | -0.29 / — | 33.6% / — | 2.3% / — | 0.3% / — | 89.6% / — | high / nan | -17.6% / — | equity exhausted |
| R02 | intraday_prevup | raw | 285.00 / 285.00 | -1.6% / -14.1% | -0.08 / -0.66 | 45.2% / 16.3% | 4.5% / 0.5% | 0.8% / 0.1% | 24.1% / 39.5% | high / high | -22.0% / -155.9% | computed; in-process qtmath CLI; discovery sample only |
| R02 | intraday_vixhigh | raw | 180.00 / 180.00 | -21.3% / -32.7% | -0.84 / -1.14 | 10.9% / 4.7% | 0.2% / 0.1% | 0.0% / 0.0% | 43.8% / 56.8% | low / low | -164.8% / -199.4% | computed; in-process qtmath CLI; discovery sample only |
| R02 | intraday_vixlow | raw | 180.00 / 180.00 | 2.4% / -4.6% | 0.22 / -0.39 | 62.6% / 28.4% | 10.6% / 1.5% | 2.6% / 0.2% | 12.5% / 22.9% | high / high | 100.1% / -162.2% | computed; in-process qtmath CLI; discovery sample only |
| R03 | ib_stop_mid | raw | 489.00 / 489.00 | 2.3% / -19.5% | 0.16 / -1.07 | 59.1% / 7.0% | 8.7% / 0.2% | 1.9% / 0.0% | 16.8% / 46.9% | low / low | 53.0% / -296.6% | computed; in-process qtmath CLI; discovery sample only |
| R03 | ib_stop_other | raw | 489.00 / 489.00 | 1.3% / -21.1% | 0.07 / -0.95 | 54.2% / 8.8% | 7.1% / 0.2% | 1.5% / 0.0% | 17.6% / 48.5% | low / low | 20.2% / -214.5% | computed; in-process qtmath CLI; discovery sample only |
| R03 | sweep_both | raw | 137.00 / 137.00 | -5.1% / -11.2% | -1.34 / -2.72 | 6.9% / 0.5% | 0.4% / 0.0% | 0.1% / 0.0% | 11.6% / 22.1% | low / high | -1760.0% / -3300.2% | computed; in-process qtmath CLI; discovery sample only |
| R03 | sweep_high | raw | 79.00 / 79.00 | -1.9% / -5.1% | -0.59 / -1.49 | 23.1% / 5.5% | 1.9% / 0.3% | 0.4% / 0.1% | 6.0% / 10.5% | low / high | -894.7% / -2162.6% | computed; in-process qtmath CLI; discovery sample only |
| R03 | sweep_low | raw | 58.00 / 58.00 | -3.1% / -5.4% | -1.65 / -2.66 | 7.7% / 1.5% | 0.9% / 0.1% | 0.3% / 0.0% | 8.3% / 12.5% | low / high | -4469.2% / -6539.4% | computed; in-process qtmath CLI; discovery sample only |
| R03 | ib_stop_mid | raw | 485.00 / 485.00 | -2.6% / -32.3% | -0.12 / -1.06 | 43.2% / 6.9% | 4.1% / 0.1% | 0.7% / 0.0% | 28.3% / 59.6% | low / low | -26.1% / -174.6% | computed; in-process qtmath CLI; discovery sample only |
| R03 | ib_stop_other | raw | 485.00 / 485.00 | -10.2% / -45.5% | -0.30 / -0.80 | 32.9% / 12.8% | 2.3% / 0.4% | 0.3% / 0.0% | 55.5% / 79.6% | low / low | -45.1% / -70.1% | computed; in-process qtmath CLI; discovery sample only |
| R03 | sweep_both | raw | 130.00 / 130.00 | -2.4% / -8.7% | -0.50 / -1.70 | 25.2% / 2.4% | 1.7% / 0.1% | 0.3% / 0.0% | 10.6% / 21.1% | low / high | -526.6% / -1664.2% | computed; in-process qtmath CLI; discovery sample only |
| R03 | sweep_high | raw | 78.00 / 78.00 | -0.6% / -4.2% | -0.19 / -1.19 | 39.3% / 7.2% | 3.7% / 0.3% | 0.7% / 0.0% | 3.3% / 10.0% | low / high | -287.2% / -1684.0% | computed; in-process qtmath CLI; discovery sample only |
| R03 | sweep_low | raw | 52.00 / 52.00 | -1.7% / -4.1% | -0.51 / -1.19 | 26.0% / 9.5% | 2.3% / 0.6% | 0.5% / 0.1% | 8.6% / 12.3% | low / low | -777.6% / -1728.1% | computed; in-process qtmath CLI; discovery sample only |
| R03 | ib_stop_mid | raw | 490.00 / 490.00 | -1.8% / -26.0% | -0.11 / -1.30 | 43.6% / 3.8% | 4.2% / 0.1% | 0.8% / 0.0% | 21.2% / 51.7% | low / high | -35.0% / -325.7% | computed; in-process qtmath CLI; discovery sample only |
| R03 | ib_stop_other | raw | 490.00 / 490.00 | -3.1% / -28.4% | -0.15 / -1.11 | 41.1% / 5.8% | 3.6% / 0.1% | 0.6% / 0.0% | 19.9% / 55.2% | low / low | -38.4% / -216.6% | computed; in-process qtmath CLI; discovery sample only |
| R03 | sweep_both | raw | 147.00 / 147.00 | -10.2% / -17.5% | -2.83 / -4.35 | 1.2% / 0.1% | 0.1% / 0.0% | 0.0% / 0.0% | 20.7% / 31.9% | low / high | -3928.5% / -5385.4% | computed; in-process qtmath CLI; discovery sample only |
| R03 | sweep_high | raw | 75.00 / 75.00 | -5.9% / -9.2% | -2.60 / -3.59 | 4.3% / 0.9% | 0.8% / 0.1% | 0.3% / 0.0% | 11.9% / 17.9% | high / high | -5770.0% / -7047.5% | computed; in-process qtmath CLI; discovery sample only |
| R03 | sweep_low | raw | 72.00 / 72.00 | -3.8% / -6.8% | -1.40 / -2.34 | 8.7% / 2.1% | 0.8% / 0.1% | 0.2% / 0.0% | 9.1% / 14.5% | low / low | -2597.7% / -4045.5% | computed; in-process qtmath CLI; discovery sample only |
| R04 | st_adx25 | raw | 179.00 / 179.00 | 6.4% / 0.3% | 0.82 / 0.03 | 90.6% / 51.9% | 34.3% / 6.3% | 12.1% / 1.3% | 7.7% / 11.4% | low / low | 524.1% / 19.5% | computed; in-process qtmath CLI; discovery sample only |
| R04 | st_all | raw | 349.00 / 349.00 | 1.3% / -13.4% | 0.12 / -1.11 | 57.2% / 6.4% | 8.0% / 0.1% | 1.7% / 0.0% | 11.5% / 28.2% | high / high | 59.4% / -462.0% | computed; in-process qtmath CLI; discovery sample only |
| R04 | st_adx25 | raw | 150.00 / 150.00 | 1.4% / -5.1% | 0.12 / -0.41 | 57.3% / 28.0% | 8.0% / 1.8% | 1.7% / 0.3% | 16.8% / 22.9% | high / low | 53.8% / -165.1% | computed; in-process qtmath CLI; discovery sample only |
| R04 | st_all | raw | 303.00 / 303.00 | -6.1% / -23.7% | -0.40 / -1.28 | 28.4% / 3.9% | 1.7% / 0.1% | 0.3% / 0.0% | 26.0% / 47.3% | low / low | -129.5% / -343.9% | computed; in-process qtmath CLI; discovery sample only |
| R04 | st_adx25 | raw | 187.00 / 187.00 | 4.6% / -2.1% | 0.56 / -0.23 | 80.7% / 36.8% | 21.5% / 3.0% | 6.4% / 0.5% | 11.2% / 16.5% | low / low | 342.6% / -132.0% | computed; in-process qtmath CLI; discovery sample only |
| R04 | st_all | raw | 352.00 / 352.00 | -1.9% / -17.9% | -0.17 / -1.37 | 40.0% / 3.0% | 3.5% / 0.0% | 0.6% / 0.0% | 16.7% / 35.2% | low / low | -78.7% / -524.9% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k2.5_rsi0 | raw | 343.00 / 343.00 | -30.5% / -65.8% | -3.30 / -5.25 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 49.1% / 76.4% | high / high | -1778.1% / -2092.5% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k2.5_rsi1 | raw | 7.00 / 7.00 | -0.5% / -0.8% | -0.28 / -0.42 | 31.3% / 21.4% | 1.0% / 0.2% | 0.1% / 0.0% | 2.5% / 2.6% | low / low | -749.3% / -1078.0% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k3.0_rsi0 | raw | 159.00 / 159.00 | -6.8% / -14.2% | -1.23 / -2.39 | 3.3% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 14.2% / 26.9% | high / high | -1112.1% / -2013.5% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k3.0_rsi1 | raw | 2.00 / 2.00 | -0.6% / -0.7% | -0.34 / -0.37 | 27.7% / 25.0% | 0.7% / 0.4% | 0.0% / 0.0% | 2.5% / 2.6% | low / low | -890.2% / -960.9% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k2.5_rsi0 | raw | 402.00 / 402.00 | -34.9% / -106.1% | -2.65 / -3.90 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 55.5% / 91.3% | high / high | -1003.4% / -716.6% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k2.5_rsi1 | raw | 13.00 / 13.00 | 0.5% / -0.1% | 0.15 / -0.03 | 58.7% / 48.2% | 8.8% / 5.2% | 2.0% / 1.0% | 3.6% / 4.2% | low / low | 248.0% / -50.7% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k3.0_rsi0 | raw | 238.00 / 238.00 | -32.2% / -59.0% | -2.93 / -4.10 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 50.8% / 72.6% | low / low | -1329.0% / -1422.7% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k3.0_rsi1 | raw | 4.00 / 4.00 | 0.8% / 0.6% | 0.44 / 0.35 | 75.9% / 70.3% | 15.9% / 13.6% | 4.0% / 3.4% | 1.3% / 1.5% | high / high | 1306.1% / 1049.7% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k2.5_rsi0 | raw | 339.00 / 339.00 | -30.1% / -63.9% | -2.94 / -4.76 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 48.7% / 75.6% | low / low | -1441.8% / -1775.0% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k2.5_rsi1 | raw | 5.00 / 5.00 | 0.4% / 0.2% | 0.61 / 0.35 | 87.6% / 71.5% | 19.0% / 12.2% | 3.7% / 2.6% | 0.5% / 0.6% | high / high | 4636.2% / 2826.0% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k3.0_rsi0 | raw | 151.00 / 151.00 | -8.4% / -15.6% | -1.49 / -2.58 | 1.3% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 17.3% / 29.1% | high / high | -1325.8% / -2127.6% | computed; in-process qtmath CLI; discovery sample only |
| R05 | mr_k3.0_rsi1 | raw | 2.00 / 2.00 | 0.8% / 0.7% | 0.84 / 0.82 | 99.7% / 99.6% | 22.7% / 20.4% | 1.1% / 0.9% | 0.0% / 0.0% | high / high | 4645.0% / 4860.7% | computed; in-process qtmath CLI; discovery sample only |
| R13 | NIFTY50/im_agree | raw | 285.00 / 285.00 | -1.2% / -13.7% | -0.23 / -2.27 | 36.8% / 0.0% | 2.7% / 0.0% | 0.4% / 0.0% | 11.7% / 27.6% | high / high | -214.3% / -1891.9% | computed; in-process qtmath CLI; discovery sample only |
| R13 | NIFTY50/im_all | raw | 541.00 / 541.00 | -20.5% / -72.7% | -2.09 / -4.57 | 0.1% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 39.1% / 80.9% | low / high | -1060.3% / -1434.8% | computed; in-process qtmath CLI; discovery sample only |
| R13 | NIFTY50/im_big | raw | 190.00 / 190.00 | -11.7% / -21.7% | -2.14 / -3.49 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 23.3% / 38.0% | low / low | -1949.6% / -2811.2% | computed; in-process qtmath CLI; discovery sample only |
| R13 | NIFTYBANK/im_agree | raw | 267.00 / 267.00 | 4.5% / -7.2% | 0.62 / -0.91 | 82.3% / 9.9% | 24.6% / 0.2% | 8.0% / 0.0% | 4.7% / 19.0% | high / high | 423.7% / -574.6% | computed; in-process qtmath CLI; discovery sample only |
| R13 | NIFTYBANK/im_all | raw | 541.00 / — | -30.8% / — | -2.12 / — | 0.1% / — | 0.0% / — | 0.0% / — | 53.5% / — | high / nan | -731.6% / — | equity exhausted |
| R13 | NIFTYBANK/im_big | raw | 219.00 / 219.00 | -22.2% / -39.9% | -2.49 / -3.78 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 39.0% / 58.2% | low / low | -1398.5% / -1793.3% | computed; in-process qtmath CLI; discovery sample only |
| R13 | SENSEX/im_agree | raw | 286.00 / 286.00 | -3.2% / -16.2% | -0.61 / -2.78 | 18.2% / 0.0% | 0.6% / 0.0% | 0.1% / 0.0% | 12.5% / 32.0% | high / high | -589.3% / -2378.5% | computed; in-process qtmath CLI; discovery sample only |
| R13 | SENSEX/im_all | raw | 541.00 / 541.00 | -23.6% / -82.0% | -2.68 / -5.35 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 43.0% / 84.2% | low / high | -1526.4% / -1745.2% | computed; in-process qtmath CLI; discovery sample only |
| R13 | SENSEX/im_big | raw | 192.00 / 192.00 | -8.6% / -17.9% | -1.66 / -3.09 | 0.8% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 18.4% / 33.2% | low / low | -1607.0% / -2666.8% | computed; in-process qtmath CLI; discovery sample only |
| R11 | logit_all | raw | 975.00 / 975.00 | 17.2% / 7.5% | 0.97 / 0.31 | 97.3% / 73.4% | 63.6% / 17.0% | 36.3% / 4.9% | 23.1% / 40.6% | high / low | 275.2% / 65.4% | computed; in-process qtmath CLI; discovery sample only |
| R11 | logit_conf | raw | 489.00 / 489.00 | 8.6% / 2.2% | 0.61 / 0.13 | 88.5% / 60.3% | 36.1% / 9.5% | 14.7% / 2.2% | 14.4% / 25.2% | low / low | 217.9% / 39.7% | computed; in-process qtmath CLI; discovery sample only |
| R11 | rf_all | raw | 975.00 / 975.00 | 18.1% / 8.8% | 1.04 / 0.38 | 98.1% / 77.7% | 68.7% / 20.5% | 41.3% / 6.3% | 13.8% / 19.4% | low / low | 298.7% / 83.5% | computed; in-process qtmath CLI; discovery sample only |
| R11 | rf_conf | raw | 457.00 / 457.00 | 11.9% / 6.5% | 0.95 / 0.45 | 97.1% / 81.6% | 62.2% / 24.8% | 34.7% / 8.3% | 12.9% / 17.0% | low / low | 381.8% / 158.2% | computed; in-process qtmath CLI; discovery sample only |
| R17 | mon_short | raw | 285.00 / 285.00 | -0.6% / -3.6% | -0.10 / -0.60 | 40.3% / 7.7% | 3.5% / 0.1% | 0.6% / 0.0% | 11.9% / 23.9% | high / high | -95.1% / -509.1% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_all | raw | 541.00 / 541.00 | 14.8% / -3.0% | 0.81 / -0.14 | 87.8% / 41.8% | 35.1% / 3.7% | 14.2% / 0.6% | 18.3% / 28.8% | high / high | 220.8% / -33.3% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_prevup | raw | 278.00 / 278.00 | 20.8% / 13.5% | 1.98 / 1.23 | 99.7% / 95.9% | 89.6% / 58.5% | 72.4% / 32.1% | 6.8% / 7.6% | high / high | 943.5% / 555.6% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_vixhigh | raw | 179.00 / 179.00 | 3.7% / -2.6% | 0.23 / -0.15 | 63.1% / 41.2% | 10.9% / 3.6% | 2.7% / 0.6% | 18.4% / 24.4% | high / low | 70.7% / -43.5% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_vixlow | raw | 180.00 / 180.00 | 5.3% / -1.4% | 0.68 / -0.16 | 84.3% / 40.5% | 28.3% / 3.5% | 10.1% / 0.6% | 11.4% / 17.6% | high / high | 445.7% / -98.2% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_all | raw | 541.00 / 541.00 | 9.4% / -15.3% | 0.39 / -0.52 | 71.6% / 22.3% | 16.0% / 1.0% | 4.5% / 0.1% | 24.2% / 44.1% | high / high | 81.6% / -87.6% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_prevup | raw | 289.00 / 289.00 | 21.9% / 13.4% | 1.58 / 0.91 | 98.8% / 90.5% | 76.3% / 40.5% | 51.4% / 17.6% | 14.6% / 15.6% | high / high | 568.6% / 308.8% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_vixhigh | raw | 179.00 / 179.00 | 1.1% / -6.6% | 0.05 / -0.31 | 53.1% / 32.5% | 6.8% / 2.1% | 1.4% / 0.3% | 24.0% / 31.6% | high / low | 13.6% / -71.6% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_vixlow | raw | 180.00 / 180.00 | 3.5% / -4.6% | 0.36 / -0.43 | 70.0% / 26.6% | 14.7% / 1.4% | 4.0% / 0.2% | 15.6% / 22.8% | high / high | 186.1% / -196.9% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_all | raw | 541.00 / 541.00 | 12.9% / -5.8% | 0.67 / -0.26 | 83.4% / 35.2% | 28.1% / 2.5% | 10.2% / 0.4% | 19.0% / 33.2% | high / high | 175.4% / -58.0% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_prevup | raw | 285.00 / 285.00 | 20.4% / 13.0% | 1.81 / 1.09 | 99.5% / 94.1% | 85.1% / 51.1% | 64.3% / 25.5% | 6.7% / 7.5% | high / high | 805.9% / 461.3% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_vixhigh | raw | 179.00 / 179.00 | 3.7% / -2.6% | 0.22 / -0.14 | 62.3% / 41.7% | 10.5% / 3.7% | 2.6% / 0.6% | 19.8% / 25.7% | high / low | 62.8% / -38.8% | computed; in-process qtmath CLI; discovery sample only |
| R02 | overnight_vixlow | raw | 180.00 / 180.00 | 3.1% / -3.8% | 0.37 / -0.42 | 70.7% / 27.0% | 15.2% / 1.4% | 4.2% / 0.2% | 14.9% / 21.3% | high / high | 223.2% / -228.3% | computed; in-process qtmath CLI; discovery sample only |
| R02b | NIFTY/overnight_all | raw | 938.00 / — | 2.8% / — | 0.05 / — | 53.8% / — | 7.0% / — | 1.5% / — | 90.1% / — | high / nan | 4.1% / — | equity exhausted |
| R02b | NIFTY/overnight_prevup | raw | 526.00 / 526.00 | -3.7% / -29.0% | -0.23 / -0.99 | 31.9% / 1.9% | 1.8% / 0.0% | 0.2% / 0.0% | 45.1% / 78.9% | low / low | -72.7% / -168.8% | computed; in-process qtmath CLI; discovery sample only |
| R02b | BANKNIFTY/overnight_all | raw | 938.00 / — | 70.3% / — | 0.45 / — | 85.8% / — | 21.0% / — | 5.0% / — | 98.2% / — | high / nan | 14.6% / — | equity exhausted |
| R02b | BANKNIFTY/overnight_prevup | raw | 492.00 / 492.00 | 0.2% / -16.5% | 0.01 / -0.38 | 50.5% / 22.3% | 5.9% / 0.9% | 1.2% / 0.1% | 49.5% / 77.8% | low / low | 1.5% / -44.4% | computed; in-process qtmath CLI; discovery sample only |
| R06 | long_straddle_all | raw | 244.00 / 244.00 | -39.6% / -78.9% | -3.27 / -5.65 | 4.6% / 1.2% | 0.6% / 0.2% | 0.2% / 0.1% | 33.4% / 55.0% | low / low | -1347.8% / -2020.9% | computed |
| R06 | long_straddle_all | volume | 244.00 / 244.00 | -39.6% / -78.9% | -3.27 / -5.65 | 4.6% / 1.2% | 0.6% / 0.2% | 0.2% / 0.1% | 33.4% / 55.0% | low / low | -1347.8% / -2020.9% | computed |
| R06 | long_straddle_vix | raw | 178.00 / 178.00 | -20.5% / -42.0% | -1.83 / -3.34 | 13.5% / 6.3% | 2.0% / 1.2% | 0.6% / 0.5% | 19.9% / 35.2% | low / low | -817.1% / -1326.2% | computed |
| R06 | long_straddle_vix | volume | 178.00 / 178.00 | -20.5% / -42.0% | -1.83 / -3.34 | 13.5% / 6.3% | 2.0% / 1.2% | 0.6% / 0.5% | 19.9% / 35.2% | low / low | -817.1% / -1326.2% | computed |
| R06 | long_straddle_vixvov | raw | 104.00 / 104.00 | -6.8% / -16.9% | -0.69 / -1.60 | 29.9% / 16.9% | 4.0% / 2.8% | 1.1% / 1.0% | 9.3% / 16.6% | low / low | -342.9% / -755.2% | computed |
| R06 | long_straddle_vixvov | volume | 104.00 / 104.00 | -6.8% / -16.9% | -0.69 / -1.60 | 29.9% / 16.9% | 4.0% / 2.8% | 1.1% / 1.0% | 9.3% / 16.6% | low / low | -342.9% / -755.2% | computed |
| R06 | short_fly_all | raw | 243.00 / 243.00 | -22.3% / -67.0% | -3.44 / -7.75 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 21.3% / 48.8% | low / high | -2656.6% / -4480.7% | computed |
| R06 | short_fly_all | volume | 243.00 / 243.00 | -22.3% / -67.0% | -3.44 / -7.75 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 21.3% / 48.8% | low / high | -2656.6% / -4480.7% | computed |
| R06 | short_fly_vix | raw | 177.00 / 177.00 | -16.1% / -44.2% | -3.35 / -7.21 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 14.8% / 35.5% | high / high | -3493.5% / -5882.0% | computed |
| R06 | short_fly_vix | volume | 177.00 / 177.00 | -16.1% / -44.2% | -3.35 / -7.21 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 14.8% / 35.5% | high / high | -3493.5% / -5882.0% | computed |
| R06 | short_fly_vixvov | raw | 104.00 / 104.00 | -11.0% / -25.1% | -2.77 / -5.28 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 10.3% / 22.1% | high / high | -3513.3% / -5554.7% | computed |
| R06 | short_fly_vixvov | volume | 104.00 / 104.00 | -11.0% / -25.1% | -2.77 / -5.28 | 0.0% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 10.3% / 22.1% | high / high | -3513.3% / -5554.7% | computed |
| R06 | short_straddle_all | raw | 244.00 / 244.00 | -10.5% / -38.3% | -0.89 / -2.81 | 12.8% / 0.0% | 0.1% / 0.0% | 0.0% / 0.0% | 15.9% / 33.5% | high / high | -377.3% / -1030.0% | computed |
| R06 | short_straddle_all | volume | 244.00 / 244.00 | -10.5% / -38.3% | -0.89 / -2.81 | 12.8% / 0.0% | 0.1% / 0.0% | 0.0% / 0.0% | 15.9% / 33.5% | high / high | -377.3% / -1030.0% | computed |
| R06 | short_straddle_vix | raw | 178.00 / 178.00 | -12.9% / -32.7% | -1.20 / -2.67 | 3.2% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 15.5% / 28.2% | high / high | -553.0% / -1089.3% | computed |
| R06 | short_straddle_vix | volume | 178.00 / 178.00 | -12.9% / -32.7% | -1.20 / -2.67 | 3.2% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 15.5% / 28.2% | high / high | -553.0% / -1089.3% | computed |
| R06 | short_straddle_vixvov | raw | 104.00 / 104.00 | -11.1% / -21.6% | -1.15 / -2.08 | 2.1% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 11.8% / 19.7% | high / high | -598.0% / -1000.8% | computed |
| R06 | short_straddle_vixvov | volume | 104.00 / 104.00 | -11.1% / -21.6% | -1.15 / -2.08 | 2.1% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 11.8% / 19.7% | high / high | -598.0% / -1000.8% | computed |
| R07 | straddle_stop0 | raw | 16.00 / 16.00 | 3.3% / 1.7% | 0.30 / 0.16 | 61.5% / 56.2% | 11.0% / 8.2% | 2.8% / 1.9% | 12.1% / 12.7% | high / high | 140.8% / 72.7% | computed |
| R07 | straddle_stop0 | volume | 16.00 / 16.00 | 3.3% / 1.7% | 0.30 / 0.16 | 61.5% / 56.2% | 11.0% / 8.2% | 2.8% / 1.9% | 12.1% / 12.7% | high / high | 140.8% / 72.7% | computed |
| R07 | straddle_stop30 | raw | 16.00 / 16.00 | 2.4% / 1.2% | 0.29 / 0.14 | 60.4% / 55.5% | 11.7% / 8.5% | 3.3% / 2.0% | 9.7% / 10.1% | high / high | 169.0% / 84.0% | computed |
| R07 | straddle_stop30 | volume | 16.00 / 16.00 | 2.4% / 1.2% | 0.29 / 0.14 | 60.4% / 55.5% | 11.7% / 8.5% | 3.3% / 2.0% | 9.7% / 10.1% | high / high | 169.0% / 84.0% | computed |
| R07 | strangle_stop0 | raw | 16.00 / 16.00 | 3.2% / 1.8% | 0.30 / 0.17 | 61.5% / 56.6% | 11.0% / 8.4% | 2.9% / 2.0% | 11.7% / 12.4% | high / high | 145.1% / 80.6% | computed |
| R07 | strangle_stop0 | volume | 16.00 / 16.00 | 3.2% / 1.8% | 0.30 / 0.17 | 61.5% / 56.6% | 11.0% / 8.4% | 2.9% / 2.0% | 11.7% / 12.4% | high / high | 145.1% / 80.6% | computed |
| R07 | strangle_stop30 | raw | 16.00 / 16.00 | 1.5% / 0.2% | 0.19 / 0.02 | 57.1% / 50.9% | 9.5% / 6.2% | 2.4% / 1.3% | 9.6% / 10.3% | high / high | 117.0% / 13.7% | computed |
| R07 | strangle_stop30 | volume | 16.00 / 16.00 | 1.5% / 0.2% | 0.19 / 0.02 | 57.1% / 50.9% | 9.5% / 6.2% | 2.4% / 1.3% | 9.6% / 10.3% | high / high | 117.0% / 13.7% | computed |
| R08 | CE_near_atm | raw | 112.00 / 112.00 | 6.4% / 2.1% | 0.33 / 0.11 | 63.1% / 54.3% | 10.4% / 7.0% | 2.4% / 1.5% | 14.3% / 15.4% | low / low | 86.9% / 27.6% | computed |
| R08 | CE_near_atm | volume | 112.00 / 112.00 | 6.4% / 2.1% | 0.33 / 0.11 | 63.1% / 54.3% | 10.4% / 7.0% | 2.4% / 1.5% | 14.3% / 15.4% | low / low | 86.9% / 27.6% | computed |
| R08 | CE_near_itm1 | raw | 111.00 / 111.00 | 8.4% / 3.5% | 0.37 / 0.15 | 64.5% / 55.9% | 10.7% / 7.5% | 2.5% / 1.6% | 16.5% / 17.7% | high / high | 79.3% / 31.9% | computed |
| R08 | CE_near_itm1 | volume | 111.00 / 111.00 | 8.4% / 3.5% | 0.37 / 0.15 | 64.5% / 55.9% | 10.7% / 7.5% | 2.5% / 1.6% | 16.5% / 17.7% | high / high | 79.3% / 31.9% | computed |
| R08 | CE_next_atm | raw | 110.00 / 110.00 | 1.7% / -5.0% | 0.08 / -0.22 | 53.0% / 41.6% | 6.6% / 3.8% | 1.4% / 0.7% | 18.6% / 19.9% | high / high | 17.0% / -47.5% | computed |
| R08 | CE_next_atm | volume | 110.00 / 110.00 | 1.7% / -5.0% | 0.08 / -0.22 | 53.0% / 41.6% | 6.6% / 3.8% | 1.4% / 0.7% | 18.6% / 19.9% | high / high | 17.0% / -47.5% | computed |
| R08 | CE_next_itm1 | raw | 111.00 / 111.00 | 4.1% / -3.9% | 0.17 / -0.16 | 56.8% / 43.8% | 7.8% / 4.3% | 1.7% / 0.8% | 20.0% / 22.1% | high / high | 36.2% / -32.6% | computed |
| R08 | CE_next_itm1 | volume | 109.00 / 109.00 | -6.1% / -14.5% | -0.27 / -0.61 | 39.7% / 27.5% | 3.4% / 1.6% | 0.6% / 0.2% | 21.7% / 23.7% | low / low | -57.9% / -129.6% | computed |
| R08 | PE_near_atm | raw | 128.00 / 128.00 | 12.6% / 8.5% | 0.72 / 0.48 | 77.7% / 69.0% | 17.9% / 12.6% | 4.8% / 3.0% | 15.1% / 16.5% | low / low | 203.4% / 134.5% | computed |
| R08 | PE_near_atm | volume | 128.00 / 128.00 | 12.6% / 8.5% | 0.72 / 0.48 | 77.7% / 69.0% | 17.9% / 12.6% | 4.8% / 3.0% | 15.1% / 16.5% | low / low | 203.4% / 134.5% | computed |
| R08 | PE_near_itm1 | raw | 129.00 / 129.00 | 17.8% / 13.3% | 0.92 / 0.67 | 83.6% / 76.0% | 23.8% / 17.0% | 7.1% / 4.5% | 15.9% / 17.1% | low / low | 235.8% / 171.6% | computed |
| R08 | PE_near_itm1 | volume | 129.00 / 129.00 | 17.8% / 13.3% | 0.92 / 0.67 | 83.6% / 76.0% | 23.8% / 17.0% | 7.1% / 4.5% | 15.9% / 17.1% | low / low | 235.8% / 171.6% | computed |
| R08 | PE_next_atm | raw | 128.00 / 128.00 | 15.1% / 9.1% | 0.87 / 0.51 | 82.3% / 70.2% | 22.2% / 13.4% | 6.4% / 3.3% | 15.0% / 16.8% | low / low | 248.2% / 144.1% | computed |
| R08 | PE_next_atm | volume | 128.00 / 128.00 | 15.1% / 9.1% | 0.87 / 0.51 | 82.3% / 70.2% | 22.2% / 13.4% | 6.4% / 3.3% | 15.0% / 16.8% | low / low | 248.2% / 144.1% | computed |
| R08 | PE_next_itm1 | raw | 128.00 / 128.00 | 17.0% / 10.5% | 0.92 / 0.56 | 83.7% / 71.8% | 23.9% / 14.3% | 7.1% / 3.6% | 15.7% / 17.6% | low / low | 248.5% / 147.1% | computed |
| R08 | PE_next_itm1 | volume | 126.00 / 126.00 | 13.1% / 6.4% | 0.72 / 0.35 | 77.5% / 63.8% | 18.5% / 10.4% | 5.1% / 2.4% | 16.2% / 18.3% | low / low | 200.7% / 94.2% | computed |
| R09 | BANKNIFTY/long_all | raw | 207.00 / 207.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | BANKNIFTY/long_all | volume | 207.00 / 207.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | BANKNIFTY/long_vixpct_gt70 | raw | 39.00 / 39.00 | 2.7% / 2.1% | 0.19 / 0.15 | 65.3% / 61.9% | 10.8% / 9.5% | 2.5% / 2.1% | 26.0% / 27.1% | high / high | 68.4% / 52.8% | computed |
| R09 | BANKNIFTY/long_vixpct_gt70 | volume | 39.00 / 39.00 | 2.7% / 2.1% | 0.19 / 0.15 | 65.3% / 61.9% | 10.8% / 9.5% | 2.5% / 2.1% | 26.0% / 27.1% | high / high | 68.4% / 52.8% | computed |
| R09 | BANKNIFTY/long_vixpct_lt30 | raw | 53.00 / 53.00 | -4.7% / -5.5% | -0.37 / -0.42 | 23.8% / 20.6% | 1.2% / 0.9% | 0.2% / 0.1% | 37.5% / 38.9% | low / low | -144.0% / -162.8% | computed |
| R09 | BANKNIFTY/long_vixpct_lt30 | volume | 53.00 / 53.00 | -4.7% / -5.5% | -0.37 / -0.42 | 23.8% / 20.6% | 1.2% / 0.9% | 0.2% / 0.1% | 37.5% / 38.9% | low / low | -144.0% / -162.8% | computed |
| R09 | BANKNIFTY/long_vov_high | raw | 73.00 / 73.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | BANKNIFTY/long_vov_high | volume | 73.00 / 73.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | BANKNIFTY/long_vov_low | raw | 91.00 / 91.00 | -19.9% / -22.5% | -0.79 / -0.82 | 6.9% / 6.4% | 0.1% / 0.1% | 0.0% / 0.0% | 68.5% / 72.8% | low / low | -158.0% / -148.5% | computed |
| R09 | BANKNIFTY/long_vov_low | volume | 91.00 / 91.00 | -19.9% / -22.5% | -0.79 / -0.82 | 6.9% / 6.4% | 0.1% / 0.1% | 0.0% / 0.0% | 68.5% / 72.8% | low / low | -158.0% / -148.5% | computed |
| R09 | BANKNIFTY/short_all | raw | 207.00 / 207.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | BANKNIFTY/short_all | volume | 207.00 / 207.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | BANKNIFTY/short_vixpct_gt70 | raw | 39.00 / 39.00 | -1.0% / -1.6% | -0.05 / -0.08 | 46.4% / 44.0% | 4.8% / 4.2% | 0.9% / 0.8% | 50.7% / 51.5% | low / low | -10.9% / -17.5% | computed |
| R09 | BANKNIFTY/short_vixpct_gt70 | volume | 39.00 / 39.00 | -1.0% / -1.6% | -0.05 / -0.08 | 46.4% / 44.0% | 4.8% / 4.2% | 0.9% / 0.8% | 50.7% / 51.5% | low / low | -10.9% / -17.5% | computed |
| R09 | BANKNIFTY/short_vixpct_lt30 | raw | 53.00 / 53.00 | 3.9% / 3.3% | 0.37 / 0.31 | 76.4% / 72.7% | 20.1% / 16.9% | 6.3% / 4.9% | 18.1% / 18.3% | high / high | 173.5% / 143.3% | computed |
| R09 | BANKNIFTY/short_vixpct_lt30 | volume | 53.00 / 53.00 | 3.9% / 3.3% | 0.37 / 0.31 | 76.4% / 72.7% | 20.1% / 16.9% | 6.3% / 4.9% | 18.1% / 18.3% | high / high | 173.5% / 143.3% | computed |
| R09 | BANKNIFTY/short_vov_high | raw | 73.00 / 73.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | BANKNIFTY/short_vov_high | volume | 73.00 / 73.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | BANKNIFTY/short_vov_low | raw | 91.00 / 91.00 | 10.9% / 10.1% | 0.96 / 0.87 | 96.7% / 95.3% | 62.2% / 55.6% | 35.6% / 29.4% | 11.7% / 12.3% | high / high | 416.9% / 370.8% | computed |
| R09 | BANKNIFTY/short_vov_low | volume | 91.00 / 91.00 | 10.9% / 10.1% | 0.96 / 0.87 | 96.7% / 95.3% | 62.2% / 55.6% | 35.6% / 29.4% | 11.7% / 12.3% | high / high | 416.9% / 370.8% | computed |
| R09 | NIFTY/long_all | raw | 161.00 / 161.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | NIFTY/long_all | volume | 161.00 / 161.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | NIFTY/long_vixpct_gt70 | raw | 30.00 / 30.00 | 3.4% / 3.1% | 0.31 / 0.28 | 74.6% / 72.3% | 15.4% / 14.0% | 3.8% / 3.4% | 13.4% / 14.1% | high / high | 143.5% / 128.0% | computed |
| R09 | NIFTY/long_vixpct_gt70 | volume | 30.00 / 30.00 | 3.4% / 3.1% | 0.31 / 0.28 | 74.6% / 72.3% | 15.4% / 14.0% | 3.8% / 3.4% | 13.4% / 14.1% | high / high | 143.5% / 128.0% | computed |
| R09 | NIFTY/long_vixpct_lt30 | raw | 53.00 / 53.00 | -0.4% / -0.9% | -0.06 / -0.13 | 45.1% / 40.2% | 4.5% / 3.5% | 0.8% / 0.6% | 17.9% / 18.6% | low / low | -43.4% / -88.1% | computed |
| R09 | NIFTY/long_vixpct_lt30 | volume | 53.00 / 53.00 | -0.4% / -0.9% | -0.06 / -0.13 | 45.1% / 40.2% | 4.5% / 3.5% | 0.8% / 0.6% | 17.9% / 18.6% | low / low | -43.4% / -88.1% | computed |
| R09 | NIFTY/long_vov_high | raw | 66.00 / 66.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | NIFTY/long_vov_high | volume | 66.00 / 66.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | NIFTY/long_vov_low | raw | 85.00 / 85.00 | -9.8% / -11.0% | -0.87 / -0.95 | 4.7% / 3.4% | 0.1% / 0.0% | 0.0% / 0.0% | 40.8% / 43.2% | low / low | -385.0% / -408.7% | computed |
| R09 | NIFTY/long_vov_low | volume | 85.00 / 85.00 | -9.8% / -11.0% | -0.87 / -0.95 | 4.7% / 3.4% | 0.1% / 0.0% | 0.0% / 0.0% | 40.8% / 43.2% | low / low | -385.0% / -408.7% | computed |
| R09 | NIFTY/short_all | raw | 161.00 / 161.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | NIFTY/short_all | volume | 161.00 / 161.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | NIFTY/short_vixpct_gt70 | raw | 30.00 / 30.00 | -3.2% / -3.6% | -0.25 / -0.28 | 30.8% / 28.6% | 1.7% / 1.4% | 0.2% / 0.2% | 34.7% / 35.1% | low / low | -94.7% / -105.7% | computed |
| R09 | NIFTY/short_vixpct_gt70 | volume | 30.00 / 30.00 | -3.2% / -3.6% | -0.25 / -0.28 | 30.8% / 28.6% | 1.7% / 1.4% | 0.2% / 0.2% | 34.7% / 35.1% | low / low | -94.7% / -105.7% | computed |
| R09 | NIFTY/short_vixpct_lt30 | raw | 53.00 / 53.00 | 0.0% / -0.5% | 0.00 / -0.07 | 50.1% / 44.9% | 5.8% / 4.4% | 1.1% / 0.8% | 11.2% / 11.9% | high / high | 0.7% / -44.8% | computed |
| R09 | NIFTY/short_vixpct_lt30 | volume | 53.00 / 53.00 | 0.0% / -0.5% | 0.00 / -0.07 | 50.1% / 44.9% | 5.8% / 4.4% | 1.1% / 0.8% | 11.2% / 11.9% | high / high | 0.7% / -44.8% | computed |
| R09 | NIFTY/short_vov_high | raw | 66.00 / 66.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | NIFTY/short_vov_high | volume | 66.00 / 66.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R09 | NIFTY/short_vov_low | raw | 85.00 / 85.00 | 6.4% / 5.8% | 0.83 / 0.73 | 94.5% / 92.2% | 52.5% / 45.1% | 26.7% / 20.9% | 9.5% / 9.9% | high / high | 532.2% / 462.8% | computed |
| R09 | NIFTY/short_vov_low | volume | 85.00 / 85.00 | 6.4% / 5.8% | 0.83 / 0.73 | 94.5% / 92.2% | 52.5% / 45.1% | 26.7% / 20.9% | 9.5% / 9.9% | high / high | 532.2% / 462.8% | computed |
| R19 | NIFTY/calendar_all | raw | 141.00 / 141.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R19 | NIFTY/calendar_all | volume | 141.00 / 141.00 | — / — | — / — | — / — | — / — | — / — | — / — | nan / nan | — / — | incomplete: missing marks |
| R19 | NIFTY/calendar_lowvix | raw | 53.00 / 53.00 | -3.2% / -5.3% | -1.02 / -1.56 | 2.1% / 0.1% | 0.0% / 0.0% | 0.0% / 0.0% | 12.5% / 19.2% | high / high | -1645.1% / -2322.5% | computed |
| R19 | NIFTY/calendar_lowvix | volume | 53.00 / 53.00 | -3.2% / -5.3% | -1.02 / -1.56 | 2.1% / 0.1% | 0.0% / 0.0% | 0.0% / 0.0% | 12.5% / 19.2% | high / high | -1645.1% / -2322.5% | computed |
| R21 | G1C_all_reference | raw | 112.00 / 112.00 | 6.4% / 2.1% | 0.33 / 0.11 | 63.1% / 54.3% | 10.4% / 7.0% | 2.4% / 1.5% | 14.3% / 15.4% | low / low | 86.9% / 27.6% | computed |
| R21 | G1C_all_reference | volume | 112.00 / 112.00 | 6.4% / 2.1% | 0.33 / 0.11 | 63.1% / 54.3% | 10.4% / 7.0% | 2.4% / 1.5% | 14.3% / 15.4% | low / low | 86.9% / 27.6% | computed |
| R21 | G1C_keep_gt50 | raw | 26.00 / 26.00 | 14.5% / 13.4% | 1.37 / 1.28 | 93.4% / 91.7% | 40.6% / 36.8% | 15.6% / 13.5% | 6.1% / 6.2% | low / low | 648.7% / 606.2% | computed |
| R21 | G1C_keep_gt50 | volume | 26.00 / 26.00 | 14.5% / 13.4% | 1.37 / 1.28 | 93.4% / 91.7% | 40.6% / 36.8% | 15.6% / 13.5% | 6.1% / 6.2% | low / low | 648.7% / 606.2% | computed |
| R21 | G1C_keep_le50 | raw | 86.00 / 86.00 | -9.5% / -13.2% | -0.60 / -0.83 | 27.9% / 21.2% | 1.7% / 1.0% | 0.2% / 0.1% | 14.7% / 15.9% | high / high | -190.4% / -259.2% | computed |
| R21 | G1C_keep_le50 | volume | 86.00 / 86.00 | -9.5% / -13.2% | -0.60 / -0.83 | 27.9% / 21.2% | 1.7% / 1.0% | 0.2% / 0.1% | 14.7% / 15.9% | high / high | -190.4% / -259.2% | computed |
| R21 | G1F_all_reference | raw | 75.00 / 75.00 | 29.5% / 27.1% | 2.00 / 1.85 | 99.5% / 99.0% | 70.5% / 62.9% | 35.6% / 28.8% | 6.5% / 6.9% | low / low | 679.7% / 627.8% | computed |
| R21 | G1F_all_reference | volume | 75.00 / 75.00 | 29.5% / 27.1% | 2.00 / 1.85 | 99.5% / 99.0% | 70.5% / 62.9% | 35.6% / 28.8% | 6.5% / 6.9% | low / low | 679.7% / 627.8% | computed |
| R21 | G1F_keep_le50 | raw | 64.00 / 64.00 | 21.8% / 19.7% | 1.73 / 1.56 | 98.3% / 97.0% | 57.0% / 49.1% | 24.5% / 19.2% | 6.9% / 7.6% | low / low | 683.7% / 621.8% | computed |
| R21 | G1F_keep_le50 | volume | 64.00 / 64.00 | 21.8% / 19.7% | 1.73 / 1.56 | 98.3% / 97.0% | 57.0% / 49.1% | 24.5% / 19.2% | 6.9% / 7.6% | low / low | 683.7% / 621.8% | computed |
| R21 | G1_all_reference | raw | 128.00 / 128.00 | 12.5% / 8.3% | 0.71 / 0.47 | 77.5% / 68.6% | 17.7% / 12.4% | 4.7% / 2.9% | 15.1% / 16.5% | low / low | 201.8% / 131.2% | computed |
| R21 | G1_all_reference | volume | 128.00 / 128.00 | 12.5% / 8.3% | 0.71 / 0.47 | 77.5% / 68.6% | 17.7% / 12.4% | 4.7% / 2.9% | 15.1% / 16.5% | low / low | 201.8% / 131.2% | computed |
| R21 | G1_keep_gt50 | raw | 21.00 / 21.00 | 2.1% / 1.3% | 0.20 / 0.13 | 58.6% / 55.2% | 7.1% / 6.5% | 1.3% / 1.2% | 7.5% / 7.6% | low / low | 100.4% / 63.1% | computed |
| R21 | G1_keep_gt50 | volume | 21.00 / 21.00 | 2.1% / 1.3% | 0.20 / 0.13 | 58.6% / 55.2% | 7.1% / 6.5% | 1.3% / 1.2% | 7.5% / 7.6% | low / low | 100.4% / 63.1% | computed |
| R21 | G1_keep_le50 | raw | 107.00 / 107.00 | 10.7% / 7.1% | 0.72 / 0.48 | 77.6% / 68.9% | 18.1% / 12.7% | 4.9% / 3.1% | 10.7% / 12.1% | low / low | 242.8% / 159.8% | computed |
| R21 | G1_keep_le50 | volume | 107.00 / 107.00 | 10.7% / 7.1% | 0.72 / 0.48 | 77.6% / 68.9% | 18.1% / 12.7% | 4.9% / 3.1% | 10.7% / 12.1% | low / low | 242.8% / 159.8% | computed |
| S3_B2_fail | B | raw | 217.00 / 217.00 | -5.8% / -14.2% | -0.74 / -1.77 | 23.8% / 5.9% | 1.4% / 0.2% | 0.2% / 0.0% | 15.2% / 20.1% | high / low | -474.6% / -1097.7% | computed |
| S3_B2_fail | B | volume | 217.00 / 217.00 | -5.8% / -14.2% | -0.74 / -1.77 | 23.8% / 5.9% | 1.4% / 0.2% | 0.2% / 0.0% | 15.2% / 20.1% | high / low | -474.6% / -1097.7% | computed |
| S3_B2_fail | D | raw | 217.00 / 217.00 | -12.0% / -20.3% | -1.02 / -1.64 | 15.6% / 5.5% | 0.6% / 0.1% | 0.1% / 0.0% | 21.6% / 26.2% | low / low | -429.1% / -662.5% | computed |
| S3_B2_fail | D | volume | 217.00 / 217.00 | -12.0% / -20.3% | -1.02 / -1.64 | 15.6% / 5.5% | 0.6% / 0.1% | 0.1% / 0.0% | 21.6% / 26.2% | low / low | -429.1% / -662.5% | computed |
| S3_B2_fail | c5 · day | raw | 217.00 / 217.00 | -7.0% / -15.8% | -0.75 / -1.63 | 23.4% / 6.8% | 1.3% / 0.2% | 0.2% / 0.0% | 16.6% / 23.5% | low / low | -399.5% / -839.6% | computed |
| S3_B2_fail | c5 · day | volume | 217.00 / 217.00 | -7.0% / -15.8% | -0.75 / -1.63 | 23.4% / 6.8% | 1.3% / 0.2% | 0.2% / 0.0% | 16.6% / 23.5% | low / low | -399.5% / -839.6% | computed |
| S3_B2_fail | c5 · next breakout | raw | 217.00 / 217.00 | -15.2% / -23.8% | -1.10 / -1.65 | 14.0% / 5.5% | 0.5% / 0.1% | 0.1% / 0.0% | 22.6% / 27.8% | low / low | -396.9% / -571.5% | computed |
| S3_B2_fail | c5 · next breakout | volume | 217.00 / 217.00 | -15.2% / -23.8% | -1.10 / -1.65 | 14.0% / 5.5% | 0.5% / 0.1% | 0.1% / 0.0% | 22.6% / 27.8% | low / low | -396.9% / -571.5% | computed |
| S3_B2_fail | far · day | raw | 217.00 / 217.00 | -15.1% / -25.5% | -1.28 / -2.06 | 10.5% / 2.5% | 0.3% / 0.0% | 0.0% / 0.0% | 24.8% / 32.1% | low / low | -538.8% / -832.5% | computed |
| S3_B2_fail | far · day | volume | 217.00 / 217.00 | -15.1% / -25.5% | -1.28 / -2.06 | 10.5% / 2.5% | 0.3% / 0.0% | 0.0% / 0.0% | 24.8% / 32.1% | low / low | -538.8% / -832.5% | computed |
| S3_B2_fail | far · next breakout | raw | 217.00 / 217.00 | -3.4% / -11.6% | -0.17 / -0.56 | 43.2% / 28.7% | 4.2% / 1.8% | 0.8% / 0.3% | 22.3% / 26.7% | low / low | -42.3% / -136.7% | computed |
| S3_B2_fail | far · next breakout | volume | 217.00 / 217.00 | -3.4% / -11.6% | -0.17 / -0.56 | 43.2% / 28.7% | 4.2% / 1.8% | 0.8% / 0.3% | 22.3% / 26.7% | low / low | -42.3% / -136.7% | computed |
| S3_B2_fail | mid · day | raw | 217.00 / 217.00 | -10.1% / -19.6% | -0.94 / -1.76 | 17.8% / 4.8% | 0.8% / 0.1% | 0.1% / 0.0% | 19.7% / 26.4% | low / low | -440.3% / -792.6% | computed |
| S3_B2_fail | mid · day | volume | 217.00 / 217.00 | -10.1% / -19.6% | -0.94 / -1.76 | 17.8% / 4.8% | 0.8% / 0.1% | 0.1% / 0.0% | 19.7% / 26.4% | low / low | -440.3% / -792.6% | computed |
| S3_B2_fail | mid · next breakout | raw | 217.00 / 217.00 | -9.3% / -17.7% | -0.49 / -0.91 | 31.2% / 18.9% | 2.2% / 0.9% | 0.4% / 0.1% | 25.0% / 29.5% | low / low | -130.9% / -233.4% | computed |
| S3_B2_fail | mid · next breakout | volume | 217.00 / 217.00 | -9.3% / -17.7% | -0.49 / -0.91 | 31.2% / 18.9% | 2.2% / 0.9% | 0.4% / 0.1% | 25.0% / 29.5% | low / low | -130.9% / -233.4% | computed |
| S3_B2_fail | none · day | raw | 217.00 / 217.00 | -21.7% / -33.1% | -1.67 / -2.43 | 5.0% / 1.0% | 0.1% / 0.0% | 0.0% / 0.0% | 30.1% / 37.6% | low / low | -645.9% / -887.4% | computed |
| S3_B2_fail | none · day | volume | 217.00 / 217.00 | -21.7% / -33.1% | -1.67 / -2.43 | 5.0% / 1.0% | 0.1% / 0.0% | 0.0% / 0.0% | 30.1% / 37.6% | low / low | -645.9% / -887.4% | computed |
| S3_B2_fail | none · next breakout | raw | 217.00 / 217.00 | -16.8% / -26.5% | -0.78 / -1.19 | 22.0% / 12.4% | 1.1% / 0.4% | 0.2% / 0.0% | 32.5% / 37.4% | low / low | -181.4% / -267.5% | computed |
| S3_B2_fail | none · next breakout | volume | 217.00 / 217.00 | -16.8% / -26.5% | -0.78 / -1.19 | 22.0% / 12.4% | 1.1% / 0.4% | 0.2% / 0.0% | 32.5% / 37.4% | low / low | -181.4% / -267.5% | computed |
| S3_B2_hold | A | raw | 217.00 / 217.00 | -10.6% / -19.4% | -1.37 / -2.42 | 10.9% / 2.3% | 0.4% / 0.1% | 0.1% / 0.0% | 15.9% / 22.7% | low / low | -881.9% / -1514.5% | computed |
| S3_B2_hold | A | volume | 217.00 / 217.00 | -10.6% / -19.4% | -1.37 / -2.42 | 10.9% / 2.3% | 0.4% / 0.1% | 0.1% / 0.0% | 15.9% / 22.7% | low / low | -881.9% / -1514.5% | computed |
| S3_B2_hold | B | raw | 217.00 / 217.00 | -5.8% / -14.2% | -0.74 / -1.77 | 23.8% / 5.9% | 1.4% / 0.2% | 0.2% / 0.0% | 15.2% / 20.1% | high / low | -474.6% / -1097.7% | computed |
| S3_B2_hold | B | volume | 217.00 / 217.00 | -5.8% / -14.2% | -0.74 / -1.77 | 23.8% / 5.9% | 1.4% / 0.2% | 0.2% / 0.0% | 15.2% / 20.1% | high / low | -474.6% / -1097.7% | computed |
| S3_B2_hold | C | raw | 217.00 / 217.00 | -17.4% / -26.8% | -1.23 / -1.81 | 10.9% / 3.7% | 0.3% / 0.0% | 0.0% / 0.0% | 25.4% / 30.3% | low / low | -437.0% / -612.5% | computed |
| S3_B2_hold | C | volume | 217.00 / 217.00 | -17.4% / -26.8% | -1.23 / -1.81 | 10.9% / 3.7% | 0.3% / 0.0% | 0.0% / 0.0% | 25.4% / 30.3% | low / low | -437.0% / -612.5% | computed |
| S3_B2_hold | D | raw | 217.00 / 217.00 | -12.0% / -20.3% | -1.02 / -1.64 | 15.6% / 5.5% | 0.6% / 0.1% | 0.1% / 0.0% | 21.6% / 26.2% | low / low | -429.1% / -662.5% | computed |
| S3_B2_hold | D | volume | 217.00 / 217.00 | -12.0% / -20.3% | -1.02 / -1.64 | 15.6% / 5.5% | 0.6% / 0.1% | 0.1% / 0.0% | 21.6% / 26.2% | low / low | -429.1% / -662.5% | computed |
| S3_PUT1_hold | G1 | raw | 259.00 / 259.00 | 11.3% / 7.1% | 0.83 / 0.51 | 90.4% / 77.7% | 33.8% / 18.5% | 11.8% / 5.1% | 12.5% / 14.9% | low / low | 307.1% / 179.7% | computed |
| S3_PUT1_hold | G1 | volume | 259.00 / 259.00 | 11.3% / 7.1% | 0.83 / 0.51 | 90.4% / 77.7% | 33.8% / 18.5% | 11.8% / 5.1% | 12.5% / 14.9% | low / low | 307.1% / 179.7% | computed |
| S3_PUT1_hold | G2 | raw | 259.00 / 259.00 | 7.2% / 3.0% | 0.46 / 0.18 | 75.4% / 60.5% | 17.1% / 9.1% | 4.6% / 2.0% | 15.7% / 18.4% | low / low | 149.7% / 56.9% | computed |
| S3_PUT1_hold | G2 | volume | 259.00 / 259.00 | 7.2% / 3.0% | 0.46 / 0.18 | 75.4% / 60.5% | 17.1% / 9.1% | 4.6% / 2.0% | 15.7% / 18.4% | low / low | 149.7% / 56.9% | computed |
| S3_PUT1_hold | G3 | raw | 259.00 / 259.00 | 9.8% / 5.6% | 0.64 / 0.35 | 83.3% / 69.8% | 23.8% / 13.4% | 7.2% / 3.3% | 18.4% / 20.6% | low / low | 205.7% / 110.5% | computed |
| S3_PUT1_hold | G3 | volume | 259.00 / 259.00 | 9.8% / 5.6% | 0.64 / 0.35 | 83.3% / 69.8% | 23.8% / 13.4% | 7.2% / 3.3% | 18.4% / 20.6% | low / low | 205.7% / 110.5% | computed |
| S3_PUT1_hold | P0 | raw | 259.00 / 259.00 | -6.4% / -12.5% | -0.60 / -1.09 | 20.2% / 6.8% | 0.9% / 0.1% | 0.1% / 0.0% | 20.6% / 29.3% | low / low | -278.3% / -478.0% | computed |
| S3_PUT1_hold | P0 | volume | 259.00 / 259.00 | -6.4% / -12.5% | -0.60 / -1.09 | 20.2% / 6.8% | 0.9% / 0.1% | 0.1% / 0.0% | 20.6% / 29.3% | low / low | -278.3% / -478.0% | computed |
| S3_PUT1_hold | P1 | raw | 259.00 / 259.00 | -6.8% / -12.7% | -0.64 / -1.13 | 18.8% / 6.3% | 0.8% / 0.1% | 0.1% / 0.0% | 21.6% / 29.9% | low / low | -302.4% / -503.8% | computed |
| S3_PUT1_hold | P1 | volume | 259.00 / 259.00 | -6.8% / -12.7% | -0.64 / -1.13 | 18.8% / 6.3% | 0.8% / 0.1% | 0.1% / 0.0% | 21.6% / 29.9% | low / low | -302.4% / -503.8% | computed |
| S3_PUT1_hold | P2 | raw | 259.00 / 259.00 | 6.8% / 2.3% | 0.39 / 0.13 | 71.9% / 57.3% | 14.8% / 8.0% | 3.9% / 1.7% | 18.0% / 22.9% | low / low | 114.0% / 35.9% | computed |
| S3_PUT1_hold | P2 | volume | 259.00 / 259.00 | 6.8% / 2.3% | 0.39 / 0.13 | 71.9% / 57.3% | 14.8% / 8.0% | 3.9% / 1.7% | 18.0% / 22.9% | low / low | 114.0% / 35.9% | computed |
| S3_PUT1_hold | P3 | raw | 259.00 / 259.00 | 5.5% / 1.3% | 0.32 / 0.07 | 67.9% / 54.0% | 12.4% / 6.9% | 3.0% / 1.4% | 21.0% / 23.2% | low / low | 91.8% / 19.7% | computed |
| S3_PUT1_hold | P3 | volume | 259.00 / 259.00 | 5.5% / 1.3% | 0.32 / 0.07 | 67.9% / 54.0% | 12.4% / 6.9% | 3.0% / 1.4% | 21.0% / 23.2% | low / low | 91.8% / 19.7% | computed |
| R14 | cross | raw | 4.00 / 4.00 | 6.5% / 6.4% | 0.71 / 0.71 | 95.5% / 95.4% | 55.1% / 54.8% | 28.4% / 28.2% | 11.8% / 11.8% | high / high | 393.3% / 391.4% | computed |
| R14 | donchian | raw | 39.00 / 39.00 | 1.8% / 1.5% | 0.24 / 0.20 | 72.1% / 68.3% | 16.1% / 13.6% | 4.5% / 3.6% | 19.8% / 20.4% | low / low | 162.4% / 130.6% | computed |
| R14 | sma200 | raw | 28.00 / 28.00 | 4.6% / 4.4% | 0.47 / 0.45 | 87.0% / 85.8% | 32.9% / 30.9% | 12.7% / 11.6% | 24.5% / 25.4% | low / low | 244.6% / 230.8% | computed |
| R14 | sma200_ls | raw | 55.00 / 55.00 | -0.1% / -0.6% | -0.01 / -0.04 | 49.5% / 46.3% | 5.6% / 4.8% | 1.1% / 0.9% | 45.5% / 47.6% | low / low | -1.8% / -12.6% | computed |
| R15 | down3 | raw | 174.00 / 174.00 | -3.4% / -5.5% | -0.62 / -0.93 | 6.4% / 1.0% | 0.1% / 0.0% | 0.0% / 0.0% | 19.3% / 28.2% | high / high | -567.6% / -790.8% | computed |
| R15 | rsi2 | raw | 44.00 / 44.00 | 1.5% / 1.1% | 0.31 / 0.23 | 77.5% / 71.0% | 20.3% / 15.2% | 6.2% / 4.2% | 6.6% / 7.0% | low / low | 328.1% / 241.4% | computed |
| R15 | rsi2_short | raw | 13.00 / 13.00 | 0.6% / 0.5% | 0.23 / 0.19 | 72.2% / 68.2% | 14.3% / 12.2% | 3.5% / 2.9% | 4.5% / 4.7% | high / high | 441.1% / 359.6% | computed |
| R15 | up3_short | raw | 235.00 / 235.00 | -5.8% / -9.2% | -1.02 / -1.45 | 0.8% / 0.0% | 0.0% / 0.0% | 0.0% / 0.0% | 33.7% / 43.6% | high / high | -895.2% / -1143.7% | computed |
| R16 | calm_short_h5 | raw | 7.00 / 7.00 | 1.0% / 0.9% | 0.47 / 0.44 | 89.5% / 87.8% | 30.4% / 27.8% | 9.7% / 8.5% | 3.0% / 3.1% | low / low | 1104.4% / 1031.5% | computed |
| R16 | spike_h10 | raw | 7.00 / 7.00 | 1.1% / 1.1% | 0.29 / 0.28 | 75.6% / 74.4% | 19.1% / 18.1% | 5.8% / 5.4% | 6.8% / 7.0% | high / high | 379.7% / 358.1% | computed |
| R16 | spike_h5 | raw | 7.00 / 7.00 | 1.1% / 1.0% | 0.41 / 0.39 | 83.7% / 82.2% | 27.7% / 25.7% | 9.8% / 8.8% | 3.0% / 3.1% | high / high | 790.4% / 741.0% | computed |
| R17 | tom | raw | 71.00 / 71.00 | 6.2% / 5.8% | 1.12 / 1.02 | 99.7% / 99.3% | 86.8% / 81.0% | 66.0% / 56.8% | 4.7% / 5.1% | low / low | 1012.1% / 908.2% | computed |
| R17 | weekend | raw | 257.00 / 257.00 | 1.2% / -1.3% | 0.34 / -0.34 | 78.5% / 20.4% | 22.8% / 0.7% | 7.7% / 0.1% | 10.8% / 13.5% | low / low | 493.0% / -455.9% | computed |
| R18 | ratio | raw | 23.00 / 23.00 | 4.8% / 4.2% | 0.39 / 0.34 | 78.5% / 75.2% | 21.1% / 18.2% | 6.5% / 5.3% | 42.0% / 43.5% | low / low | 162.3% / 136.9% | computed |
| R10 | hdfcbank-icicibank/adf | raw | 16.00 / 16.00 | 0.3% / -0.6% | 0.03 / -0.05 | 52.8% / 45.2% | 6.6% / 4.5% | 1.4% / 0.8% | 24.8% / 26.7% | high / high | 10.7% / -17.7% | computed |
| R10 | hdfcbank-icicibank/raw | raw | 45.00 / 45.00 | 8.3% / 6.7% | 0.47 / 0.36 | 89.2% / 82.9% | 36.6% / 26.5% | 14.8% / 9.2% | 20.0% / 23.1% | high / high | 133.1% / 97.3% | computed |
| R10 | hdfcbank-kotakbank/adf | raw | 10.00 / 10.00 | -2.3% / -2.9% | -0.23 / -0.29 | 27.5% / 22.4% | 1.5% / 1.0% | 0.2% / 0.1% | 22.5% / 25.3% | low / low | -113.3% / -141.2% | computed |
| R10 | hdfcbank-kotakbank/raw | raw | 46.00 / 46.00 | 3.1% / 0.7% | 0.19 / 0.04 | 69.0% / 54.2% | 14.0% / 7.1% | 3.7% / 1.5% | 32.5% / 42.2% | low / low | 57.9% / 11.5% | computed |
| R10 | icicibank-axisbank/adf | raw | 18.00 / 18.00 | -0.1% / -1.2% | -0.01 / -0.07 | 49.3% / 42.6% | 5.6% / 3.9% | 1.1% / 0.7% | 31.5% / 34.1% | high / high | -2.1% / -21.5% | computed |
| R10 | icicibank-axisbank/raw | raw | 47.00 / 47.00 | 5.5% / 3.6% | 0.21 / 0.13 | 70.9% / 63.0% | 15.2% / 10.6% | 4.2% / 2.6% | 46.8% / 50.0% | high / high | 39.9% / 22.0% | computed |
| R10 | sbin-icicibank/adf | raw | 13.00 / 13.00 | 4.6% / 4.0% | 0.42 / 0.37 | 87.8% / 84.2% | 31.1% / 26.1% | 10.9% / 8.5% | 15.3% / 15.8% | low / low | 194.0% / 165.9% | computed |
| R10 | sbin-icicibank/raw | raw | 48.00 / 48.00 | 12.3% / 11.1% | 0.73 / 0.62 | 97.3% / 95.2% | 63.1% / 52.6% | 35.3% / 25.9% | 29.8% / 32.1% | low / low | 214.5% / 176.5% | computed |
| R20 | NIFTY50/all | raw | 52.00 / 52.00 | 0.5% / 0.0% | 0.14 / 0.01 | 63.2% / 50.8% | 10.6% / 6.0% | 2.5% / 1.2% | 12.6% / 13.7% | low / low | 189.0% / 11.4% | computed |
| R20 | NIFTY50/nocontr | raw | 65.00 / 65.00 | 0.8% / 0.2% | 0.15 / 0.04 | 63.9% / 53.4% | 11.2% / 6.8% | 2.8% / 1.4% | 13.5% / 14.6% | low / low | 141.0% / 33.3% | computed |
| R20 | NIFTY50/vix15 | raw | 26.00 / 26.00 | 0.6% / 0.3% | 0.24 / 0.13 | 71.8% / 62.7% | 15.7% / 10.5% | 4.3% / 2.5% | 5.5% / 6.0% | low / low | 498.5% / 275.3% | computed |
| R20 | NIFTYBANK/all | raw | 33.00 / 33.00 | 4.5% / 3.9% | 0.49 / 0.43 | 83.5% / 79.9% | 27.6% / 23.3% | 9.8% / 7.7% | 16.8% / 17.7% | low / low | 270.2% / 229.3% | computed |
| R20 | NIFTYBANK/nocontr | raw | 38.00 / 38.00 | 8.2% / 7.6% | 0.67 / 0.62 | 91.1% / 89.1% | 40.4% / 36.2% | 17.1% / 14.5% | 13.1% / 13.6% | high / high | 277.5% / 250.9% | computed |
| R20 | NIFTYBANK/vix15 | raw | 14.00 / 14.00 | -0.6% / -0.9% | -0.13 / -0.20 | 39.6% / 34.6% | 3.2% / 2.3% | 0.5% / 0.3% | 12.7% / 13.4% | high / high | -151.9% / -222.0% | computed |
| R12 | C10_O_tom_trend | raw | 104.00 / 104.00 | 5.4% / 1.7% | 0.62 / 0.19 | 80.7% / 61.0% | 26.0% / 10.1% | 9.4% / 2.5% | 8.7% / 11.4% | high / high | 353.7% / 108.1% | computed |
| R12 | C1_A | raw | 278.00 / 278.00 | 20.8% / 13.5% | 1.98 / 1.23 | 99.7% / 95.9% | 89.6% / 58.5% | 72.4% / 32.1% | 6.8% / 7.6% | high / high | 943.5% / 555.6% | computed |
| R12 | C2_A_tom | raw | 83.00 / 83.00 | 5.1% / 2.2% | 0.60 / 0.26 | 80.1% / 64.5% | 25.2% / 12.0% | 8.9% / 3.1% | 11.6% / 13.2% | low / low | 351.9% / 148.9% | computed |
| R12 | C3_A_trend | raw | 232.00 / 232.00 | 15.1% / 8.2% | 1.64 / 0.85 | 98.7% / 88.5% | 77.7% / 37.5% | 54.5% / 16.0% | 7.7% / 8.9% | high / high | 888.0% / 438.3% | computed |
| R12 | C4_A_rf | raw | 84.00 / 84.00 | 5.7% / 2.9% | 0.74 / 0.37 | 85.7% / 70.3% | 31.6% / 15.3% | 12.2% / 4.3% | 7.2% / 9.7% | high / high | 481.6% / 235.6% | computed |
| R12 | C5_O_trend | raw | 435.00 / 435.00 | 6.9% / -10.0% | 0.46 / -0.58 | 74.8% / 19.7% | 18.7% / 0.7% | 5.7% / 0.1% | 16.4% / 39.0% | high / high | 154.1% / -165.2% | computed |
| R12 | C6_O_tom | raw | 134.00 / 134.00 | 9.2% / 4.9% | 0.87 / 0.45 | 89.3% / 74.2% | 38.7% / 18.3% | 16.6% / 5.5% | 7.5% / 9.0% | high / high | 413.9% / 206.6% | computed |
| R12 | C7_O_rf | raw | 117.00 / 117.00 | -9.3% / -14.9% | -0.76 / -1.16 | 12.4% / 3.5% | 0.3% / 0.0% | 0.0% / 0.0% | 29.2% / 36.3% | low / low | -307.8% / -452.7% | computed |
| R12 | C8_gap_trend | raw | 20.00 / 20.00 | 0.2% / -0.6% | 0.03 / -0.11 | 51.9% / 43.2% | 6.4% / 3.8% | 1.3% / 0.6% | 6.1% / 6.6% | low / low | 32.4% / -115.0% | computed |
| R12 | C9_I_trend | raw | 178.00 / 178.00 | 1.2% / -6.0% | 0.12 / -0.52 | 56.7% / 22.0% | 8.0% / 0.9% | 1.8% / 0.1% | 13.5% / 24.7% | high / high | 54.4% / -225.4% | computed |
| R12 | P1_A+I | raw | 353.00 / 353.00 | 22.0% / 9.6% | 1.70 / 0.66 | 99.2% / 83.3% | 81.5% / 27.5% | 58.4% / 9.8% | 9.5% / 17.2% | high / high | 659.2% / 229.4% | computed |
| R12 | P2_A+G+I | raw | 376.00 / 376.00 | 27.0% / 15.0% | 1.94 / 0.97 | 99.6% / 91.8% | 88.2% / 44.1% | 70.1% / 20.2% | 8.7% / 17.4% | high / high | 694.1% / 314.2% | computed |
| R12 | P3_A+G+I+C8 | raw | 376.00 / 376.00 | 27.3% / 14.8% | 1.71 / 0.84 | 98.7% / 88.1% | 79.8% / 37.0% | 58.3% / 15.8% | 12.0% / 20.0% | high / high | 537.3% / 237.1% | computed |
