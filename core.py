import math
import csv


# ------------------------------------------------------------
# Načítanie dát
# ------------------------------------------------------------

def load_csv(path):
    data = []
    with open(path, "r", encoding="utf-8") as file:
        reader = csv.reader(file)
        for row in reader:
            if len(row) < 2:
                continue
            try:
                data.append([float(row[0]), float(row[1])])
            except ValueError:
                continue
    return data


# ------------------------------------------------------------
# Pomocné matematické funkcie
# ------------------------------------------------------------

def dot(u, v):
    result = 0.0
    for i in range(len(u)):
        result += u[i] * v[i]
    return result


def vector_norm(v):
    total = 0.0
    for value in v:
        total += value * value
    return math.sqrt(total)


def normalize_vector(v):
    length = vector_norm(v)
    if length < 1e-12:
        raise ValueError("Nedá sa normalizovať nulový vektor.")
    return [value / length for value in v]


# ------------------------------------------------------------
# PCA výpočty
# ------------------------------------------------------------

def compute_mean(data):
    n = len(data)
    dimension = len(data[0])
    mean = [0.0] * dimension
    for vector in data:
        for j in range(dimension):
            mean[j] += vector[j]
    for j in range(dimension):
        mean[j] /= n
    return mean


def center_data(data, mean):
    centered_data = []
    for vector in data:
        centered_vector = []
        for j in range(len(vector)):
            centered_vector.append(vector[j] - mean[j])
        centered_data.append(centered_vector)
    return centered_data


def compute_standard_deviation(centered_data):
    n = len(centered_data)
    dimension = len(centered_data[0])
    standard_deviation = [0.0] * dimension
    for vector in centered_data:
        for j in range(dimension):
            standard_deviation[j] += vector[j] * vector[j]
    for j in range(dimension):
        standard_deviation[j] = math.sqrt(standard_deviation[j] / n)
    return standard_deviation


def standardize_data(centered_data, standard_deviation):
    standardized_data = []
    for vector in centered_data:
        standardized_vector = []
        for j in range(len(vector)):
            if standard_deviation[j] < 1e-12:
                standardized_vector.append(0.0)
            else:
                standardized_vector.append(vector[j] / standard_deviation[j])
        standardized_data.append(standardized_vector)
    return standardized_data


def covariance_matrix_2d(data_matrix):
    """Σ = (1/N) * X^T * X"""
    n = len(data_matrix)
    s_xx = s_xy = s_yy = 0.0
    for vector in data_matrix:
        x, y = vector[0], vector[1]
        s_xx += x * x
        s_xy += x * y
        s_yy += y * y
    return [[s_xx / n, s_xy / n], [s_xy / n, s_yy / n]]


def eigenvalues_2x2_symmetric(matrix):
    """λ1,2 = ((a+d) ± sqrt((a-d)²+4b²)) / 2"""
    a = matrix[0][0]
    b = matrix[0][1]
    d = matrix[1][1]
    trace = a + d
    discriminant = math.sqrt((a - d) ** 2 + 4 * b * b)
    return [(trace + discriminant) / 2, (trace - discriminant) / 2]


def eigenvector_for_2x2(matrix, eigenvalue):
    """(A - λI)v = 0  →  v = [b, λ-a]"""
    a = matrix[0][0]
    b = matrix[0][1]
    d = matrix[1][1]
    if abs(b) > 1e-12:
        vector = [b, eigenvalue - a]
    elif abs(a - eigenvalue) < abs(d - eigenvalue):
        vector = [1.0, 0.0]
    else:
        vector = [0.0, 1.0]
    return normalize_vector(vector)


def compute_components_2d(covariance):
    components = []
    for eigenvalue in eigenvalues_2x2_symmetric(covariance):
        components.append({
            "eigenvalue": eigenvalue,
            "eigenvector": eigenvector_for_2x2(covariance, eigenvalue),
        })
    components.sort(key=lambda item: item["eigenvalue"], reverse=True)
    return components


def orient_components_for_visualization(components):
    """v a -v sú ekvivalentné — otočíme pre stabilnejší výpis a krajší 2D graf."""
    oriented_components = []
    for index, component in enumerate(components):
        eigenvalue = component["eigenvalue"]
        eigenvector = component["eigenvector"][:]
        if index == 0 and len(eigenvector) >= 1:
            if eigenvector[0] < 0:
                for j in range(len(eigenvector)):
                    eigenvector[j] *= -1
        elif index == 1 and len(eigenvector) >= 2:
            if eigenvector[1] < 0:
                for j in range(len(eigenvector)):
                    eigenvector[j] *= -1
        else:
            for value in eigenvector:
                if abs(value) > 1e-12:
                    if value < 0:
                        for j in range(len(eigenvector)):
                            eigenvector[j] *= -1
                    break
        oriented_components.append({"eigenvalue": eigenvalue, "eigenvector": eigenvector})
    return oriented_components


