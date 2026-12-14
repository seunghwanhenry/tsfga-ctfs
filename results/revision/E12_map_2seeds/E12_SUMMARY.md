# E12 — structure map (driver density x interaction)

## Mean test MRA per cell

|                     |    ALL |   BGWO |   BGWO-acc |    DDA |     MI |   MI(λ) |   PFI-SBS |   PFI-SBS(λ) |    RFE |   RFE(λ) |   TSFGA |   mRMR |   mRMR(λ) |
|:--------------------|-------:|-------:|-----------:|-------:|-------:|--------:|----------:|-------------:|-------:|---------:|--------:|-------:|----------:|
| ('d0_g0', 0, 0.0)   | 0.7569 | 0.7866 |     0.7888 | 0.7877 | 0.7766 |  0.7408 |    0.7875 |       0.7646 | 0.7873 |   0.7783 |  0.7687 | 0.7762 |    0.7498 |
| ('d16_g0', 16, 0.0) | 0.5767 | 0.5679 |     0.5807 | 0.5773 | 0.5761 |  0.5468 |    0.5855 |       0.5594 | 0.5842 |   0.5503 |  0.5719 | 0.5809 |    0.5646 |
| ('d16_g1', 16, 1.0) | 0.5583 | 0.557  |     0.5693 | 0.574  | 0.5668 |  0.5337 |    0.5732 |       0.5391 | 0.5676 |   0.5409 |  0.5565 | 0.5653 |    0.5543 |
| ('d8_g0', 8, 0.0)   | 0.5816 | 0.5704 |     0.5963 | 0.5994 | 0.5866 |  0.5284 |    0.6057 |       0.5585 | 0.6035 |   0.5543 |  0.5701 | 0.5908 |    0.5538 |
| ('d8_g1', 8, 1.0)   | 0.5613 | 0.5533 |     0.5711 | 0.5799 | 0.5754 |  0.5277 |    0.5762 |       0.5433 | 0.5745 |   0.5411 |  0.5662 | 0.575  |    0.5539 |


## Mean subset size per cell

| cell   |   ALL |   BGWO |   BGWO-acc |   DDA |   MI |   MI(λ) |   PFI-SBS |   PFI-SBS(λ) |   RFE |   RFE(λ) |   TSFGA |   mRMR |   mRMR(λ) |
|:-------|------:|-------:|-----------:|------:|-----:|--------:|----------:|-------------:|------:|---------:|--------:|-------:|----------:|
| d0_g0  |    54 |    4   |        7.2 |  10.5 | 17.8 |     5.7 |      10   |          3.7 |   7.8 |      5.3 |     7.7 |   20   |       3.7 |
| d16_g0 |    54 |    4.7 |       17.8 |  18.2 | 35   |     4.5 |      24   |          4   |  25.8 |      3.2 |     6.5 |   31.7 |       4.3 |
| d16_g1 |    54 |    4.5 |       18.2 |  17.3 | 29.7 |     4.5 |      18.5 |          2.8 |  20   |      2.7 |     8.3 |   33.3 |       4   |
| d8_g0  |    54 |    5.5 |       14.5 |  17.5 | 29   |     5.2 |      16.3 |          5.2 |  15.2 |      3.8 |     8.2 |   29.8 |       4   |
| d8_g1  |    54 |    4.8 |       16.5 |  16.5 | 27.8 |     4.7 |      16   |          4   |  15.8 |      3   |     7.8 |   22.3 |       4.5 |


## Paired contrasts (per unit, averaged over seeds; Wilcoxon over units)

