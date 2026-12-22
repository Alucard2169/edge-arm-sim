### Step 3 gate (ceiling rows) and Step 4 power, 48 x 10

| Case | Optimal (a) / (b) | Gate passes | (a) passes | (b) passes | Only (b) | Stop, show e* | Both upper bounds < 3% | H4a power (k=12) | H4b power (k=12) | H5 power (k=6) | H2 power (k=2) | Requests per delivered item (a) / (b) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ceiling, scene difficulty only | +17.2% / +32.2% | 1.00 | 0.96 | 1.00 | 0.04 | 0.00 | 0.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.24 / 0.95 |
| ceiling, strong repeats | +17.1% / +32.1% | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 0.00 | 1.00 | 0.24 / 0.95 |
| ceiling, Phase 1 model right | +3.4% / +15.0% | 1.00 | 0.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.89 | 1.00 | 0.00 | 0.00 | 0.21 / 0.92 |
| real e=0.7, strong repeats | +11.4% / +8.2% | 0.82 | 0.82 | 0.03 | 0.00 | 0.18 | 0.00 | 1.00 | 0.04 | 0.08 | 1.00 | 0.31 / 1.32 |
| real e=0.6, strong repeats | +8.1% / -2.8% | 0.34 | 0.34 | 0.00 | 0.00 | 0.66 | 0.00 | 0.91 | 0.00 | 0.78 | 0.99 | 0.35 / 1.53 |
| real e=0.45, strong repeats | +2.3% / -22.0% | 0.00 | 0.00 | 0.00 | 0.00 | 0.35 | 0.01 | 0.04 | 0.00 | 1.00 | 0.99 | 0.35 / 1.95 |
| real e=0.3, scene difficulty only | -1.7% / -52.7% | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.50 | 0.00 | 0.00 | 1.00 | 0.00 | 0.29 / 2.61 |
| real e=0.5, strong repeats | +3.9% / -16.6% | 0.02 | 0.02 | 0.00 | 0.00 | 0.74 | 0.00 | 0.25 | 0.00 | 1.00 | 1.00 | 0.38 / 1.81 |
| real e=0.55, strong repeats | +6.6% / -8.4% | 0.11 | 0.11 | 0.00 | 0.00 | 0.84 | 0.00 | 0.63 | 0.00 | 0.98 | 1.00 | 0.36 / 1.66 |

### Same, with the coverage correction (alpha halved: cond 97.5% interval where 95% is nominal)

| Case | Gate passes | (a) passes | (b) passes | Only (b) | Stop, show e* | Both upper bounds < 3% | H4a power (k=12) | H4b power (k=12) | H5 power (k=6) | H2 power (k=2) | H4a upper bound < 3% |
|---|---|---|---|---|---|---|---|---|---|---|---|
| ceiling, scene difficulty only | 1.00 | 0.94 | 1.00 | 0.06 | 0.00 | 0.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| ceiling, strong repeats | 1.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 0.00 | 1.00 | 0.00 |
| ceiling, Phase 1 model right | 1.00 | 0.00 | 1.00 | 1.00 | 0.00 | 0.00 | 0.89 | 1.00 | 0.00 | 0.00 | 0.00 |
| real e=0.7, strong repeats | 0.71 | 0.71 | 0.02 | 0.00 | 0.29 | 0.00 | 0.99 | 0.02 | 0.05 | 0.99 | 0.00 |
| real e=0.6, strong repeats | 0.22 | 0.22 | 0.00 | 0.00 | 0.77 | 0.00 | 0.83 | 0.00 | 0.69 | 0.99 | 0.00 |
| real e=0.45, strong repeats | 0.00 | 0.00 | 0.00 | 0.00 | 0.36 | 0.01 | 0.01 | 0.00 | 1.00 | 0.99 | 0.00 |
| real e=0.3, scene difficulty only | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.40 | 0.00 | 0.00 | 1.00 | 0.00 | 0.31 |
| real e=0.5, strong repeats | 0.01 | 0.01 | 0.00 | 0.00 | 0.75 | 0.00 | 0.16 | 0.00 | 1.00 | 0.99 | 0.00 |
| real e=0.55, strong repeats | 0.06 | 0.06 | 0.00 | 0.00 | 0.89 | 0.00 | 0.49 | 0.00 | 0.95 | 1.00 | 0.00 |

### Coverage of the realised truth by nominal 95% intervals, 48 x 10