def compute_energy(components):
    total = sum(c["eigenvalue"] for c in components)
    if abs(total) < 1e-12:
        return [0.0] * len(components)
    return [c["eigenvalue"] / total for c in components]


def build_transformation_matrix(components):
    dimension = len(components[0]["eigenvector"])
    number_of_components = len(components)
    matrix = []
    for row_index in range(dimension):
        row = []
        for component_index in range(number_of_components):
            row.append(components[component_index]["eigenvector"][row_index])
        matrix.append(row)
    return matrix


def transform_data_by_components(data_matrix, components, number_of_components):
    """Y = X * T"""
    selected_components = components[:number_of_components]
    transformed_data = []
    for vector in data_matrix:
        new_vector = [dot(vector, c["eigenvector"]) for c in selected_components]
        transformed_data.append(new_vector)
    return transformed_data


def reconstruct_data(reduced_data, transformation_matrix, mean, std=None):
    """
    Rekonštruuje dáta späť do pôvodnej mierky.

    transformation_matrix má tvar D x k:
        - D = pôvodná dimenzia dát
        - k = počet ponechaných komponentov
    """
    reconstructed_data = []
    original_dimension = len(mean)

    for reduced_vector in reduced_data:
        reconstructed_vector = []

        for original_index in range(original_dimension):
            processed_value = 0.0

            for component_index in range(len(reduced_vector)):
                processed_value += (
                    reduced_vector[component_index]
                    * transformation_matrix[original_index][component_index]
                )

            if std is None:
                original_value = processed_value + mean[original_index]
            else:
                original_value = processed_value * std[original_index] + mean[original_index]

            reconstructed_vector.append(original_value)

        reconstructed_data.append(reconstructed_vector)

    return reconstructed_data


def reconstruction_error(original_data, reconstructed_data):
    """E_rec = (1/N) * suma ||X_i - X_hat_i||^2"""
    number_of_vectors = len(original_data)
    total_error = 0.0

    for row_index in range(number_of_vectors):
        row_error = 0.0

        for column_index in range(len(original_data[row_index])):
            difference = (
                original_data[row_index][column_index]
                - reconstructed_data[row_index][column_index]
            )
            row_error += difference * difference

        total_error += row_error

    return total_error / number_of_vectors


# ------------------------------------------------------------
# Hlavný výpočet
# ------------------------------------------------------------

def run_pca(data, number_of_components, standardize=False):
    if len(data) < 2:
        raise ValueError("PCA potrebuje aspoň dva trénovacie vektory.")
    if len(data[0]) != 2:
        raise ValueError("Táto verzia podporuje iba 2D dáta.")
    for vector in data:
        if len(vector) != 2:
            raise ValueError("Všetky vektory musia mať rovnakú dimenziu.")
    if number_of_components not in (1, 2):
        raise ValueError("Pre 2D dáta môže byť počet komponentov iba 1 alebo 2.")

    mean = compute_mean(data)
    centered_data = center_data(data, mean)

    standard_deviation = None
    if standardize:
        standard_deviation = compute_standard_deviation(centered_data)
        analysis_data = standardize_data(centered_data, standard_deviation)
    else:
        analysis_data = centered_data

    covariance = covariance_matrix_2d(analysis_data)
    components = orient_components_for_visualization(compute_components_2d(covariance))
    energies = compute_energy(components)
    transformation_matrix = build_transformation_matrix(components)
    transformed_2d = transform_data_by_components(analysis_data, components, 2)
    reduced_data = transform_data_by_components(analysis_data, components, number_of_components)

    selected_transformation_matrix = build_transformation_matrix(components[:number_of_components])
    reconstruction_std = standard_deviation if standardize else None
    reconstructed_data = reconstruct_data(
        reduced_data=reduced_data,
        transformation_matrix=selected_transformation_matrix,
        mean=mean,
        std=reconstruction_std,
    )
    error = reconstruction_error(original_data=data, reconstructed_data=reconstructed_data)

    return {
        "mean": mean,
        "centered_data": centered_data,
        "standardize": standardize,
        "standard_deviation": standard_deviation,
        "analysis_data": analysis_data,
        "covariance": covariance,
        "components": components,
        "energies": energies,
        "transformation_matrix": transformation_matrix,
        "transformed_2d": transformed_2d,
        "reduced_data": reduced_data,
        "reconstructed_data": reconstructed_data,
        "reconstruction_error": error,
    }


# ------------------------------------------------------------
# Formátovanie výstupu
# ------------------------------------------------------------

def _fmt_vec(label, vector):
    return f"{label}: [ " + ", ".join(f"{v:.6f}" for v in vector) + " ]"


