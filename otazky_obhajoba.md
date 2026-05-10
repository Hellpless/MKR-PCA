# Príprava na obhajobu

---

## Dáta kde štandardizácia skutočne pomáha

Vygenerované v `data/`:

### 1. `std_vyska_plat.csv` — výška (cm) vs plat (EUR)

| | std=VYP | std=ZAP |
|---|---|---|
| PC1 energia | **100.00 %** | 62.68 % |
| λ₁ | 109 773 826 | 1.2535 |
| λ₂ | 67.77 | 0.7465 |
| v₁ | [0.0002, **1.0000**] | [0.7071, 0.7071] |

**Bez štandardizácie:** PC1 kopíruje takmer presne os platu. PCA výšku
**úplne ignoruje** — λ₁ je 1 620 000-krát väčšie ako λ₂. Výška má rozptyl ~64 cm²,
plat ~109 milión EUR². Matematicky správne, ale fyzikálne nezmyselné.

**So štandardizáciou:** Oba príznaky majú rovnaký rozptyl 1.0.
PC1 ide uhlopriečne `[0.707, 0.707]` — skutočná korelácia medzi výškou a platom.

---

### 2. `std_teplota_spotreba.csv` — teplota (°C) vs spotreba energie (kWh/deň)

| | std=VYP | std=ZAP |
|---|---|---|
| PC1 energia | 92.28 % | 90.29 % |
| v₁ | [0.494, -0.870] | [0.707, -0.707] |

Bez štandardizácie má spotreba väčšiu váhu v PC1 (rozptyl ~236 vs ~19).
So štandardizáciou: rovnaká váha, čistejší výsledok.

---

### 3. `std_vek_tlak.csv` — vek (roky) vs krvný tlak (mmHg)

| | std=VYP | std=ZAP |
|---|---|---|
| PC1 energia | 78.21 % | 72.24 % |
| v₁ | [0.396, 0.918] | [0.707, 0.707] |

Tlak dominuje bez štandardizácie. So štandardizáciou vidíme skutočnú
symetrickú závislosť.

---

**Kedy štandardizovať:** Vždy keď príznaky majú rôzne jednotky alebo
dramaticky rôzne rozsahy. Ak sú jednotky rovnaké (napr. pixely obrazu),
štandardizácia nie je nutná — môže dokonca uškodiť tým, že zväčší šum
v málo variabilnom príznaku.

---

---

# Otázky na obhajobe — buď pripravený

## A. Matematická teória

**1. Čo je vlastné číslo a vlastný vektor? Vysvetli bez vzorca.**
> Vlastný vektor matice Σ je špeciálny smer — keď naň aplikuješ Σ, výsledok
> ide v rovnakom smere, len ho natiahne/zmrší o faktor λ. `Σ·v = λ·v`.
> V PCA: kovariančná matica „ťahá" dáta najviac v smere PC1 — to je jej
> vlastný vektor s najväčším λ.

**2. Prečo hľadáme vlastné vektory kovariančnej matice a nie inej?**
> Kovariančná matica Σ kóduje, ako dáta variujú — jej vlastné vektory sú
> presne smery, kde je variancia maximálna/minimálna. Maximalizovanie variancie
> projekcie je ekvivalentné problému vlastných vektorov Σ.

**3. Prečo musí byť eigenvector normalizovaný?**
> Aby projekcia `dot(xc, v)` merala skutočnú vzdialenosť v smere PC osi.
> Keby `||v|| = 2`, každá projekcia by bola dvojnásobná — skalárne súčiny
> by boli fyzikálne nezmyselné.

**4. Čo znamená, že PCA maximalizuje varianciu?**
> Hľadáme smer `w` (jednotkový vektor) taký, že projekcie `{dot(xc_i, w)}`
> majú maximálny rozptyl. Riešením tohto optimalizačného problému sa ukáže,
> že `w = v₁` — vlastný vektor s najväčším λ.

**5. Prečo `v` a `−v` sú matematicky ekvivalentné?**
> Ak `Σ·v = λ·v`, potom `Σ·(−v) = −Σ·v = −λ·v = λ·(−v)`.
> Oba spĺňajú definíciu. Znamienko iba určuje „smer šípky" na grafe,
> nie matematický obsah.

**6. Čo by sa stalo, keby si nekentrival dáta pred PCA?**
> Kovariančná matica Σ = (1/N)·X^T·X by merala rozptyl okolo nuly, nie
> okolo priemeru. PC1 by smerovala k centroidu dát, nie pozdĺž hlavnej osi
> variancie. Výsledok by bol zkreslený — vlastne by si počítal niečo iné.

**7. Aký je vzťah medzi E_rec a λ₂ pri k=1?**
> Pre 2D PCA pri redukcii na k=1 platí `E_rec = λ₂`.
> Dôvod: zahodíme PC2, ktorý zachytáva varianciu λ₂. Priemerná kvadratická
> projekcia na PC2 je presne λ₂. Teda strata = λ₂.

