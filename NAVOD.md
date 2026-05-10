# PCA 2D - návod na spustenie

Tento projekt obsahuje vlastnú implementáciu PCA pre 2D dáta bez `numpy`, `sklearn` a bez hotových PCA/eig/SVD funkcií.

Hlavný súbor je:

```text
pca.py
```

Program vie pracovať v dvoch režimoch:

- iba centrovanie dát,
- centrovanie + štandardizácia.

Okrem základného PCA výpočtu vypisuje aj bonusový výstup: rekonštrukciu dát po redukcii dimenzie a rekonštrukčnú chybu.

## Požiadavky

Stačí Python 3.8+.

Používajú sa iba knižnice zo štandardnej knižnice:

- `math`
- `csv`
- `argparse`
- `tkinter`

## Rýchle spustenie

Demo dáta bez štandardizácie:

```bash
python3 pca.py
```

Demo dáta bez grafov:

```bash
python3 pca.py --no-plot
```

Demo dáta so štandardizáciou:

```bash
python3 pca.py --standardize
```

Demo dáta so štandardizáciou, bez grafov:

```bash
python3 pca.py --standardize --no-plot
```

## Prepínače

| Prepínač | Popis | Príklad |
|---|---|---|
| `--csv <cesta>` | Načíta vlastné 2D dáta z CSV súboru. | `--csv data.csv` |
| `--components <n>` | Počet ponechaných komponentov. Pre 2D dáta môže byť `1` alebo `2`. Predvolene je `1`. | `--components 2` |
| `--standardize` | Pred PCA použije štandardizáciu `Z = (X - μ) / σ`. | `--standardize` |
| `--no-plot` | Nevykreslí grafy, vypíše iba textový výstup do konzoly. | `--no-plot` |

## Príklady spustenia

Redukcia demo dát na 1 komponent:

```bash
python3 pca.py --components 1
```

Plná projekcia demo dát na 2 komponenty:

```bash
python3 pca.py --components 2
```

Vlastný CSV súbor, redukcia na 1 komponent, bez grafov:

```bash
python3 pca.py --csv data.csv --components 1 --no-plot
```

Vlastný CSV súbor so štandardizáciou:

```bash
python3 pca.py --csv data.csv --components 1 --standardize
```

Presmerovanie výstupu do súboru:

```bash
python3 pca.py --no-plot > vysledky.txt
```

## Formát CSV súboru

CSV musí mať dva číselné stĺpce. Každý riadok je jeden 2D bod:

```csv
1.2,3.4
5.0,2.1
7.8,6.3
```

Ak je v súbore hlavička, program ju preskočí, pretože ju nevie previesť na čísla:

```csv
x,y
1.2,3.4
5.0,2.1
7.8,6.3
```

Program používa iba prvé dva stĺpce. Dáta s inou dimenziou táto verzia nepodporuje.

## Čo program počíta

### 1. Vstupné dáta `X`

Matica pôvodných bodov:

```text
X = [x1, x2, ..., xN]
```

Každý riadok je jeden bod.

### 2. Stredný vektor `μ`

Program vypočíta priemer pre každý stĺpec:

```text
μ = priemer(X)
```

### 3. Centrované dáta `Xc`

Od každého bodu sa odpočíta stred:

```text
Xc = X - μ
```

Toto sa robí vždy.

### 4. Voliteľná štandardizácia `Z`

Ak spustíš program s `--standardize`, vypočíta sa smerodajná odchýlka:

```text
σ = sqrt((1/N) * suma(Xc^2))
```

Potom sa dáta prepočítajú na štandardizovaný tvar:

```text
Z = (X - μ) / σ
```

Ak má niektorý príznak `σ = 0`, program nastaví jeho štandardizované hodnoty na `0`, aby nedelil nulou.

Bez `--standardize` PCA pokračuje z `Xc`.

So `--standardize` PCA pokračuje zo `Z`.

### 5. Kovariančná matica

Bez štandardizácie:

```text
Σx = (1/N) * Xc^T * Xc
```

So štandardizáciou:

```text
Σz = (1/N) * Z^T * Z
```

Používa sa delenie cez `N`, nie cez `N - 1`.

