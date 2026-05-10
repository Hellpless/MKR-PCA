import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import core
import graphs


DEMO_DATA = [
    [0.0, 0.0],
    [1.0, 1.0],
    [2.0, 3.0],
]


def _parse_manual(text):
    data = []
    for line_num, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        parts = line.split(",")
        if len(parts) < 2:
            raise ValueError(
                f"Riadok {line_num}: '{line}'\nZadajte dve hodnoty oddelené čiarkou."
            )
        try:
            data.append([float(parts[0].strip()), float(parts[1].strip())])
        except ValueError:
            raise ValueError(
                f"Riadok {line_num}: '{line}'\nZadajte čísla oddelené čiarkou."
            )
    return data


class PcaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PCA 2D – vlastná implementácia")
        self.resizable(True, True)
        self._results = None
        self._data = None
        self._build_ui()

    # ----------------------------------------------------------
    # Stavba UI
    # ----------------------------------------------------------

    def _build_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)
        self._build_left_panel()
        self._build_right_panel()

    def _build_left_panel(self):
        left = ttk.Frame(self, padding=16)
        left.grid(row=0, column=0, sticky="ns")
        left.columnconfigure(0, weight=1)

        row = 0

        ttk.Label(left, text="PCA 2D", font=("Arial", 15, "bold")).grid(
            row=row, column=0, sticky="w")
        row += 1
        ttk.Label(left, text="vlastná implementácia", font=("Arial", 9),
                  foreground="#888888").grid(row=row, column=0, sticky="w", pady=(0, 10))
        row += 1
        ttk.Separator(left, orient="horizontal").grid(
            row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        # --- Zdroj dát ---
        ttk.Label(left, text="Zdroj dát:", font=("Arial", 10, "bold")).grid(
            row=row, column=0, sticky="w")
        row += 1

        self._source_var = tk.StringVar(value="demo")

        # Demo
        ttk.Radiobutton(left, text="Demo dáta", variable=self._source_var,
                        value="demo", command=self._toggle_source).grid(
            row=row, column=0, sticky="w")
        row += 1
        self._demo_frame = ttk.Frame(left)
        self._demo_frame.grid(row=row, column=0, sticky="ew", padx=(18, 0), pady=(0, 4))
        ttk.Label(self._demo_frame, text="[0,0]  [1,1]  [2,3]",
                  font=("Courier", 8), foreground="#aaaaaa").pack(anchor="w")
        row += 1

        # CSV
        ttk.Radiobutton(left, text="CSV súbor", variable=self._source_var,
                        value="csv", command=self._toggle_source).grid(
            row=row, column=0, sticky="w")
        row += 1
        self._csv_frame = ttk.Frame(left)
        self._csv_frame.grid(row=row, column=0, sticky="ew", padx=(18, 0), pady=(0, 4))
        self._csv_var = tk.StringVar()
        self._csv_entry = ttk.Entry(self._csv_frame, textvariable=self._csv_var, width=18)
        self._csv_entry.pack(side="left")
        ttk.Button(self._csv_frame, text="…", width=3,
                   command=self._browse_file).pack(side="left", padx=(4, 0))
        row += 1

        # Manuálne
        ttk.Radiobutton(left, text="Manuálne zadanie", variable=self._source_var,
                        value="manual", command=self._toggle_source).grid(
            row=row, column=0, sticky="w")
        row += 1
        self._manual_frame = ttk.Frame(left)
        self._manual_frame.grid(row=row, column=0, sticky="ew", padx=(18, 0), pady=(0, 4))
        inner = tk.Frame(self._manual_frame, bd=1, relief="sunken")
        inner.pack(fill="x")
        self._manual_text = tk.Text(inner, width=20, height=6, font=("Courier", 9),
                                    wrap="none", relief="flat", padx=4, pady=4)
        msb = ttk.Scrollbar(inner, command=self._manual_text.yview)
        self._manual_text.configure(yscrollcommand=msb.set)
        self._manual_text.pack(side="left", fill="both", expand=True)
        msb.pack(side="right", fill="y")
        self._manual_text.insert("1.0", "0.0, 0.0\n1.0, 1.0\n2.0, 3.0")
        ttk.Label(self._manual_frame,
                  text="každý riadok = bod  (x, y)",
                  font=("Arial", 8), foreground="#888888").pack(anchor="w", pady=(3, 0))
        row += 1

        self._csv_frame.grid_remove()
        self._manual_frame.grid_remove()

        ttk.Separator(left, orient="horizontal").grid(
            row=row, column=0, sticky="ew", pady=10)
        row += 1

        # --- Štandardizácia ---
        self._std_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(left, text="Štandardizácia  Z = (X−μ)/σ",
                        variable=self._std_var).grid(
            row=row, column=0, sticky="w", pady=(0, 10))
        row += 1

        ttk.Separator(left, orient="horizontal").grid(
            row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        # --- Počet komponentov ---
        ttk.Label(left, text="Počet komponentov:", font=("Arial", 10)).grid(
            row=row, column=0, sticky="w")
        row += 1
        self._components_var = tk.IntVar(value=1)
        comp_frame = ttk.Frame(left)
        comp_frame.grid(row=row, column=0, sticky="w", pady=(4, 10))
        ttk.Radiobutton(comp_frame, text="1", variable=self._components_var,
                        value=1).pack(side="left")
        ttk.Radiobutton(comp_frame, text="2", variable=self._components_var,
                        value=2).pack(side="left", padx=(10, 0))
        row += 1

        ttk.Separator(left, orient="horizontal").grid(
            row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        # --- Tlačidlá ---
        self._run_btn = ttk.Button(left, text="Spustiť PCA  ▶", command=self._run_pca)
        self._run_btn.grid(row=row, column=0, sticky="ew", pady=(0, 5))
        row += 1

        self._graph_btn = ttk.Button(left, text="Zobraziť grafy",
                                     command=self._show_graphs, state="disabled")
        self._graph_btn.grid(row=row, column=0, sticky="ew", pady=(0, 5))
        row += 1

        self._clear_btn = ttk.Button(left, text="Vymazať výstup",
                                     command=self._clear_output, state="disabled")
        self._clear_btn.grid(row=row, column=0, sticky="ew")
        row += 1

        # --- Stav ---
        self._status_var = tk.StringVar(value="Pripravený.")
        ttk.Label(left, textvariable=self._status_var, wraplength=215,
                  foreground="#666666", font=("Arial", 9)).grid(
            row=row, column=0, sticky="w", pady=(16, 0))

    def _build_right_panel(self):
        right = ttk.Frame(self, padding=(0, 12, 12, 12))
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)

        ttk.Label(right, text="Výsledky výpočtu",
                  font=("Arial", 10, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 6))

        self._output = tk.Text(
            right, width=64, height=34,
            font=("Courier", 10), state="disabled",
            bg="#f9f9f9", relief="flat", padx=10, pady=10, wrap="none",
        )
        scrollbar_y = ttk.Scrollbar(right, command=self._output.yview)
        scrollbar_x = ttk.Scrollbar(right, orient="horizontal",
                                     command=self._output.xview)
        self._output.configure(yscrollcommand=scrollbar_y.set,
                               xscrollcommand=scrollbar_x.set)
        self._output.grid(row=1, column=0, sticky="nsew")
        scrollbar_y.grid(row=1, column=1, sticky="ns")
        scrollbar_x.grid(row=2, column=0, sticky="ew")

    # ----------------------------------------------------------
    # Akcie
    # ----------------------------------------------------------

    def _toggle_source(self):
        source = self._source_var.get()
        self._demo_frame.grid_remove()
        self._csv_frame.grid_remove()
        self._manual_frame.grid_remove()
        if source == "demo":
            self._demo_frame.grid()
        elif source == "csv":
            self._csv_frame.grid()
        else:
            self._manual_frame.grid()

    def _browse_file(self):
        path = filedialog.askopenfilename(
            title="Vybrať CSV súbor",
            filetypes=[("CSV súbory", "*.csv"), ("Všetky súbory", "*.*")]
        )
        if path:
            self._csv_var.set(path)

    def _get_data(self):
        source = self._source_var.get()
        if source == "demo":
            return [row[:] for row in DEMO_DATA]
        elif source == "csv":
            path = self._csv_var.get().strip()
            if not path:
                raise ValueError("Vyberte CSV súbor.")
            return core.load_csv(path)
        else:
            text = self._manual_text.get("1.0", "end").strip()
            if not text:
                raise ValueError("Zadajte aspoň jeden bod.")
            return _parse_manual(text)

    def _run_pca(self):
        try:
            data = self._get_data()
            if not data:
                messagebox.showerror("Chyba", "Dáta sú prázdne.")
                return

            n = self._components_var.get()
            std = self._std_var.get()
            results = core.run_pca(data, n, standardize=std)
            text = core.format_results(data, results)

            self._data = data
            self._results = results

            self._output.configure(state="normal")
            self._output.delete("1.0", "end")
            self._output.insert("1.0", text)
            self._output.configure(state="disabled")

            self._graph_btn.configure(state="normal")
            self._clear_btn.configure(state="normal")

            std_label = ", štand. ZAP" if std else ""
            self._status_var.set(
                f"Hotovo. {len(data)} bodov, {n} komponent/y{std_label}."
            )

        except ValueError as exc:
            messagebox.showerror("Chyba vstupu", str(exc))
            self._status_var.set("Chyba pri výpočte.")
        except OSError as exc:
            messagebox.showerror("Chyba súboru", str(exc))
            self._status_var.set("Nepodarilo sa načítať súbor.")

    def _show_graphs(self):
        if self._results is None:
            return
        graphs.visualize_pca(
            original_data=self._data,
            centered_data=self._results["centered_data"],
            analysis_data=self._results["analysis_data"],
            transformed_2d=self._results["transformed_2d"],
            mean=self._results["mean"],
            components=self._results["components"],
            standardize=self._results["standardize"],
            parent=self,
        )

    def _clear_output(self):
        self._output.configure(state="normal")
        self._output.delete("1.0", "end")
        self._output.configure(state="disabled")
        self._graph_btn.configure(state="disabled")
        self._clear_btn.configure(state="disabled")
        self._results = None
        self._data = None
        self._status_var.set("Pripravený.")


def main():
    app = PcaApp()
    app.mainloop()


if __name__ == "__main__":
    main()