**8. Prečo je kovariančná matica symetrická? Čo z toho plynie?**
> `Σ[i][j] = (1/N)·Σ xc[:,i]·xc[:,j] = Σ[j][i]` — definícia je symetrická.
> Dôsledok: vlastné vektory symetrickej matice sú navzájom **kolmé** a vlastné
> čísla sú **reálne**. Preto si môžeme dovoliť analytický vzorec pre 2×2 prípad.

---

## B. Implementačné rozhodnutia

**9. Prečo deliš cez N a nie N−1?**
> Populačná kovariancia — predpokladáme, že dáta reprezentujú celú populáciu.
> N−1 (Besselova korekcia) sa používa pre výberové štatistiky, keď máme len vzorku.
> Pre veľké N je rozdiel zanedbateľný. sklearn defaultne N−1, preto sme opravili
> v compare.py: `variance_N = variance_sklearn * (N-1) / N`.

**10. Prečo analytický vzorec pre eigenvalues a nie iteratívna metóda?**
> Pre 2×2 symetrickú maticu existuje exaktný uzavretý vzorec — rýchly,
> presný, žiadna konvergencia. Pre N×N matice by sme potrebovali Jacobi, QR,
> SVD atď. Toto je zámerné zjednodušenie pre 2D prípad.

**11. Prečo funkcia `orient_components_for_visualization` vôbec existuje?
Nie je to hack?**
> Je to konvencia, nie hack. PCA samo o sebe nevie, ktorý smer „hore" je.
> Bez konvencie by sa grafy menili pri každom spustení (napr. pri rôznych dátach
> by PC1 raz ukazovalo doprava, raz doľava). Konvencia: PC1 → v[0]≥0, PC2 → v[1]≥0.
> Matematický výsledok sa nemení, len vizuálna orientácia.

**12. Prečo `build_transformation_matrix` stavia T zo stĺpcov, nie riadkov?**
> Transformácia `Y = Xc · T` (matica N×2 krát 2×k). Každý **stĺpec** T je
> jeden vlastný vektor. Násobenie riadka Xc stĺpcami T dáva skalárne súčiny
> s každým PC — presne to, čo chceme (projekcie).

**13. Prečo reconstruct_data používa `selected_transformation_matrix` a nie `transformation_matrix`?**
> Rekonštrukcia funguje len z redukovaných dát (Y_k má k stĺpcov).
> `T_k` musí mať rovnaký počet stĺpcov ako Y_k má súradníc.
> Plná T by dala nesprávny výsledok (nesedeli by dimenzie).

**14. Čo sa stane ak σ[j] < 1e-12 pri štandardizácii? Prečo 1e-12?**
> Príznak je konštantný — všetky body majú rovnakú hodnotu v tej súradnici.
> Delenie nulou by dalo inf alebo NaN. Dosadíme 0 — konštantný príznak
> nenesie žiadnu informáciu, nič nestratíme.
> 1e-12 je prah blízky strojovej presnosti float64 (ε ≈ 2.22e-16), ale
> dostatočne veľký na odchytenie numericky nulových hodnôt.

---

## C. Kód a architektúra

**15. Prečo si rozdelil pca.py do viacerých súborov?**
> Separation of concerns: `core.py` = čistá matematika (žiadna závislosť na GUI),
> `graphs.py` = vizualizácia, `gui.py` = používateľské rozhranie, `main.py` = CLI.
> Výhody: testovateľnosť (core.py testovať bez okna), znovupoužiteľnosť,
> ľahšia orientácia v kóde.

**16. Prečo `run_pca` vracia slovník namiesto objektu/triedy?**
> Jednoduchosť — bez numpy/sklearn chceme minimálne závislosti.
> Slovník je transparentný (vidíš kľúče), ľahko serializovateľný,
> a stačí na tento use case. Trieda by pridala réžiu bez prínosu.

**17. Prečo `visualize_pca` v graphs.py prijíma parameter `parent`?**
> Keď sa volá z CLI (`main.py`), `parent=None` → vytvorí nové `tk.Tk()` okno
> a spustí `mainloop()`. Keď sa volá z GUI (`gui.py`), `parent=self` →
> otvorí `tk.Toplevel` bez blokovania hlavného okna. Jeden kód, dva use cases.

**18. Ako funguje manuálne zadávanie dát v GUI?**
> `tk.Text` widget + funkcia `_parse_manual()`: prečíta text po riadkoch,
> každý riadok rozdelí podľa čiarky, prekonvertuje na float. Validuje:
> presne 2 hodnoty na riadok, aspoň 2 riadky.

---

## D. Porovnanie a obmedzenia

