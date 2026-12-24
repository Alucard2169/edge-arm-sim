# Q3 pilot analysis (Step 3)

Rows: 22955 (errors counted as lost: 8); reachable nodes without trials: 4

## Gate (4 tests, Holm, coverage-corrected)

| Test | Estimate | Holm lower | Holm upper | Conservative | Passes |
|---|---|---|---|---|---|
| industrial:a_E_after_vs_R | +14.4% | +6.2% | +28.5% | +12.7% | True |
| industrial:b_E_all_vs_R | +33.0% | +17.9% | +54.5% | +31.1% | True |
| light:a_E_after_vs_R | +33.7% | +14.3% | +60.2% | +28.4% | True |
| light:b_E_all_vs_R | +56.5% | +32.3% | +85.1% | +50.3% | True |

**Decision:** (a) passes for at least one robot: continue to Step 4
Per profile: {'industrial': 'reaches Step 4', 'light': 'reaches Step 4'}

## H2: best R against HHH

| Robot | Estimate | Holm lower | Holm upper | 3% test |
|---|---|---|---|---|
| industrial | -1.4% | -4.7% | +1.8% | False |
| light | -4.0% | -17.4% | +10.2% | False |

## H1 and the retry decomposition

- H: first 0.731; same network after failure 0.402; d = -0.330 (90% -0.416 to -0.237; margin ±0.11; equivalent: False); scene difficulty -0.314; failure itself -0.016 (95% -0.122 to +0.086)
- L: first 0.652; same network after failure 0.431; d = -0.221 (90% -0.300 to -0.137; margin ±0.07; equivalent: False); scene difficulty -0.338; failure itself +0.117 (95% +0.020 to +0.217)

Hand-placed grasp after failures: {'success': 232, 'n': 379, 'rate': 0.6121372031662269}
Hand-placed grasp on the initial scene: {'success': 404, 'n': 480, 'rate': 0.8416666666666667}

Gate (b) with the edge model's first attempt at the measured initial-scene rate 0.842:
- industrial:b_E_all_vs_R: +22.2%, Holm lower +8.4%, passes True
- light:b_E_all_vs_R: +43.5%, Holm lower +21.3%, passes True

## The offload path O (Addendum 5)

O first attempt 0.7505208333333333, H first attempt 0.73125 on 480 scenes; penalty used for offloaded attempts 2-3 (all scenes) 0.0

| Test | measured | O = H | O = H - 1.7 | Depends on O |
|---|---|---|---|---|
| gate industrial:a_E_after_vs_R | True | True | True | **False** |
| gate industrial:b_E_all_vs_R | True | True | True | **False** |
| gate light:a_E_after_vs_R | True | True | True | **False** |
| gate light:b_E_all_vs_R | True | True | True | **False** |
| industrial:a_E_after_vs_R (3% test) | True | True | True | **False** |
| industrial:b_E_all_vs_R (3% test) | True | True | True | **False** |
| industrial:O_vs_R (3% test) | False | False | False | **False** |
| industrial:E_after_vs_O (3% test) | True | True | True | **False** |
| industrial:H5_E_after_vs_E_all (3% test) | False | False | False | **False** |
| light:a_E_after_vs_R (3% test) | True | True | True | **False** |
| light:b_E_all_vs_R (3% test) | True | True | True | **False** |
| light:O_vs_R (3% test) | True | True | False | **True** |
| light:E_after_vs_O (3% test) | True | True | True | **False** |
| light:H5_E_after_vs_E_all (3% test) | False | False | False | **False** |

## Repeat failures by distance moved (Addendum 5 item 6)

- H, under 5 mm: 5 failures; fewer than 30 failures: no conclusion
- H, 5-20 mm: 10 failures; fewer than 30 failures: no conclusion
- H, over 20 mm: 151 failures; post-failure success 0.405, repeat effect +0.029 [-0.08160467610219373, 0.13551241439923822]
- L, under 5 mm: 5 failures; fewer than 30 failures: no conclusion
- L, 5-20 mm: 12 failures; fewer than 30 failures: no conclusion
- L, over 20 mm: 196 failures; post-failure success 0.445, repeat effect +0.175 [0.07168387439216493, 0.2782081847031835]

## industrial

