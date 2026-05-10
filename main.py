import argparse
import sys

import core
import graphs


DEMO_DATA = [
    [0.0, 0.0],
    [1.0, 1.0],
    [2.0, 3.0],
]


def main():
    parser = argparse.ArgumentParser(
        description="PCA 2D bez numpy/sklearn, vlastná implementácia."
    )
    parser.add_argument("--csv", type=str, default=None,
                        help="Cesta k CSV súboru s 2D dátami.")
    parser.add_argument("--components", type=int, default=1,
                        help="Počet ponechaných komponentov: 1 alebo 2.")
    parser.add_argument("--standardize", action="store_true",
                        help="Pred PCA použiť štandardizáciu Z = (X - μ) / σ.")
    parser.add_argument("--no-plot", action="store_true",
                        help="Nevykresľovať grafy.")
    args = parser.parse_args()

    if args.csv is not None:
        try:
            data = core.load_csv(args.csv)
        except OSError as exc:
            print(f"Chyba: {exc}", file=sys.stderr)
            sys.exit(1)
    else:
        data = [row[:] for row in DEMO_DATA]

    try:
        results = core.run_pca(data, args.components, standardize=args.standardize)
    except ValueError as exc:
        print(f"Chyba: {exc}", file=sys.stderr)
        sys.exit(1)

    print(core.format_results(data, results))

    if not args.no_plot:
        graphs.visualize_pca(
            original_data=data,
            centered_data=results["centered_data"],
            analysis_data=results["analysis_data"],
            transformed_2d=results["transformed_2d"],
            mean=results["mean"],
            components=results["components"],
            standardize=results["standardize"],
        )


if __name__ == "__main__":
    main()