**19. V čom je tvoja implementácia horšia ako numpy/sklearn?**
> Rýchlosť: pri n=10 000 je ~14× pomalšia (Python cykly vs C backend).
> Rozsah: iba 2D dáta (sklearn zvládne ND). Robustnosť: žiadne ošetrenie
> degenerate cases (napr. všetky body na priamke). Žiadna podpora SVD
> (numericky stabilnejšia ako eigendecomposition pre niektoré matice).

**20. Je tvoja implementácia numericky identická s numpy?**
> Áno — compare.py to overuje. Maximálny rozdiel vo všetkých výsledkoch
> (λ, v, Σ, E_rec) je ≤ 1e-15, čo je float64 strojová presnosť.
> Pri n=10 000 E_rec sa líši o 4e-15 — stále len zaokrúhľovacie chyby.

**21. Kedy by PCA zlyhalo / dalo zlé výsledky?**
> - Menej ako 2 body (rank 0 kovariančnej matice)
> - Všetky body na priamke → λ₂ = 0 (degeneratívny prípad)
> - Dáta s outliermi (PCA nie je robustná voči outlieram — citlivá na kvadráty)
> - Nelineárne závislosti (PCA hľadá len lineárne smery)
> - Príznaky s nulovým rozptylom bez štandardizácie

**22. Prečo PCA nie je vhodná pre nelineárne dáta?**
> PCA hľadá lineárnu projekciu — maximalizuje varianciu v lineárnom podpriestore.
> Pre dáta na kružnici alebo S-krivke by PC1 a PC2 dali nezmyselný výsledok.
> Alternatívy: kernel PCA, t-SNE, UMAP.

**23. Mohol si namiesto kovariančnej matice použiť SVD? Prečo nie?**
> Mohol. SVD (Singular Value Decomposition) aplikovaná priamo na Xc dáva
> rovnaké výsledky ako eigendecomposition Σ = Xc^T·Xc/N.
> SVD je numericky stabilnejšia (nepotrebuje počítať Σ explicitne, čím sa
> vyhne strate presnosti pri malých eigenvalues). Pre 2D prípad je rozdiel
> zanedbateľný — analytický vzorec je presný.

---

## E. Interpretácia výsledkov

**24. PC1 energia je 99.24 %. Čo to prakticky znamená?**
> Keby sme zredukovali dáta z 2D na 1D (len PC1), zachováme 99.24 %
> celkovej variancie. Strata je len 0.76 %. Body by ležali na priamke PC1
> s priemernou chybou rekonštrukcie E_rec = λ₂ ≈ 0.017.

**25. Čo hovorí o dátach, ak PC1 energia ≈ 50 %?**
> Oba smery sú roughly rovnako dôležité — dáta sú rozptýlené rovnomerne
> vo všetkých smeroch (napr. kružnica). Redukcia na 1D by stratila polovicu
> informácie — nemá zmysel.

**26. Na grafe PC1 a PC2 osi prechádzajú bodom μ, nie pôvodom [0,0]. Prečo?**
> PCA pracuje v centrovanom priestore. Osi sú smery rozptylu okolo stredu dát,
> nie okolo pôvodu súradnicovej sústavy. Graf zobrazuje pôvodné dáta s PC osami
> posunutými do stredu μ — tak je vidno, ako PC osi „leží" v dátach.

**27. Rekonštruované body `x_hat` nesedia presne s pôvodnými. Je to chyba?**
> Nie — je to zámerné. Rekonštrukcia z k=1 je projekcia na priamku PC1.
> Body, ktoré neležia presne na PC1, sa pri projekcii stratia.
> Presná rekonštrukcia nastane len pri k=2 (plná transformácia, E_rec = 0).

---

## F. Záludné detaily

**28. `covariance_matrix_2d` počíta `s_xy` len raz a dosadí ho na obe miesta.
Prečo je to správne?**
> Kovariančná matica je symetrická: `Σ[0][1] = Σ[1][0] = (1/N)·Σ xc·yc`.
> Nie je potrebné počítať oba prvky zvlášť — sú identické z definície.

**29. Čo sa stane pri výpočte `eigenvector_for_2x2`, ak `b ≈ 0`?**
> `b` je mimo-diagonálny prvok Σ — ak je blízko nuly, kovariancia medzi
> x a y je nulová. Matice Σ je diagonálna → vlastné vektory sú presne
> `[1,0]` a `[0,1]`. Kód to ošetruje špeciálnym prípadom, aby sme nerobili
> `[0, λ-a]` (kde by bol prvý prvok presne nula).

**30. Prečo `normalize_vector` má prah `1e-12` a nie napr. `0.0`?**
> Float aritmetika: `0.0` sa nikdy presne nedosiahne pri reálnych výpočtoch.
> Napr. `sqrt(ε²+ε²) ≈ 1e-16` je nenulové, ale vektor je v praxi nulový.
> `1e-12` je dostatočne malé na zachytenie všetkých prakticky nulových vektorov
> a zároveň dostatočne veľké na odlíšenie od reálnych vektorov.