| Case | Comparison | Estimate mean (SD) | cond | full (v1) | obj (one-stage) | cond 97.5% as 95% |
|---|---|---|---|---|---|---|
| ceiling, scene difficulty only | (a) E_after vs R | +17.0% (4.3) | 0.936 | 0.944 | 0.922 | 0.964 |
| ceiling, scene difficulty only | (b) E_all vs R | +31.8% (7.1) | 0.942 | 0.936 | 0.928 | 0.964 |
| ceiling, scene difficulty only | H5 E_after vs E_all | -11.2% (1.6) | 0.946 | 0.948 | 0.926 | 0.970 |
| ceiling, scene difficulty only | H2 R vs HHH | +0.6% (1.5) | 0.984 | 0.990 | 0.920 | 0.994 |
| ceiling, strong repeats | (a) E_after vs R | +17.4% (4.0) | 0.962 | 0.970 | 0.936 | 0.976 |
| ceiling, strong repeats | (b) E_all vs R | +32.3% (6.8) | 0.956 | 0.964 | 0.932 | 0.976 |
| ceiling, strong repeats | H5 E_after vs E_all | -11.1% (1.6) | 0.966 | 0.968 | 0.946 | 0.972 |
| ceiling, strong repeats | H2 R vs HHH | +13.2% (3.0) | 0.954 | 0.960 | 0.912 | 0.978 |
| ceiling, Phase 1 model right | (a) E_after vs R | +3.5% (0.4) | 0.992 | 1.000 | 0.962 | 0.996 |
| ceiling, Phase 1 model right | (b) E_all vs R | +15.0% (1.0) | 0.990 | 0.994 | 0.942 | 0.998 |
| ceiling, Phase 1 model right | H5 E_after vs E_all | -10.0% (0.6) | 0.984 | 0.984 | 0.934 | 0.998 |
| ceiling, Phase 1 model right | H2 R vs HHH | -0.0% (0.4) | 0.992 | 1.000 | 0.968 | 0.998 |
| real e=0.7, strong repeats | (a) E_after vs R | +11.1% (2.8) | 0.944 | 0.974 | 0.912 | 0.968 |
| real e=0.7, strong repeats | (b) E_all vs R | +7.8% (5.4) | 0.946 | 0.964 | 0.934 | 0.974 |
| real e=0.7, strong repeats | H5 E_after vs E_all | +3.2% (2.7) | 0.954 | 0.956 | 0.944 | 0.972 |
| real e=0.7, strong repeats | H2 R vs HHH | +13.3% (3.2) | 0.956 | 0.968 | 0.924 | 0.976 |
| real e=0.6, strong repeats | (a) E_after vs R | +8.2% (2.6) | 0.936 | 0.970 | 0.920 | 0.964 |
| real e=0.6, strong repeats | (b) E_all vs R | -2.9% (5.0) | 0.934 | 0.948 | 0.916 | 0.966 |
| real e=0.6, strong repeats | H5 E_after vs E_all | +11.6% (3.4) | 0.940 | 0.946 | 0.922 | 0.962 |
| real e=0.6, strong repeats | H2 R vs HHH | +13.4% (3.1) | 0.956 | 0.958 | 0.942 | 0.972 |
| real e=0.45, strong repeats | (a) E_after vs R | +2.6% (1.7) | 0.980 | 0.988 | 0.962 | 0.990 |
| real e=0.45, strong repeats | (b) E_all vs R | -26.7% (8.5) | 0.938 | 0.982 | 0.928 | 0.968 |
| real e=0.45, strong repeats | H5 E_after vs E_all | +41.8% (15.5) | 0.938 | 0.974 | 0.924 | 0.958 |
| real e=0.45, strong repeats | H2 R vs HHH | +13.1% (3.0) | 0.950 | 0.956 | 0.922 | 0.972 |
| real e=0.3, scene difficulty only | (a) E_after vs R | -2.0% (1.8) | 0.948 | 0.976 | 0.886 | 0.974 |
| real e=0.3, scene difficulty only | (b) E_all vs R | -52.7% (2.2) | 0.948 | 0.950 | 0.932 | 0.964 |
| real e=0.3, scene difficulty only | H5 E_after vs E_all | +107.3% (8.3) | 0.950 | 0.954 | 0.938 | 0.978 |
| real e=0.3, scene difficulty only | H2 R vs HHH | +0.6% (1.5) | 0.986 | 0.992 | 0.946 | 0.992 |
| real e=0.5, strong repeats | (a) E_after vs R | +4.5% (2.1) | 0.962 | 0.968 | 0.922 | 0.974 |
| real e=0.5, strong repeats | (b) E_all vs R | -15.8% (5.3) | 0.944 | 0.974 | 0.936 | 0.974 |
| real e=0.5, strong repeats | H5 E_after vs E_all | +24.5% (6.8) | 0.950 | 0.974 | 0.940 | 0.974 |
| real e=0.5, strong repeats | H2 R vs HHH | +13.4% (3.1) | 0.954 | 0.942 | 0.930 | 0.972 |
| real e=0.55, strong repeats | (a) E_after vs R | +6.2% (2.3) | 0.930 | 0.970 | 0.910 | 0.964 |
| real e=0.55, strong repeats | (b) E_all vs R | -9.5% (4.5) | 0.920 | 0.926 | 0.904 | 0.956 |
| real e=0.55, strong repeats | H5 E_after vs E_all | +17.5% (3.8) | 0.930 | 0.934 | 0.906 | 0.970 |
| real e=0.55, strong repeats | H2 R vs HHH | +13.0% (3.0) | 0.946 | 0.948 | 0.912 | 0.962 |

### H1 (TOST on d), 48 x 10

| Case | True d | Coverage of 90% interval | P(equivalence declared) |
|---|---|---|---|
| ceiling, scene difficulty only | -0.302 | 0.948 | 0.00 |
| ceiling, strong repeats | -0.568 | 0.932 | 0.00 |
| ceiling, Phase 1 model right | -0.000 | 0.984 | 1.00 |
| real e=0.7, strong repeats | -0.571 | 0.934 | 0.00 |
| real e=0.6, strong repeats | -0.568 | 0.922 | 0.00 |
| real e=0.45, strong repeats | -0.564 | 0.922 | 0.00 |
| real e=0.3, scene difficulty only | -0.318 | 0.926 | 0.00 |
| real e=0.5, strong repeats | -0.573 | 0.942 | 0.00 |
| real e=0.55, strong repeats | -0.565 | 0.930 | 0.00 |

### Minimum coverage over cases

| Comparison | cond | full | obj | cond 97.5% as 95% |
|---|---|---|---|---|
| (a) E_after vs R | 0.930 | 0.944 | 0.886 | 0.964 |
| (b) E_all vs R | 0.920 | 0.926 | 0.904 | 0.956 |
| H5 E_after vs E_all | 0.930 | 0.934 | 0.906 | 0.958 |
| H2 R vs HHH | 0.946 | 0.942 | 0.912 | 0.962 |
| H1 d (90% nominal) | 0.922 | | | |
