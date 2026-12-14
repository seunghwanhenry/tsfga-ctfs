# E12 — structure map (driver density x interaction)

## Mean test MRA per cell

|                     |    ALL |   BGWO |   BGWO-acc |    DDA |     MI |   MI(λ) |   PFI-SBS |   PFI-SBS(λ) |    RFE |   RFE(λ) |   TSFGA |   mRMR |   mRMR(λ) |
|:--------------------|-------:|-------:|-----------:|-------:|-------:|--------:|----------:|-------------:|-------:|---------:|--------:|-------:|----------:|
| ('d0_g0', 0, 0.0)   | 0.756  | 0.7871 |     0.789  | 0.7887 | 0.7761 |  0.7403 |    0.786  |       0.7622 | 0.786  |   0.7702 |  0.7738 | 0.775  |    0.7501 |
| ('d16_g0', 16, 0.0) | 0.5779 | 0.57   |     0.5808 | 0.5792 | 0.578  |  0.5474 |    0.585  |       0.5624 | 0.5867 |   0.5525 |  0.5688 | 0.5821 |    0.5651 |
| ('d16_g1', 16, 1.0) | 0.5601 | 0.5573 |     0.5685 | 0.5735 | 0.5671 |  0.5328 |    0.5759 |       0.5354 | 0.5677 |   0.5389 |  0.5544 | 0.5669 |    0.5538 |
| ('d8_g0', 8, 0.0)   | 0.5802 | 0.5672 |     0.5974 | 0.5973 | 0.5865 |  0.526  |    0.6049 |       0.5573 | 0.6031 |   0.5591 |  0.5709 | 0.5925 |    0.5552 |
| ('d8_g1', 8, 1.0)   | 0.5624 | 0.5567 |     0.5741 | 0.5871 | 0.5714 |  0.5283 |    0.5794 |       0.5499 | 0.5781 |   0.5482 |  0.5617 | 0.5761 |    0.5558 |


## Mean subset size per cell

| cell   |   ALL |   BGWO |   BGWO-acc |   DDA |   MI |   MI(λ) |   PFI-SBS |   PFI-SBS(λ) |   RFE |   RFE(λ) |   TSFGA |   mRMR |   mRMR(λ) |
|:-------|------:|-------:|-----------:|------:|-----:|--------:|----------:|-------------:|------:|---------:|--------:|-------:|----------:|
| d0_g0  |    54 |    4.1 |        7.9 |  10.4 | 17   |     5.7 |      10.3 |          3.5 |   7.2 |      4.5 |     7.8 |   16.9 |       3.7 |
| d16_g0 |    54 |    4.7 |       17.4 |  16.7 | 35.7 |     4.4 |      22.5 |          4.1 |  26.2 |      2.9 |     6.9 |   30.7 |       4.3 |
| d16_g1 |    54 |    4.7 |       16.4 |  16.9 | 31.2 |     4.4 |      19.7 |          2.5 |  18.9 |      2.4 |     7.4 |   28.9 |       3.9 |
| d8_g0  |    54 |    5.4 |       14.2 |  17.8 | 30.3 |     4.8 |      16.7 |          4.9 |  14.1 |      4.5 |     8.3 |   30.5 |       4.1 |
| d8_g1  |    54 |    4.9 |       15.1 |  15.3 | 28.4 |     4.5 |      14.3 |          4.4 |  14.9 |      3.3 |     7.9 |   20.1 |       4.7 |


## Paired contrasts (per unit, averaged over seeds; Wilcoxon over units)

