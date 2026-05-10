# Porovnanie implementácií PCA

**Homemade** (vlastná implementácia, `core.py`) vs **NumPy** (`np.linalg.eigh`, delenie cez N)

Obe implementácie používajú rovnaké konvencie:
- kovariančná matica: delenie cez **N** (nie N−1)
- štandardizácia: `σ` s `ddof=0` (delenie cez N)
- orientácia vlastných vektorov: PC1 → `v[0] ≥ 0`, PC2 → `v[1] ≥ 0`

---

## Datasety

| Súbor | Bodov | Generátor |
|---|---|---|
| `data/data_10.csv` | 10 | Korelovaná 2D Gaussova distribúcia (uhol ~35°, stred [5, 2]) |
| `data/data_100.csv` | 100 | — „„ — |
| `data/data_1000.csv` | 1 000 | — „„ — |
| `data/data_10000.csv` | 10 000 | — „„ — |

---

## Výsledky bez štandardizácie (`std=VYP`)

### Vlastné čísla λ a energia komponentov

| Dataset | λ₁ | λ₂ | PC1 energia | PC2 energia |
|---|---|---|---|---|
| n = 10 | 6.868358 | 0.576316 | 92.26 % | 7.74 % |
| n = 100 | 8.511606 | 0.976351 | 89.71 % | 10.29 % |
| n = 1 000 | 8.754000 | 0.913115 | 90.55 % | 9.45 % |
| n = 10 000 | 8.929870 | 1.000167 | 89.93 % | 10.07 % |

> PC1 stabilne zachytáva **~90 %** variancie — dáta majú silnú koreláciu v smere uhla ~35°.

### Rekonštrukčná chyba E_rec

| Dataset | k = 1 (Homemade) | k = 1 (NumPy) | k = 2 (Homemade) | k = 2 (NumPy) |
|---|---|---|---|---|
| n = 10 | 0.57631573 | 0.57631573 | 0.00000000 | 0.00000000 |
| n = 100 | 0.97635148 | 0.97635148 | 0.00000000 | 0.00000000 |
| n = 1 000 | 0.91311495 | 0.91311495 | 0.00000000 | 0.00000000 |
| n = 10 000 | 1.00016652 | 1.00016652 | 0.00000000 | 0.00000000 |

> Pri k = 2 (plná projekcia 2D → 2D) je chyba vždy nulová — žiadna informácia sa nestratila.

### Numerická presnosť (max. absolútny rozdiel medzi implementáciami)

| Dataset | Δ λ | Δ v | Δ Σ | Δ E_rec |
|---|---|---|---|---|
| n = 10 | 8.88e-16 | 2.22e-16 | 0.00e+00 | 1.11e-16 |
| n = 100 | 2.22e-16 | 3.33e-16 | 0.00e+00 | 3.33e-16 |
| n = 1 000 | 2.22e-16 | 3.33e-16 | 0.00e+00 | 3.33e-16 |
| n = 10 000 | 0.00e+00 | 1.11e-16 | 0.00e+00 | 4.00e-15 |

> Všetky rozdiely sú na úrovni **strojovej presnosti** (`~1e-16`), čo je float64 epsilon.
> Implementácie sú **numericky identické**.

---

## Výsledky so štandardizáciou (`std=ZAP`)

Štandardizácia normuje každý príznak na nulový priemer a jednotkový rozptyl:
`Z = (X − μ) / σ`. Kovariančná matica `Σz` sa potom blíži korelačnej matici.

### Vlastné čísla λ a energia komponentov

| Dataset | λ₁ | λ₂ | PC1 energia | PC2 energia |
|---|---|---|---|---|
| n = 10 | 1.703599 | 0.296401 | 85.18 % | 14.82 % |
| n = 100 | 1.779942 | 0.220058 | 88.997 % | 11.003 % |
| n = 1 000 | 1.794672 | 0.205328 | 89.73 % | 10.27 % |
| n = 10 000 | 1.779740 | 0.220260 | 88.99 % | 11.01 % |

> Súčet λ₁ + λ₂ ≈ 2.0 (rovnaký počet príznakov) — po štandardizácii majú obe dimenzie rovnakú váhu.
> PC1 energia je mierne nižšia ako bez štandardizácie, keďže štandardizácia znižuje dominanciu príznakov s väčším rozptylom.