| cell   |   extra |   interaction | contrast                                              |   mean_diff_pp |   wins |   losses |   wilcoxon_p |
|:-------|--------:|--------------:|:------------------------------------------------------|---------------:|-------:|---------:|-------------:|
| d0_g0  |       0 |             0 | TSFGA - PFI-SBS                                       |        -1.8838 |      1 |       17 |       0      |
| d0_g0  |       0 |             0 | TSFGA - RFE                                           |        -1.8652 |      0 |       18 |       0      |
| d0_g0  |       0 |             0 | TSFGA - DDA                                           |        -1.9059 |      0 |       18 |       0      |
| d0_g0  |       0 |             0 | TSFGA - MI                                            |        -0.7895 |      3 |       15 |       0.0077 |
| d0_g0  |       0 |             0 | TSFGA - mRMR                                          |        -0.7499 |      4 |       14 |       0.0208 |
| d0_g0  |       0 |             0 | TSFGA - ALL                                           |         1.1797 |     14 |        4 |       0.0008 |
| d0_g0  |       0 |             0 | BGWO - PFI-SBS                                        |        -0.0954 |      7 |       11 |       0.4171 |
| d0_g0  |       0 |             0 | BGWO - RFE                                            |        -0.0769 |      7 |       11 |       0.5798 |
| d0_g0  |       0 |             0 | BGWO - TSFGA                                          |         1.7884 |     18 |        0 |       0      |
| d0_g0  |       0 |             0 | TSFGA - best ranking, same objective (RFE(λ))         |        -0.9579 |      3 |       15 |       0.0237 |
| d0_g0  |       0 |             0 | BGWO - best ranking, same objective (RFE(λ))          |         0.8304 |     12 |        6 |       0.0432 |
| d0_g0  |       0 |             0 | BGWO-acc - best ranking, accuracy objective (DDA)     |         0.1042 |     11 |        7 |       0.5226 |
| d0_g0  |       0 |             0 | TSFGA - best ranking (DDA)                            |        -1.9059 |      0 |       18 |       0      |
| d0_g0  |       0 |             0 | BGWO - best ranking (DDA)                             |        -0.1176 |      7 |       11 |       0.5509 |
| d16_g0 |      16 |             0 | TSFGA - PFI-SBS                                       |        -1.3544 |      4 |       14 |       0.004  |
| d16_g0 |      16 |             0 | TSFGA - RFE                                           |        -1.2291 |      6 |       12 |       0.0139 |
| d16_g0 |      16 |             0 | TSFGA - DDA                                           |        -0.5333 |      8 |       10 |       0.1964 |
| d16_g0 |      16 |             0 | TSFGA - MI                                            |        -0.4215 |      7 |       11 |       0.3927 |
| d16_g0 |      16 |             0 | TSFGA - mRMR                                          |        -0.8934 |      2 |       16 |       0.0104 |
| d16_g0 |      16 |             0 | TSFGA - ALL                                           |        -0.4756 |      8 |       10 |       0.3692 |
| d16_g0 |      16 |             0 | BGWO - PFI-SBS                                        |        -1.7538 |      4 |       14 |       0.0208 |
| d16_g0 |      16 |             0 | BGWO - RFE                                            |        -1.6285 |      4 |       14 |       0.0104 |
| d16_g0 |      16 |             0 | BGWO - TSFGA                                          |        -0.3994 |      9 |        9 |       0.7987 |
| d16_g0 |      16 |             0 | TSFGA - best ranking, same objective (mRMR(λ))        |         0.7369 |     13 |        5 |       0.1815 |
| d16_g0 |      16 |             0 | BGWO - best ranking, same objective (mRMR(λ))         |         0.3375 |     11 |        7 |       0.3692 |
| d16_g0 |      16 |             0 | BGWO-acc - best ranking, accuracy objective (PFI-SBS) |        -0.473  |      8 |       10 |       0.4423 |
| d16_g0 |      16 |             0 | TSFGA - best ranking (PFI-SBS)                        |        -1.3544 |      4 |       14 |       0.004  |
| d16_g0 |      16 |             0 | BGWO - best ranking (PFI-SBS)                         |        -1.7538 |      4 |       14 |       0.0208 |
| d16_g1 |      16 |             1 | TSFGA - PFI-SBS                                       |        -1.6733 |      2 |       16 |       0.0004 |
| d16_g1 |      16 |             1 | TSFGA - RFE                                           |        -1.1063 |      4 |       14 |       0.0182 |
| d16_g1 |      16 |             1 | TSFGA - DDA                                           |        -1.7508 |      4 |       14 |       0.0019 |
| d16_g1 |      16 |             1 | TSFGA - MI                                            |        -1.028  |      5 |       13 |       0.0814 |
| d16_g1 |      16 |             1 | TSFGA - mRMR                                          |        -0.8842 |      5 |       13 |       0.1187 |
| d16_g1 |      16 |             1 | TSFGA - ALL                                           |        -0.1762 |      8 |       10 |       0.6705 |
| d16_g1 |      16 |             1 | BGWO - PFI-SBS                                        |        -1.619  |      2 |       16 |       0.0004 |
| d16_g1 |      16 |             1 | BGWO - RFE                                            |        -1.052  |      6 |       12 |       0.0182 |
| d16_g1 |      16 |             1 | BGWO - TSFGA                                          |         0.0543 |      7 |       11 |       0.9323 |
| d16_g1 |      16 |             1 | TSFGA - best ranking, same objective (mRMR(λ))        |         0.2169 |     10 |        8 |       0.4171 |
| d16_g1 |      16 |             1 | BGWO - best ranking, same objective (mRMR(λ))         |         0.2713 |     10 |        8 |       0.5509 |
| d16_g1 |      16 |             1 | BGWO-acc - best ranking, accuracy objective (DDA)     |        -0.4724 |      7 |       11 |       0.3465 |
| d16_g1 |      16 |             1 | TSFGA - best ranking (DDA)                            |        -1.7508 |      4 |       14 |       0.0019 |
| d16_g1 |      16 |             1 | BGWO - best ranking (DDA)                             |        -1.6965 |      4 |       14 |       0.0003 |
| d8_g0  |       8 |             0 | TSFGA - PFI-SBS                                       |        -3.554  |      0 |       18 |       0      |
| d8_g0  |       8 |             0 | TSFGA - RFE                                           |        -3.3368 |      0 |       18 |       0      |
| d8_g0  |       8 |             0 | TSFGA - DDA                                           |        -2.9257 |      2 |       16 |       0.0001 |
| d8_g0  |       8 |             0 | TSFGA - MI                                            |        -1.6417 |      3 |       15 |       0.0066 |
| d8_g0  |       8 |             0 | TSFGA - mRMR                                          |        -2.0698 |      4 |       14 |       0.0023 |
| d8_g0  |       8 |             0 | TSFGA - ALL                                           |        -1.1423 |      5 |       13 |       0.0385 |
| d8_g0  |       8 |             0 | BGWO - PFI-SBS                                        |        -3.5299 |      0 |       18 |       0      |
| d8_g0  |       8 |             0 | BGWO - RFE                                            |        -3.3126 |      1 |       17 |       0      |
| d8_g0  |       8 |             0 | BGWO - TSFGA                                          |         0.0241 |     10 |        8 |       0.865  |
| d8_g0  |       8 |             0 | TSFGA - best ranking, same objective (PFI-SBS(λ))     |         1.1689 |     13 |        5 |       0.0539 |
| d8_g0  |       8 |             0 | BGWO - best ranking, same objective (PFI-SBS(λ))      |         1.193  |     10 |        8 |       0.1187 |
| d8_g0  |       8 |             0 | BGWO-acc - best ranking, accuracy objective (PFI-SBS) |        -0.9357 |      4 |       14 |       0.0304 |
| d8_g0  |       8 |             0 | TSFGA - best ranking (PFI-SBS)                        |        -3.554  |      0 |       18 |       0      |
| d8_g0  |       8 |             0 | BGWO - best ranking (PFI-SBS)                         |        -3.5299 |      0 |       18 |       0      |
| d8_g1  |       8 |             1 | TSFGA - PFI-SBS                                       |        -1.003  |      2 |       16 |       0.012  |
| d8_g1  |       8 |             1 | TSFGA - RFE                                           |        -0.835  |      5 |       13 |       0.0814 |
| d8_g1  |       8 |             1 | TSFGA - DDA                                           |        -1.3751 |      4 |       14 |       0.012  |
| d8_g1  |       8 |             1 | TSFGA - MI                                            |        -0.9178 |      3 |       15 |       0.0182 |
| d8_g1  |       8 |             1 | TSFGA - mRMR                                          |        -0.882  |      4 |       14 |       0.0237 |
| d8_g1  |       8 |             1 | TSFGA - ALL                                           |         0.4906 |      9 |        9 |       0.766  |
| d8_g1  |       8 |             1 | BGWO - PFI-SBS                                        |        -2.2949 |      5 |       13 |       0.0047 |
| d8_g1  |       8 |             1 | BGWO - RFE                                            |        -2.1269 |      5 |       13 |       0.0077 |
| d8_g1  |       8 |             1 | BGWO - TSFGA                                          |        -1.2919 |      6 |       12 |       0.0539 |
| d8_g1  |       8 |             1 | TSFGA - best ranking, same objective (mRMR(λ))        |         1.2284 |     13 |        5 |       0.0814 |
| d8_g1  |       8 |             1 | BGWO - best ranking, same objective (mRMR(λ))         |        -0.0635 |     11 |        7 |       0.6705 |
| d8_g1  |       8 |             1 | BGWO-acc - best ranking, accuracy objective (DDA)     |        -0.8813 |      6 |       12 |       0.0182 |
| d8_g1  |       8 |             1 | TSFGA - best ranking (DDA)                            |        -1.3751 |      4 |       14 |       0.012  |
| d8_g1  |       8 |             1 | BGWO - best ranking (DDA)                             |        -2.667  |      4 |       14 |       0.0008 |


## Signature: error reduction of TSFGA, simulated cells vs the real fab (published numbers)

| cell             |   extra |   interaction |   ER vs ALL |   ER vs MI/mRMR |   ER vs PFI-SBS |   ER vs DDA |   TSFGA_PFR |   distance_to_real |
|:-----------------|--------:|--------------:|------------:|----------------:|----------------:|------------:|------------:|-------------------:|
| d0_g0            |       0 |             0 |       0.049 |          -0.034 |          -0.089 |      -0.09  |       0.858 |              0.233 |
| d16_g0           |      16 |             0 |      -0.011 |          -0.016 |          -0.033 |      -0.013 |       0.88  |              0.217 |
| d16_g1           |      16 |             1 |      -0.004 |          -0.022 |          -0.039 |      -0.041 |       0.846 |              0.223 |
| d8_g0            |       8 |             0 |      -0.027 |          -0.045 |          -0.09  |      -0.073 |       0.849 |              0.251 |
| d8_g1            |       8 |             1 |       0.011 |          -0.021 |          -0.024 |      -0.033 |       0.855 |              0.214 |
| REAL (published) |     nan |           nan |       0.248 |           0.275 |           0.095 |       0.128 |       0.475 |              0     |