### 6. Vlastné čísla a vlastné vektory

Keďže ide o 2D PCA, kovariančná matica má tvar `2 x 2`.

Vlastné čísla sa počítajú priamo vzorcom pre symetrickú 2x2 maticu:

```text
λ1,2 = ((a + d) ± sqrt((a - d)^2 + 4b^2)) / 2
```

Vlastné vektory sa počítajú vlastnou implementáciou, nie hotovou eig funkciou.

### 7. Energia komponentov

Energia hovorí, koľko variability vysvetľuje daný komponent:

```text
energia_i = λ_i / suma(λ)
```

Program vypíše aj kumulatívnu energiu.

### 8. Transformačná matica `T`

Stĺpce matice `T` sú vlastné vektory:

```text
T = [v1 v2]
```

### 9. PCA transformácia `Y`

Bez štandardizácie:

```text
Y = Xc * T
```

So štandardizáciou:

```text
Y = Z * T
```

### 10. Redukované dáta `Y_k`

Ak zvolíš:

```bash
--components 1
```

program ponechá iba prvý hlavný komponent.

Ak zvolíš:

```bash
--components 2
```

program ponechá oba komponenty. Vtedy by rekonštrukčná chyba mala byť približne nulová.

## Bonus: Rekonštrukcia a rekonštrukčná chyba

Po redukcii dimenzie program spätne aproximuje pôvodné dáta.

Bez štandardizácie:

```text
X_hat = Y_k * T_k^T + μ
```

So štandardizáciou:

```text
Z_hat = Y_k * T_k^T
X_hat = Z_hat * σ + μ
```

Potom vypočíta rekonštrukčnú chybu:

```text
E_rec = (1/N) * suma ||X_i - X_hat_i||^2
```

Význam:

- čím je `E_rec` menšie, tým lepšie redukované komponenty zachovali pôvodné dáta,
- pri `--components 2` má byť chyba približne `0`,
- pri `--components 1` má byť chyba väčšia ako `0`, pretože časť informácie sa stratila.

Príklad kontroly:

```bash
python3 pca.py --components 2 --no-plot
python3 pca.py --components 1 --no-plot
```

Pri demo dátach typicky uvidíš:

```text
--components 2  -> Rekonštrukčná chyba E_rec = 0.000000000000
--components 1  -> Rekonštrukčná chyba E_rec > 0
```

## Grafy

Grafy sa zobrazia, ak nepoužiješ `--no-plot`.

### Bez štandardizácie

```bash
python3 pca.py
```

Zobrazia sa tri grafy:

1. pôvodné dáta + PCA osi `PC1`, `PC2` cez stred `μ`,
2. centrované dáta `Xc = X - μ`,
3. dáta po PCA transformácii v priestore `PC1 x PC2`.

### So štandardizáciou

```bash
python3 pca.py --standardize
```

Zobrazia sa tri grafy:

1. pôvodné dáta `X`,
2. štandardizované dáta `Z` + farebné PCA osi:
   - `PC1` je modrá,
   - `PC2` je červená,
3. dáta po PCA transformácii `Y = Z * T`.

## Odporúčané testy

Skontroluj základný režim:

```bash
python3 pca.py --no-plot
```

Skontroluj štandardizáciu:

```bash
python3 pca.py --standardize --no-plot
```

Skontroluj rekonštrukčnú chybu pri všetkých komponentoch:

```bash
python3 pca.py --components 2 --no-plot
```

Skontroluj rekonštrukčnú chybu pri redukcii na jeden komponent:

```bash
python3 pca.py --components 1 --no-plot
```

Skontroluj syntax súboru:

```bash
python3 -m py_compile pca.py
```

## Poznámky

- Program je aktuálne určený pre 2D dáta.
- Všetky PCA výpočty sú implementované ručne.
- Nepoužíva sa `sklearn`.
- Nepoužíva sa `numpy`.
- Nepoužívajú sa hotové eig/SVD funkcie.
- Znamienko vlastného vektora môže byť matematicky kladné aj záporné. Program ho otáča iba kvôli stabilnejšiemu a krajšiemu výpisu/grafu.
