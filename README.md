# PCA 2D — vlastná implementácia

Implementácia algoritmu PCA (Principal Component Analysis) pre 2D dáta
**bez použitia numpy alebo sklearn**. Všetka matematika je napísaná
od základov v čistom Pythone (štandardná knižnica).

---

## Požiadavky

- Python 3.8+
- `tkinter` (súčasť štandardnej knižnice, na niektorých Linuxoch: `sudo apt install python3-tk`)
- Pre `compare.py` navyše: `numpy`, `scikit-learn`

---

## Štruktúra projektu

```
PCA_FINAL/
│
├── core.py          # PCA výpočtové jadro — všetka matematika
├── graphs.py        # Vizualizácia výsledkov (tkinter canvas)
├── gui.py           # Grafické rozhranie — hlavná aplikácia
├── main.py          # CLI vstupný bod
├── compare.py       # Porovnanie s NumPy / sklearn
│
└── data/
    ├── data_10.csv           # 10 bodov  — korelovaná 2D Gaussova dist.
    ├── data_100.csv          # 100 bodov
    ├── data_1000.csv         # 1 000 bodov
    ├── data_10000.csv        # 10 000 bodov
    ├── std_vyska_plat.csv    # výška [cm] vs plat [EUR]  — ukážka štandardizácie
    ├── std_teplota_spotreba.csv  # teplota [°C] vs spotreba [kWh]
    └── std_vek_tlak.csv      # vek [r.] vs krvný tlak [mmHg]
```

---

## Spustenie

### GUI — grafické rozhranie

```bash
python gui.py
```

Otvorí okno s tromi zdrojmi dát, nastaveniami a výstupom.

### CLI — príkazový riadok

```bash
python main.py                                      # demo dáta
python main.py --csv data/data_100.csv              # vlastný súbor
python main.py --csv data/data_100.csv --components 2
python main.py --csv data/std_vyska_plat.csv --standardize
python main.py --no-plot                            # iba textový výstup
```

| Prepínač | Popis |
|---|---|
| `--csv <cesta>` | CSV súbor s 2D dátami (2 stĺpce, bez hlavičky) |
| `--components 1\|2` | Počet zachovaných komponentov (default: 1) |
| `--standardize` | Zapne štandardizáciu `Z = (X − μ) / σ` pred PCA |
| `--no-plot` | Preskočí grafy, vypíše len text |

### Porovnanie s NumPy

```bash
pip install numpy scikit-learn   # ak ešte nie sú nainštalované

python compare.py
python compare.py --csv data/data_1000.csv --components 2 --standardize
```

---

## Čo program počíta

Algoritmus PCA krok za krokom:

```
X  →  μ  →  Xc  →  [σ → Z]  →  Σ  →  λ, v  →  T  →  Y  →  X̂  →  E_rec
```

| Krok | Symbol | Popis |
|---|---|---|
| 1 | μ | Stredný vektor — priemer každého príznaku |
| 2 | Xc = X − μ | Centrovanie — posunutie dát do počiatku |
| 3* | σ | Smerodajná odchýlka (len pri `--standardize`) |
| 4* | Z = Xc / σ | Štandardizácia (len pri `--standardize`) |
| 3/5 | Σ | Kovariančná matica `(1/N) · Xc^T · Xc` |
| 4/6 | λ₁, λ₂ | Vlastné čísla — analytický vzorec pre 2×2 |
| 4/6 | v₁, v₂ | Vlastné vektory — hlavné komponenty PC1, PC2 |
| 5/7 | energia | Podiel variancie zachytenej každým PC |
| 6/8 | T | Transformačná matica (stĺpce = vlastné vektory) |
| 7/9 | Y = Xc · T | Transformácia do priestoru PC |
| 8/10 | Y_k | Redukované dáta (len k komponentov) |
| B | X̂ | Rekonštrukcia späť do pôvodného priestoru |
| B | E_rec | Rekonštrukčná chyba `(1/N) · Σ‖xᵢ − x̂ᵢ‖²` |

\* kroky 3 a 4 len ak je zapnutá štandardizácia

---

## Grafy

Po kliknutí na **Zobraziť grafy** (GUI) alebo automaticky po CLI behu
sa zobrazia 3 grafy:

**Bez štandardizácie:**

| Graf | Obsah |
|---|---|
| 1 (vľavo hore) | Pôvodné dáta X — čistý scatter pred akýmkoľvek spracovaním |
| 2 (vpravo hore) | Pôvodné dáta + PCA osi PC1, PC2 prechádzajúce cez μ |
| 3 (dole) | Transformované dáta Y v priestore PC1 × PC2 |

**So štandardizáciou:**

| Graf | Obsah |
|---|---|
| 1 (vľavo hore) | Pôvodné dáta X — pred štandardizáciou |
| 2 (vpravo hore) | Štandardizované dáta Z + PCA osi prechádzajúce cez [0, 0] |
| 3 (dole) | Transformované dáta Y v priestore PC1 × PC2 |

---

## Popis súborov

### `core.py`

Čisté PCA výpočtové jadro — **žiadna závislosť na GUI ani grafike**.

