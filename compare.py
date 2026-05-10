import time
import argparse
import numpy as np
from sklearn.decomposition import PCA

import core


DEMO_DATA = [
    [0.0, 0.0],
    [1.0, 1.0],
    [2.0, 3.0],
]


# ============================================================
# SKLEARN PCA (pôvodný kód)
# ============================================================

def fix_vector_signs(components, transformed):
    """
    Znamienko vlastného vektora v PCA nie je jednoznačné.
    Vektor v aj -v sú matematicky správne.

    Aby boli výsledky stabilné a pekné na výpis,
    nastavíme znamienko tak, aby prvý nenulový prvok vektora bol kladný.
    """
    components = components.copy()
    transformed = transformed.copy()

    for i in range(components.shape[0]):
        vector = components[i]

        for value in vector:
            if abs(value) > 1e-12:
                if value < 0:
                    components[i] *= -1
                    transformed[:, i] *= -1
                break

    return components, transformed


def run_pca_sklearn(X, n_components=None):
    """
    sklearn PCA.

    DÔLEŽITÉ: sklearn používa delenie cez N-1 (výberová kovariancia).
    Vlastné čísla prepočítame na /N aby boli porovnateľné s homemade.
    """
    X = np.array(X, dtype=float)
    n_samples = len(X)

    mean_vector = np.mean(X, axis=0)

    pca = PCA()
    transformed = pca.fit_transform(X)
    components = pca.components_

    components, transformed = fix_vector_signs(components, transformed)

    variances = pca.explained_variance_ * (n_samples - 1) / n_samples

    energy_ratio = variances / np.sum(variances)
    cumulative_energy = np.cumsum(energy_ratio)

    if n_components is None:
        n_components = len(variances)

    return {
        "mean": mean_vector,
        "components": components,
        "variances": variances,
        "energy_ratio": energy_ratio,
        "cumulative_energy": cumulative_energy,
        "transformed": transformed,
        "reduced": transformed[:, :n_components],
        "n_components": n_components,
    }


# ============================================================
# NUMPY PCA — rovnaké konvencie ako homemade (delenie cez N)
# ============================================================

def run_pca_numpy(data, n_components, standardize=False):
    """
    NumPy PCA s identickými konvenciami ako homemade:
      - kovariancia: delenie cez N
      - štandardizácia: std s ddof=0 (delenie cez N)
      - orientácia: PC1 → prvý prvok ≥ 0, PC2 → druhý prvok ≥ 0
    """
    X = np.array(data, dtype=float)
    n = len(X)

    mean = np.mean(X, axis=0)
    Xc = X - mean

    std = None
    if standardize:
        std = np.std(Xc, axis=0, ddof=0)
        safe_std = np.where(std < 1e-12, 1.0, std)
        analysis = Xc / safe_std
    else:
        analysis = Xc

    cov = (analysis.T @ analysis) / n

    eigenvalues, eigenvectors = np.linalg.eigh(cov)

    idx = np.argsort(eigenvalues)[::-1]
    eigenvalues = eigenvalues[idx]
    eigenvectors = eigenvectors[:, idx]

    # Rovnaká orientácia ako orient_components_for_visualization v core.py
    for i in range(eigenvectors.shape[1]):
        ev = eigenvectors[:, i]
        if i == 0 and ev[0] < 0:
            eigenvectors[:, i] *= -1
        elif i == 1 and len(ev) >= 2 and ev[1] < 0:
            eigenvectors[:, i] *= -1

    T = eigenvectors                          # D × D
    T_k = T[:, :n_components]                # D × k

    Y_full = analysis @ T                    # N × D  (plná transformácia)
    Y_reduced = analysis @ T_k              # N × k

    if standardize:
        X_hat = (Y_reduced @ T_k.T) * std + mean
    else:
        X_hat = (Y_reduced @ T_k.T) + mean

    error = float(np.mean(np.sum((X - X_hat) ** 2, axis=1)))
    energies = eigenvalues / np.sum(eigenvalues)

    return {
        "mean": mean,
        "std": std,
        "analysis": analysis,
        "covariance": cov,
        "eigenvalues": eigenvalues,
        "eigenvectors": eigenvectors,
        "T": T,
        "Y_full": Y_full,
        "Y_reduced": Y_reduced,
        "energies": energies,
        "X_hat": X_hat,
        "error": error,
    }


# ============================================================
# POROVNANIE
# ============================================================

_W = 16   # šírka stĺpca s hodnotou


def _sep(char="-"):
    return char * 62


def _header(label):
    print(f"\n{_sep()}\n{label}\n{_sep()}")
    print(f"{'':28} {'Homemade':>{_W}} {'NumPy':>{_W}} {'Rozdiel':>{_W}}")


def _row(label, hm_val, np_val):
    diff = abs(hm_val - np_val)
    print(f"  {label:<26} {hm_val:>{_W}.8f} {np_val:>{_W}.8f} {diff:>{_W}.2e}")


def _vec_rows(label, hm_vec, np_vec):
    for i, (h, n) in enumerate(zip(hm_vec, np_vec)):
        _row(f"{label}[{i}]", h, n)


def _mat_rows(label, hm_mat, np_mat):
    for i, (hr, nr) in enumerate(zip(hm_mat, np_mat)):
        for j, (h, n) in enumerate(zip(hr, nr)):
            _row(f"{label}[{i}][{j}]", h, n)