| cell   |   extra |   interaction | contrast                                              |   mean_diff_pp |   wins |   losses |   wilcoxon_p |
|:-------|--------:|--------------:|:------------------------------------------------------|---------------:|-------:|---------:|-------------:|
| d0_g0  |       0 |             0 | TSFGA - PFI-SBS                                       |        -1.221  |      2 |       16 |       0      |
| d0_g0  |       0 |             0 | TSFGA - RFE                                           |        -1.2284 |      1 |       17 |       0      |
| d0_g0  |       0 |             0 | TSFGA - DDA                                           |        -1.4985 |      0 |       18 |       0      |
| d0_g0  |       0 |             0 | TSFGA - MI                                            |        -0.236  |      5 |       13 |       0.0987 |
| d0_g0  |       0 |             0 | TSFGA - mRMR                                          |        -0.1241 |      9 |        9 |       0.7019 |
| d0_g0  |       0 |             0 | TSFGA - ALL                                           |         1.7712 |     17 |        1 |       0      |
| d0_g0  |       0 |             0 | BGWO - PFI-SBS                                        |         0.118  |     11 |        7 |       0.7987 |
| d0_g0  |       0 |             0 | BGWO - RFE                                            |         0.1106 |      8 |       10 |       0.9323 |
| d0_g0  |       0 |             0 | BGWO - TSFGA                                          |         1.339  |     18 |        0 |       0      |
| d0_g0  |       0 |             0 | TSFGA - best ranking, same objective (RFE(λ))         |         0.3519 |     11 |        7 |       0.3927 |
| d0_g0  |       0 |             0 | BGWO - best ranking, same objective (RFE(λ))          |         1.6909 |     14 |        4 |       0.0013 |
| d0_g0  |       0 |             0 | BGWO-acc - best ranking, accuracy objective (DDA)     |         0.03   |     10 |        8 |       0.9661 |
| d0_g0  |       0 |             0 | TSFGA - best ranking (DDA)                            |        -1.4985 |      0 |       18 |       0      |
| d0_g0  |       0 |             0 | BGWO - best ranking (DDA)                             |        -0.1595 |      8 |       10 |       0.4171 |
| d16_g0 |      16 |             0 | TSFGA - PFI-SBS                                       |        -1.62   |      2 |       16 |       0.0001 |
| d16_g0 |      16 |             0 | TSFGA - RFE                                           |        -1.786  |      2 |       16 |       0.0002 |
| d16_g0 |      16 |             0 | TSFGA - DDA                                           |        -1.0339 |      4 |       14 |       0.0066 |
| d16_g0 |      16 |             0 | TSFGA - MI                                            |        -0.9165 |      5 |       13 |       0.0139 |
| d16_g0 |      16 |             0 | TSFGA - mRMR                                          |        -1.3249 |      2 |       16 |       0.001  |
| d16_g0 |      16 |             0 | TSFGA - ALL                                           |        -0.9055 |      4 |       14 |       0.0056 |
| d16_g0 |      16 |             0 | BGWO - PFI-SBS                                        |        -1.5011 |      5 |       13 |       0.004  |
| d16_g0 |      16 |             0 | BGWO - RFE                                            |        -1.6671 |      3 |       15 |       0.0016 |
| d16_g0 |      16 |             0 | BGWO - TSFGA                                          |         0.1189 |     12 |        6 |       0.766  |
| d16_g0 |      16 |             0 | TSFGA - best ranking, same objective (mRMR(λ))        |         0.3739 |      9 |        9 |       0.6397 |
| d16_g0 |      16 |             0 | BGWO - best ranking, same objective (mRMR(λ))         |         0.4928 |     11 |        7 |       0.6095 |
| d16_g0 |      16 |             0 | BGWO-acc - best ranking, accuracy objective (RFE)     |        -0.5846 |      9 |        9 |       0.3038 |
| d16_g0 |      16 |             0 | TSFGA - best ranking (RFE)                            |        -1.786  |      2 |       16 |       0.0002 |
| d16_g0 |      16 |             0 | BGWO - best ranking (RFE)                             |        -1.6671 |      3 |       15 |       0.0016 |
| d16_g1 |      16 |             1 | TSFGA - PFI-SBS                                       |        -2.1413 |      1 |       17 |       0      |
| d16_g1 |      16 |             1 | TSFGA - RFE                                           |        -1.3262 |      2 |       16 |       0.0034 |
| d16_g1 |      16 |             1 | TSFGA - DDA                                           |        -1.9027 |      2 |       16 |       0.0001 |
| d16_g1 |      16 |             1 | TSFGA - MI                                            |        -1.2667 |      3 |       15 |       0.0139 |
| d16_g1 |      16 |             1 | TSFGA - mRMR                                          |        -1.2425 |      3 |       15 |       0.0104 |
| d16_g1 |      16 |             1 | TSFGA - ALL                                           |        -0.566  |      4 |       14 |       0.1815 |
| d16_g1 |      16 |             1 | BGWO - PFI-SBS                                        |        -1.8608 |      1 |       17 |       0.0001 |
| d16_g1 |      16 |             1 | BGWO - RFE                                            |        -1.0457 |      6 |       12 |       0.0342 |
| d16_g1 |      16 |             1 | BGWO - TSFGA                                          |         0.2806 |     11 |        7 |       0.4683 |
| d16_g1 |      16 |             1 | TSFGA - best ranking, same objective (mRMR(λ))        |         0.0691 |      9 |        9 |       0.7337 |
| d16_g1 |      16 |             1 | BGWO - best ranking, same objective (mRMR(λ))         |         0.3497 |     12 |        6 |       0.4951 |
| d16_g1 |      16 |             1 | BGWO-acc - best ranking, accuracy objective (PFI-SBS) |        -0.7377 |      7 |       11 |       0.0268 |
| d16_g1 |      16 |             1 | TSFGA - best ranking (PFI-SBS)                        |        -2.1413 |      1 |       17 |       0      |
| d16_g1 |      16 |             1 | BGWO - best ranking (PFI-SBS)                         |        -1.8608 |      1 |       17 |       0.0001 |
| d8_g0  |       8 |             0 | TSFGA - PFI-SBS                                       |        -3.4075 |      0 |       18 |       0      |
| d8_g0  |       8 |             0 | TSFGA - RFE                                           |        -3.2227 |      0 |       18 |       0      |
| d8_g0  |       8 |             0 | TSFGA - DDA                                           |        -2.6395 |      1 |       17 |       0      |
| d8_g0  |       8 |             0 | TSFGA - MI                                            |        -1.5632 |      4 |       14 |       0.0047 |
| d8_g0  |       8 |             0 | TSFGA - mRMR                                          |        -2.1656 |      4 |       14 |       0.0004 |
| d8_g0  |       8 |             0 | TSFGA - ALL                                           |        -0.9311 |      8 |       10 |       0.1815 |
| d8_g0  |       8 |             0 | BGWO - PFI-SBS                                        |        -3.7721 |      0 |       18 |       0      |
| d8_g0  |       8 |             0 | BGWO - RFE                                            |        -3.5873 |      0 |       18 |       0      |
| d8_g0  |       8 |             0 | BGWO - TSFGA                                          |        -0.3646 |      7 |       11 |       0.0987 |
| d8_g0  |       8 |             0 | TSFGA - best ranking, same objective (RFE(λ))         |         1.1724 |     15 |        3 |       0.0483 |
| d8_g0  |       8 |             0 | BGWO - best ranking, same objective (RFE(λ))          |         0.8078 |     13 |        5 |       0.1415 |
| d8_g0  |       8 |             0 | BGWO-acc - best ranking, accuracy objective (PFI-SBS) |        -0.7486 |      5 |       13 |       0.0665 |
| d8_g0  |       8 |             0 | TSFGA - best ranking (PFI-SBS)                        |        -3.4075 |      0 |       18 |       0      |
| d8_g0  |       8 |             0 | BGWO - best ranking (PFI-SBS)                         |        -3.7721 |      0 |       18 |       0      |
| d8_g1  |       8 |             1 | TSFGA - PFI-SBS                                       |        -1.7636 |      2 |       16 |       0.0023 |
| d8_g1  |       8 |             1 | TSFGA - RFE                                           |        -1.6347 |      3 |       15 |       0.0023 |
| d8_g1  |       8 |             1 | TSFGA - DDA                                           |        -2.5335 |      1 |       17 |       0      |
| d8_g1  |       8 |             1 | TSFGA - MI                                            |        -0.9624 |      3 |       15 |       0.0056 |
| d8_g1  |       8 |             1 | TSFGA - mRMR                                          |        -1.4351 |      3 |       15 |       0.0034 |
| d8_g1  |       8 |             1 | TSFGA - ALL                                           |        -0.0607 |      7 |       11 |       0.7987 |
| d8_g1  |       8 |             1 | BGWO - PFI-SBS                                        |        -2.2709 |      2 |       16 |       0.0013 |
| d8_g1  |       8 |             1 | BGWO - RFE                                            |        -2.1421 |      5 |       13 |       0.0066 |
| d8_g1  |       8 |             1 | BGWO - TSFGA                                          |        -0.5073 |      6 |       12 |       0.1674 |
| d8_g1  |       8 |             1 | TSFGA - best ranking, same objective (mRMR(λ))        |         0.5987 |     12 |        6 |       0.1415 |
| d8_g1  |       8 |             1 | BGWO - best ranking, same objective (mRMR(λ))         |         0.0914 |     11 |        7 |       0.3692 |
| d8_g1  |       8 |             1 | BGWO-acc - best ranking, accuracy objective (DDA)     |        -1.3025 |      3 |       15 |       0.0077 |
| d8_g1  |       8 |             1 | TSFGA - best ranking (DDA)                            |        -2.5335 |      1 |       17 |       0      |
| d8_g1  |       8 |             1 | BGWO - best ranking (DDA)                             |        -3.0409 |      1 |       17 |       0.0001 |


## Signature: error reduction of TSFGA, simulated cells vs the real fab (published numbers)

| cell             |   extra |   interaction |   ER vs ALL |   ER vs MI/mRMR |   ER vs PFI-SBS |   ER vs DDA |   TSFGA_PFR |   distance_to_real |
|:-----------------|--------:|--------------:|------------:|----------------:|----------------:|------------:|------------:|-------------------:|
| d0_g0            |       0 |             0 |       0.073 |          -0.008 |          -0.057 |      -0.071 |       0.856 |              0.208 |
| d16_g0           |      16 |             0 |      -0.021 |          -0.027 |          -0.039 |      -0.025 |       0.872 |              0.226 |
| d16_g1           |      16 |             1 |      -0.013 |          -0.029 |          -0.05  |      -0.045 |       0.863 |              0.23  |
| d8_g0            |       8 |             0 |      -0.022 |          -0.045 |          -0.086 |      -0.066 |       0.847 |              0.248 |
| d8_g1            |       8 |             1 |      -0.001 |          -0.028 |          -0.042 |      -0.061 |       0.854 |              0.228 |
| REAL (published) |     nan |           nan |       0.248 |           0.275 |           0.095 |       0.128 |       0.475 |              0     |