Chosen: {'R': 'H-L-Hm20', 'HHH': 'H-H-H', 'O': 'O|H-Hm20', 'E_after': 'EaOEE|H-Hm20', 'E_all': 'Eall3|H', 'R_cons': 'H-H-L'}
Closed form ok: True; bootstrap: {'method': 'closed form', 'B': 50000}

| Comparison | Estimate | 95% (corrected 97.5%) | Abandonment diff (upper 95%) |
|---|---|---|---|
| H2_R_vs_HHH | -1.4% | -4.4% to +1.4% | +0.2% (+1.9%) |
| a_E_after_vs_R | +14.4% | +6.2% to +25.4% | -8.7% (-4.0%) |
| b_E_all_vs_R | +33.0% | +20.1% to +50.5% | -17.2% (-12.0%) |
| O_vs_R | +5.3% | -1.2% to +12.3% | -0.2% (+4.0%) |
| E_after_vs_O | +8.7% | +4.1% to +15.2% | -8.5% (-4.7%) |
| H5_E_after_vs_E_all | -14.0% | -18.4% to -9.8% | +8.5% (+11.9%) |
| conservative_E_after | +12.7% | | |
| conservative_E_all | +31.1% | | |
- e* E_after for 3%: 0.3608525165296245 (95% [0.28, 0.6275413665701624], no crossing 0.00)
- e* E_after for 8%: 0.5743088280427991 (95% [0.32305280950849796, None], no crossing 0.03)
- e* E_all for 3%: 0.6714241610532464 (95% [0.5842010732167795, 0.7590663606918875], no crossing 0.00)
- e* E_all for 8%: 0.7161653020018078 (95% [0.6214373857340382, 0.8118866116465737], no crossing 0.00)
- requests per delivered: {'H-H-H': 0.0, 'H-H-L': 0.0, 'H-L-Hm20': 0.0, 'O|H-Hm20': 0.0, 'EaOEE|H-Hm20': 0.16786688902365068, 'Eall3|H': 1.021505376344086} 95%: {'E_after': [0.10901160569909639, 0.23509854925267692], 'E_all': [1.0203678372683342, 1.0227174476907281]}

## light

Chosen: {'R': 'L-L-L', 'HHH': 'H-H-H', 'O': 'O|H-Hm20', 'E_after': 'EaOEE|H-H', 'E_all': 'Eall2|L', 'R_cons': 'H-H-H'}
Closed form ok: True; bootstrap: {'method': 'closed form', 'B': 50000}

| Comparison | Estimate | 95% (corrected 97.5%) | Abandonment diff (upper 95%) |
|---|---|---|---|
| H2_R_vs_HHH | -4.0% | -17.4% to +10.2% | +4.3% (+11.0%) |
| a_E_after_vs_R | +33.7% | +16.1% to +57.0% | -12.7% (-5.7%) |
| b_E_all_vs_R | +56.5% | +35.4% to +85.1% | -21.2% (-14.6%) |
| O_vs_R | +21.7% | +5.5% to +41.9% | -4.2% (+2.5%) |
| E_after_vs_O | +9.9% | +4.7% to +17.2% | -8.6% (-4.7%) |
| H5_E_after_vs_E_all | -14.5% | -19.1% to -10.1% | +8.5% (+11.8%) |
| conservative_E_after | +28.4% | | |
| conservative_E_all | +50.3% | | |
- e* E_after for 3%: 0.17 (95% [0.17, 0.25351996957848366], no crossing 0.00)
- e* E_after for 8%: 0.17 (95% [0.17, 0.40347519776589164], no crossing 0.00)
- e* E_all for 3%: 0.5488810239326709 (95% [0.53, 0.6417395566814867], no crossing 0.00)
- e* E_all for 8%: 0.5821364964345251 (95% [0.53, 0.6825615354019423], no crossing 0.00)
- requests per delivered: {'H-H-H': 0.0, 'L-L-L': 0.0, 'O|H-Hm20': 0.0, 'EaOEE|H-H': 0.16891922639362913, 'Eall2|L': 1.0235280392004356} 95%: {'E_after': [0.1100452896266971, 0.2361175026713794], 'E_all': [1.0220824542295626, 1.0250341798127305]}