| Funkcia | Popis |
|---|---|
| `load_csv(path)` | Načíta CSV súbor, vráti list 2D bodov |
| `compute_mean(data)` | Stredný vektor μ |
| `center_data(data, mean)` | Xc = X − μ |
| `compute_standard_deviation(Xc)` | Populačná σ (delenie N) |
| `standardize_data(Xc, σ)` | Z = Xc / σ |
| `covariance_matrix_2d(data)` | Σ = (1/N) · X^T · X, explicitný 2×2 výpočet |
| `eigenvalues_2x2_symmetric(Σ)` | λ₁, λ₂ analytickým vzorcom |
| `eigenvector_for_2x2(Σ, λ)` | Vlastný vektor pre dané λ, normalizovaný |
| `compute_components_2d(Σ)` | Zoradené komponenty [{λ, v}, ...] |
| `orient_components_for_visualization(c)` | Stabilné znamienka vektorov |
| `compute_energy(components)` | Podiel energie každého PC |
| `build_transformation_matrix(components)` | T — stĺpce sú vlastné vektory |
| `transform_data_by_components(data, c, k)` | Y = data · T_k |
| `reconstruct_data(Y_k, T_k, μ, σ)` | X̂ späť do pôvodného priestoru |
| `reconstruction_error(X, X̂)` | E_rec = (1/N) · Σ‖xᵢ − x̂ᵢ‖² |
| `run_pca(data, k, standardize)` | Celý pipeline, vracia výsledkový slovník |
| `format_results(data, results)` | Textový výpis výsledkov |

### `graphs.py`

Vizualizácia pomocou tkinter canvas — **bez matplotlib**.

| Funkcia | Popis |
|---|---|
| `visualize_pca(...)` | Vytvorí okno s 3 grafmi; `parent=None` → Tk + mainloop, `parent=widget` → Toplevel |

Interné pomocné funkcie (`_draw_scatter`, `_draw_with_pca_axes`, `_draw_axes`, `_draw_legend`, ...)
sú prefixované `_` a volajú sa len interne.

### `gui.py`

Grafické rozhranie (`tkinter` + `ttk`).

**Zdroj dát** — tri možnosti prepínateľné radio buttonmi:
- **Demo dáta** — predpripravené body `[0,0] [1,1] [2,3]`
- **CSV súbor** — výber cez file dialog
- **Manuálne zadanie** — textové pole, každý riadok = jeden bod `x, y`

**Nastavenia:**
- Checkbox **Štandardizácia Z = (X−μ)/σ**
- Radio buttony **1 / 2** komponentov

**Tlačidlá:**
- `Spustiť PCA ▶` — spustí výpočet, výsledky sa zobrazia v pravom paneli
- `Zobraziť grafy` — otvorí grafové okno (aktívne po behu PCA)
- `Vymazať výstup` — vyčistí výsledkový panel

### `main.py`

CLI wrapper — parsuje argumenty, volá `core.run_pca` a `graphs.visualize_pca`.

### `compare.py`

Porovnanie implementácií. Vyžaduje `numpy` a `scikit-learn`.

Obsahuje:
- `run_pca_sklearn(data, n_components)` — PCA cez sklearn s korekciou N→N−1
- `run_pca_numpy(data, k, standardize)` — NumPy PCA s rovnakými konvenciami ako homemade
- `compare_pca(data, k, standardize)` — tabuľkové porovnanie krok po kroku s rozdielmi

---

## Formát CSV

Dva stĺpce oddelené čiarkou, každý riadok = jeden 2D bod.
Riadky, kde sa nedajú načítať dve čísla, sa automaticky preskočia (hlavička bezpečná).

```
1.23, 4.56
7.89, 2.34
...
```

---

## Kedy použiť štandardizáciu

Štandardizácia je **nutná** ak majú príznaky rôzne jednotky alebo dramaticky
rôzne rozsahy. Bez nej PCA dominuje príznak s väčším rozptylom.

Príklad z priloženého datasetu `std_vyska_plat.csv`:

| | std=VYP | std=ZAP |
|---|---|---|
| PC1 energia | 100.00 % | 62.68 % |
| v₁ | [0.0002, **1.0000**] | [0.707, 0.707] |

Bez štandardizácie PC1 sleduje takmer výlučne os platu (rozptyl ~110M EUR²
vs ~64 cm²). So štandardizáciou sa prejaví skutočná korelácia.

---

## Výsledky porovnania (homemade vs NumPy)

Implementácia je numericky identická s NumPy (rovnaké konvencie, delenie N).
Maximálny rozdiel vo všetkých výsledkoch je ≤ 1×10⁻¹⁵ (strojová presnosť float64).

| Dataset | Homemade | NumPy | Pomer |
|---|---|---|---|
| n = 10 | 0.07 ms | 0.44 ms | 0.16× |
| n = 100 | 0.20 ms | 0.12 ms | 1.7× |
| n = 1 000 | 1.7 ms | 0.31 ms | 5.4× |
| n = 10 000 | 31.4 ms | 2.25 ms | 14× |

Pre malé datasety je homemade rýchlejší (žiadna réžia NumPy).
Pri n = 10 000 je NumPy ~14× rýchlejší vďaka C backendu.