### Rekonštrukčná chyba E_rec

| Dataset | k = 1 (Homemade) | k = 1 (NumPy) | k = 2 (Homemade) | k = 2 (NumPy) |
|---|---|---|---|---|
| n = 10 | 1.10330283 | 1.10330283 | 0.00000000 | 0.00000000 |
| n = 100 | 1.04395217 | 1.04395217 | 0.00000000 | 0.00000000 |
| n = 1 000 | 0.99246617 | 0.99246617 | 0.00000000 | 0.00000000 |
| n = 10 000 | 1.09359304 | 1.09359304 | 0.00000000 | 0.00000000 |

> Chyba je vyššia ako bez štandardizácie, lebo rekonštrukcia sa počíta v pôvodnej mierke (musí prepočítať aj σ aj μ späť).

### Numerická presnosť

| Dataset | Δ λ | Δ v | Δ Σ | Δ E_rec |
|---|---|---|---|---|
| n = 10 | 5.55e-17 | 1.11e-16 | 0.00e+00 | 2.22e-16 |
| n = 100 | 1.67e-16 | 2.22e-16 | 2.22e-16 | 0.00e+00 |
| n = 1 000 | 4.44e-16 | 1.11e-16 | 2.22e-16 | 6.66e-16 |
| n = 10 000 | 4.44e-16 | 4.44e-16 | 7.77e-16 | 2.00e-15 |

> Stále na úrovni strojovej presnosti. Rozdiely v Σ sú nenulové kvôli zaokrúhľovaniu pri delení σ.

---

## Porovnanie času výpočtu

### Bez štandardizácie, k = 1

| Dataset | Homemade (ms) | NumPy (ms) | Pomer H/N |
|---|---|---|---|
| n = 10 | 0.071 | 0.443 | 0.16 × |
| n = 100 | 0.196 | 0.115 | 1.71 × |
| n = 1 000 | 1.675 | 0.313 | 5.35 × |
| n = 10 000 | 31.385 | 2.250 | 13.95 × |

### Bez štandardizácie, k = 2

| Dataset | Homemade (ms) | NumPy (ms) | Pomer H/N |
|---|---|---|---|
| n = 10 | 0.054 | 0.137 | 0.39 × |
| n = 100 | 0.249 | 0.114 | 2.18 × |
| n = 1 000 | 2.265 | 0.356 | 6.36 × |
| n = 10 000 | 34.431 | 2.475 | 13.91 × |

### So štandardizáciou, k = 1

| Dataset | Homemade (ms) | NumPy (ms) | Pomer H/N |
|---|---|---|---|
| n = 10 | 0.046 | 0.129 | 0.36 × |
| n = 100 | 0.217 | 0.135 | 1.61 × |
| n = 1 000 | 1.967 | 0.359 | 5.48 × |
| n = 10 000 | 21.197 | 2.534 | 8.37 × |

> **Záver časov:** Pre n ≤ 10 je Homemade rýchlejší (NumPy má réžiu importu a alokácie).
> Od n ≈ 100 začína NumPy vyhrávať vďaka vektorizácii.
> Pri n = 10 000 je NumPy **~14×** rýchlejší.
> Homemade má **O(N)** časovú zložitosť pre výpočet kovariančnej matice (2D je konštanta),
> ale Python cykly sú pomalé oproti C-backendu NumPy.

---

## Súhrnné závery

| Vlastnosť | Homemade | NumPy |
|---|---|---|
| Správnosť výsledkov | ✓ Identická | ✓ Identická |
| Max. numerická odchýlka | ~1e-15 | referencia |
| Závislosti | žiadne (stdlib) | numpy, sklearn |
| Rýchlosť (n = 10) | rýchlejší | pomalší (réžia) |
| Rýchlosť (n = 10 000) | ~14× pomalší | rýchlejší |
| Vhodnosť | výukové účely, malé dáta | produkcia, veľké dáta |

**Numerická zhoda:** Všetky hodnoty (μ, Σ, λ, v, Y, E_rec) sa zhodujú s presnosťou
na úrovni float64 strojovej presnosti (`ε ≈ 2.22e-16`).
Implementácia je **matematicky správna**.