def _fmt_mat(label, matrix):
    rows = "\n".join("  [ " + "  ".join(f"{v:10.6f}" for v in row) + " ]" for row in matrix)
    return f"{label}:\n{rows}"


def _sep(char="-"):
    return char * 60


def format_results(data, results):
    std = results["standardize"]
    lines = [
        _sep("="),
        "PCA 2D – vlastná implementácia",
        _sep("="),
        "",
        "Vstupné dáta X:",
    ]
    for vector in data:
        lines.append(_fmt_vec("x", vector))

    lines += ["", _sep(), "1. Stredný vektor μ", _sep(), _fmt_vec("μ", results["mean"])]

    lines += ["", _sep(), "2. Centrované dáta Xc = X - μ", _sep()]
    for vector in results["centered_data"]:
        lines.append(_fmt_vec("xc", vector))

    if std:
        lines += ["", _sep(), "3. Smerodajná odchýlka σ", _sep(),
                  _fmt_vec("σ", results["standard_deviation"])]
        lines += ["", _sep(), "4. Štandardizované dáta Z = (X - μ) / σ", _sep()]
        for vector in results["analysis_data"]:
            lines.append(_fmt_vec("z", vector))
        cov_step, cov_name, cov_formula = "5", "Σz", "Σz = (1/N) * Z^T * Z"
        eigen_step, energy_step, t_step, y_step, red_step = "6", "7", "8", "9", "10"
        y_rel = "Y = Z * T"
    else:
        cov_step, cov_name, cov_formula = "3", "Σx", "Σx = (1/N) * Xc^T * Xc"
        eigen_step, energy_step, t_step, y_step, red_step = "4", "5", "6", "7", "8"
        y_rel = "Y = Xc * T"

    lines += ["", _sep(), f"{cov_step}. Kovariančná matica {cov_formula}", _sep(),
              _fmt_mat(cov_name, results["covariance"])]

    lines += ["", _sep(), f"{eigen_step}. Vlastné čísla a vlastné vektory", _sep()]
    for i, component in enumerate(results["components"]):
        lines += [
            f"\nKomponent PC{i + 1}:",
            f"λ{i + 1} = {component['eigenvalue']:.6f}",
            _fmt_vec(f"v{i + 1}", component["eigenvector"]),
        ]

    lines += ["", _sep(), f"{energy_step}. Energia komponentov", _sep()]
    cumulative = 0.0
    for i, energy in enumerate(results["energies"]):
        cumulative += energy
        lines.append(f"PC{i + 1}: {energy * 100:.4f} %")
        lines.append(f"Kumulatívne po PC{i + 1}: {cumulative * 100:.4f} %")

    lines += ["", _sep(), f"{t_step}. Transformačná matica T", _sep(),
              _fmt_mat("T", results["transformation_matrix"])]

    lines += ["", _sep(), f"{y_step}. Dáta po PCA transformácii do 2D",
              f"Vzťah: {y_rel}", _sep()]
    for vector in results["transformed_2d"]:
        lines.append(_fmt_vec("y", vector))

    n_comp = len(results["reduced_data"][0]) if results["reduced_data"] else 0
    lines += ["", _sep(), f"{red_step}. Redukované dáta na {n_comp} komponent/y", _sep()]
    for vector in results["reduced_data"]:
        lines.append(_fmt_vec("y_reduced", vector))

    lines += ["", _sep(), "Bonus: Rekonštrukcia po redukcii dimenzie", _sep(),
              "Rekonštruované dáta X_hat:"]
    for vector in results["reconstructed_data"]:
        lines.append(_fmt_vec("x_hat", vector))
    lines += [
        "",
        f"Rekonštrukčná chyba E_rec = {results['reconstruction_error']:.12f}",
        "Rekonštrukčná chyba vyjadruje, koľko informácie sa stratilo po redukcii dimenzie.",
        "Čím je hodnota menšia, tým lepšie redukované komponenty zachovali pôvodné dáta.",
    ]

    lines += ["", _sep(), "Poznámka", _sep(), "Použité je delenie cez N."]
    if std:
        lines += [
            "Štandardizácia: ZAP.",
            "Postup: X → μ → Xc → σ → Z → Σz → vlastné čísla/vektory → T → Y.",
            "Ak má príznak σ = 0, jeho štandardizované hodnoty sa nastavia na 0.",
        ]
    else:
        lines += [
            "Štandardizácia: VYP.",
            "Postup: X → μ → Xc → Σx → vlastné čísla/vektory → T → Y.",
        ]
    lines += [
        "PC osi sú v grafe zobrazené ako farebné čiarkované priamky.",
        "Znamienko PC2 je otočené tak, aby smerovalo do kladných y hodnôt.",
    ]

    return "\n".join(lines)