def compare_pca(data, n_components=1, standardize=False):
    n = len(data)
    dim = len(data[0])
    std_label = "ZAP" if standardize else "VYP"

    print("\n" + "=" * 62)
    print("POROVNANIE PCA IMPLEMENTÁCIÍ")
    print("=" * 62)
    print(f"  Dáta:            {n} bodov, {dim}D")
    print(f"  Komponenty:      {n_components}")
    print(f"  Štandardizácia:  {std_label}")

    # --- Meranie času ---
    t0 = time.perf_counter()
    hm = core.run_pca(data, n_components, standardize=standardize)
    t_hm = time.perf_counter() - t0

    t0 = time.perf_counter()
    np_res = run_pca_numpy(data, n_components, standardize=standardize)
    t_np = time.perf_counter() - t0

    # --- 1. Stredný vektor ---
    _header("1. Stredný vektor μ")
    _vec_rows("μ", hm["mean"], np_res["mean"])

    # --- 2. Centrované dáta ---
    _header("2. Centrované dáta Xc = X - μ")
    hm_xc = hm["centered_data"]
    np_xc = np_res["analysis"] if not standardize else (
        np.array(hm["centered_data"])  # centrované pred štand.
    )
    if not standardize:
        for i, (hr, nr) in enumerate(zip(hm_xc, np_xc)):
            _vec_rows(f"xc{i + 1}", hr, nr.tolist())

    # --- 3. Štandardizácia (ak je zapnutá) ---
    if standardize:
        _header("3. Smerodajná odchýlka σ")
        _vec_rows("σ", hm["standard_deviation"], np_res["std"].tolist())

        _header("4. Štandardizované dáta Z")
        for i, (hr, nr) in enumerate(zip(hm["analysis_data"], np_res["analysis"])):
            _vec_rows(f"z{i + 1}", hr, nr.tolist())

    # --- Kovariančná matica ---
    step = "5" if standardize else "3"
    name = "Σz" if standardize else "Σx"
    _header(f"{step}. Kovariančná matica {name}")
    _mat_rows(name, hm["covariance"], np_res["covariance"].tolist())

    # --- Vlastné čísla ---
    step = "6" if standardize else "4"
    _header(f"{step}. Vlastné čísla λ")
    hm_evals = [c["eigenvalue"] for c in hm["components"]]
    np_evals = np_res["eigenvalues"].tolist()
    for i, (h, n_) in enumerate(zip(hm_evals, np_evals)):
        _row(f"λ{i + 1}", h, n_)

    # --- Vlastné vektory ---
    step = "6" if standardize else "4"
    _header(f"{step}. Vlastné vektory v")
    for i, component in enumerate(hm["components"]):
        np_ev = np_res["eigenvectors"][:, i].tolist()
        _vec_rows(f"v{i + 1}", component["eigenvector"], np_ev)

    # --- Energia ---
    step = "7" if standardize else "5"
    _header(f"{step}. Energia komponentov")
    hm_en = hm["energies"]
    np_en = np_res["energies"].tolist()
    for i, (h, n_) in enumerate(zip(hm_en, np_en)):
        _row(f"PC{i + 1}", h, n_)

    # --- Transformačná matica T ---
    step = "8" if standardize else "6"
    _header(f"{step}. Transformačná matica T")
    _mat_rows("T", hm["transformation_matrix"], np_res["T"].tolist())

    # --- Transformované dáta (plné 2D) ---
    step = "9" if standardize else "7"
    _header(f"{step}. Transformované dáta Y = analysis * T")
    for i, (hr, nr) in enumerate(zip(hm["transformed_2d"], np_res["Y_full"])):
        _vec_rows(f"y{i + 1}", hr, nr.tolist())

    # --- Redukované dáta ---
    step = "10" if standardize else "8"
    _header(f"{step}. Redukované dáta (k = {n_components})")
    for i, (hr, nr) in enumerate(zip(hm["reduced_data"], np_res["Y_reduced"])):
        label = f"y_red{i + 1}"
        _vec_rows(label, hr, nr.tolist())

    # --- Rekonštrukcia ---
    step = "Bonus"
    _header(f"{step}: Rekonštruované dáta X_hat")
    for i, (hr, nr) in enumerate(zip(hm["reconstructed_data"], np_res["X_hat"])):
        _vec_rows(f"x_hat{i + 1}", hr, nr.tolist())

    _header("Bonus: Rekonštrukčná chyba E_rec")
    _row("E_rec", hm["reconstruction_error"], np_res["error"])

    # --- Čas ---
    print(f"\n{_sep()}")
    print("Čas výpočtu")
    print(_sep())
    print(f"  {'Homemade':26} {t_hm * 1000:>{_W}.4f} ms")
    print(f"  {'NumPy':26} {t_np * 1000:>{_W}.4f} ms")
    if t_np > 1e-9:
        ratio = t_hm / t_np
        print(f"  {'Pomer (Homemade / NumPy)':26} {ratio:>{_W}.2f} ×")

    print(f"\n{_sep()}")
    print("Poznámka k znamienkam vlastných vektorov:")
    print("  v a -v sú matematicky ekvivalentné.")
    print("  Homemade: PC1 → v[0] ≥ 0 | PC2 → v[1] ≥ 0")
    print("  NumPy:    rovnaká konvencia (aplikovaná ručne)")
    print("  Ak je Rozdiel ≈ 0, implementácie sú numericky zhodné.")
    print(_sep())


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Porovnanie homemade PCA vs NumPy PCA."
    )
    parser.add_argument("--csv", type=str, default=None,
                        help="Cesta k CSV súboru s 2D dátami.")
    parser.add_argument("--components", type=int, default=1,
                        help="Počet komponentov: 1 alebo 2.")
    parser.add_argument("--standardize", action="store_true",
                        help="Použiť štandardizáciu Z = (X - μ) / σ.")
    args = parser.parse_args()

    if args.csv is not None:
        data = core.load_csv(args.csv)
    else:
        data = [row[:] for row in DEMO_DATA]

    compare_pca(data, n_components=args.components, standardize=args.standardize)
