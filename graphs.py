import tkinter as tk


POINT_COLOR = "#111111"
MEAN_COLOR = "#f39c12"
PC1_COLOR = "#1f77b4"
PC2_COLOR = "#d62728"
AXIS_COLOR = "#777777"


# ------------------------------------------------------------
# Pomocné funkcie pre vykresľovanie
# ------------------------------------------------------------

def _format_tick(value):
    if abs(value) < 1e-10:
        value = 0.0
    return f"{value:.0f}" if abs(value) >= 10 else f"{value:.2f}"


def _compute_plot_limits(points, extra_points=None):
    all_points = [p for p in points if len(p) >= 2]
    if extra_points:
        all_points += [p for p in extra_points if len(p) >= 2]
    if not all_points:
        return -1.0, 1.0, -1.0, 1.0

    min_x = min(p[0] for p in all_points)
    max_x = max(p[0] for p in all_points)
    min_y = min(p[1] for p in all_points)
    max_y = max(p[1] for p in all_points)

    rx = max(max_x - min_x, 1e-12)
    ry = max(max_y - min_y, 1e-12)
    return min_x - rx * 0.22, max_x + rx * 0.22, min_y - ry * 0.22, max_y + ry * 0.22


def _compute_axis_scale(points):
    min_x, max_x, min_y, max_y = _compute_plot_limits(points)
    data_range = max(max_x - min_x, max_y - min_y, 1e-12)
    return data_range * 0.45


def _map_to_canvas(point, min_x, max_x, min_y, max_y, width, height, padding):
    cx = padding + (point[0] - min_x) / (max_x - min_x) * (width - 2 * padding)
    cy = height - padding - (point[1] - min_y) / (max_y - min_y) * (height - 2 * padding)
    return cx, cy


def _generate_ticks(min_value, max_value, count=5):
    if abs(max_value - min_value) < 1e-12:
        return [min_value]
    step = (max_value - min_value) / count
    return [min_value + i * step for i in range(count + 1)]


def _draw_axes(canvas, min_x, max_x, min_y, max_y, width, height, padding,
               x_label="x", y_label="y"):
    if min_y <= 0.0 <= max_y:
        _, x_axis_y = _map_to_canvas([0.0, 0.0], min_x, max_x, min_y, max_y,
                                      width, height, padding)
    else:
        x_axis_y = height - padding

    if min_x <= 0.0 <= max_x:
        y_axis_x, _ = _map_to_canvas([0.0, 0.0], min_x, max_x, min_y, max_y,
                                      width, height, padding)
    else:
        y_axis_x = padding

    canvas.create_line(padding, x_axis_y, width - padding, x_axis_y,
                       fill=AXIS_COLOR, width=1)
    canvas.create_line(y_axis_x, padding, y_axis_x, height - padding,
                       fill=AXIS_COLOR, width=1)

    for tick in _generate_ticks(min_x, max_x):
        tx, _ = _map_to_canvas([tick, 0.0], min_x, max_x, min_y, max_y,
                                width, height, padding)
        canvas.create_line(tx, x_axis_y - 4, tx, x_axis_y + 4, fill=AXIS_COLOR)
        label_y = x_axis_y + 16 if x_axis_y + 16 <= height - 10 else x_axis_y - 14
        canvas.create_text(tx, label_y, text=_format_tick(tick),
                           font=("Arial", 8), fill=AXIS_COLOR)

    for tick in _generate_ticks(min_y, max_y):
        _, ty = _map_to_canvas([0.0, tick], min_x, max_x, min_y, max_y,
                                width, height, padding)
        canvas.create_line(y_axis_x - 4, ty, y_axis_x + 4, ty, fill=AXIS_COLOR)
        label_x = y_axis_x - 24 if y_axis_x - 24 >= 12 else y_axis_x + 26
        canvas.create_text(label_x, ty, text=_format_tick(tick),
                           font=("Arial", 8), fill=AXIS_COLOR)

    canvas.create_text(width - padding + 16, x_axis_y, text=x_label,
                       font=("Arial", 10, "bold"), fill=AXIS_COLOR)
    canvas.create_text(y_axis_x, padding - 16, text=y_label,
                       font=("Arial", 10, "bold"), fill=AXIS_COLOR)


def _draw_legend(canvas, items, x, y):
    line_height = 18
    box_height = 12 + len(items) * line_height
    canvas.create_rectangle(x, y, x + 175, y + box_height, fill="white", outline="#bbbbbb")
    cy = y + 14
    for item in items:
        color = item["color"]
        label = item["label"]
        item_type = item.get("type", "line")
        if item_type == "point":
            canvas.create_oval(x + 10, cy - 5, x + 20, cy + 5,
                               fill=color, outline=color)
        elif item_type == "mean":
            canvas.create_oval(x + 10, cy - 5, x + 20, cy + 5,
                               fill="white", outline=color, width=2)
        else:
            dash = (6, 4) if item.get("dash") else None
            canvas.create_line(x + 8, cy, x + 24, cy, fill=color, width=3, dash=dash)
        canvas.create_text(x + 32, cy, text=label, anchor="w", font=("Arial", 9))
        cy += line_height


# ------------------------------------------------------------
# Konkrétne grafy
# ------------------------------------------------------------

def _draw_scatter(canvas, points, title, label_prefix, point_color,
                  x_label="x", y_label="y"):
    canvas.delete("all")
    width = int(canvas["width"])
    height = int(canvas["height"])
    padding = 65

    min_x, max_x, min_y, max_y = _compute_plot_limits(points)
    canvas.create_text(width / 2, 22, text=title, font=("Arial", 13, "bold"))
    _draw_axes(canvas, min_x, max_x, min_y, max_y, width, height, padding, x_label, y_label)

    for i, point in enumerate(points):
        if len(point) < 2:
            continue
        x, y = _map_to_canvas(point, min_x, max_x, min_y, max_y, width, height, padding)
        canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=point_color, outline=point_color)
        canvas.create_text(x + 14, y - 10, text=f"{label_prefix}{i + 1}", font=("Arial", 9))

    _draw_legend(canvas, [
        {"label": "dátové body", "color": point_color, "type": "point"},
        {"label": "číslované osi", "color": AXIS_COLOR, "type": "line"},
    ], x=15, y=44)


def _draw_with_pca_axes(canvas, plot_data, mean, components, title,
                        label_prefix, data_label, mean_label,
                        x_label="x", y_label="y"):
    canvas.delete("all")
    width = int(canvas["width"])
    height = int(canvas["height"])
    padding = 65
    axis_scale = _compute_axis_scale(plot_data)

    extra = [mean]
    for c in components:
        v = c["eigenvector"]
        extra.append([mean[0] + v[0] * axis_scale, mean[1] + v[1] * axis_scale])
        extra.append([mean[0] - v[0] * axis_scale, mean[1] - v[1] * axis_scale])

    min_x, max_x, min_y, max_y = _compute_plot_limits(plot_data, extra)
    canvas.create_text(width / 2, 22, text=title, font=("Arial", 13, "bold"))
    _draw_axes(canvas, min_x, max_x, min_y, max_y, width, height, padding, x_label, y_label)

    for i, point in enumerate(plot_data):
        x, y = _map_to_canvas(point, min_x, max_x, min_y, max_y, width, height, padding)
        canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=POINT_COLOR, outline=POINT_COLOR)
        canvas.create_text(x + 14, y - 10, text=f"{label_prefix}{i + 1}", font=("Arial", 9))

    mx, my = _map_to_canvas(mean, min_x, max_x, min_y, max_y, width, height, padding)
    canvas.create_oval(mx - 5, my - 5, mx + 5, my + 5, fill="white", outline=MEAN_COLOR, width=3)
    canvas.create_text(mx + 18, my + 12, text=mean_label,
                       font=("Arial", 11, "bold"), fill=MEAN_COLOR)

    pc_colors = [PC1_COLOR, PC2_COLOR]
    for i, component in enumerate(components):
        v = component["eigenvector"]
        color = pc_colors[i]
        pos = [mean[0] + v[0] * axis_scale, mean[1] + v[1] * axis_scale]
        neg = [mean[0] - v[0] * axis_scale, mean[1] - v[1] * axis_scale]
        p1 = _map_to_canvas(pos, min_x, max_x, min_y, max_y, width, height, padding)
        p2 = _map_to_canvas(neg, min_x, max_x, min_y, max_y, width, height, padding)
        canvas.create_line(p2[0], p2[1], p1[0], p1[1], fill=color, width=3, dash=(8, 5))
        canvas.create_text(p1[0] + 18, p1[1], text=f"PC{i + 1}",
                           font=("Arial", 10, "bold"), fill=color)

    _draw_legend(canvas, [
        {"label": data_label, "color": POINT_COLOR, "type": "point"},
        {"label": mean_label, "color": MEAN_COLOR, "type": "mean"},
        {"label": "PC1 os", "color": PC1_COLOR, "type": "line", "dash": True},
        {"label": "PC2 os", "color": PC2_COLOR, "type": "line", "dash": True},
        {"label": "číslované osi", "color": AXIS_COLOR, "type": "line"},
    ], x=15, y=44)


# ------------------------------------------------------------
# Vstupný bod vizualizácie
# ------------------------------------------------------------

def visualize_pca(original_data, centered_data, analysis_data, transformed_2d,
                  mean, components, standardize, parent=None):
    """
    parent=None      → vytvorí samostatné okno Tk + spustí mainloop (CLI mód)
    parent=<widget>  → otvorí Toplevel v existujúcej GUI aplikácii
    """
    if parent is None:
        window = tk.Tk()
    else:
        window = tk.Toplevel(parent)

    window.title("PCA 2D – grafy")

    canvas_left = tk.Canvas(window, width=560, height=560, bg="white")
    canvas_mid = tk.Canvas(window, width=560, height=560, bg="white")
    canvas_right = tk.Canvas(window, width=560, height=560, bg="white")

    canvas_left.grid(row=0, column=0, padx=10, pady=10)
    canvas_mid.grid(row=0, column=1, padx=10, pady=10)
    canvas_right.grid(row=1, column=0, columnspan=2, padx=10, pady=10)

    if standardize:
        _draw_scatter(
            canvas_left, original_data,
            "1. Pôvodné dáta X", "x", POINT_COLOR, "x", "y"
        )
        _draw_with_pca_axes(
            canvas_mid, analysis_data, [0.0, 0.0], components,
            "2. Štandardizované dáta + PCA osi",
            "z", "štandardizované body", "0", "z1", "z2"
        )
        graph3_title = "3. PCA transformácia Y = Z * T"
    else:
        _draw_scatter(
            canvas_left, original_data,
            "1. Pôvodné dáta X", "x", POINT_COLOR, "x", "y"
        )
        _draw_with_pca_axes(
            canvas_mid, original_data, mean, components,
            "2. Pôvodné dáta + PCA osi cez μ",
            "x", "pôvodné body", "μ"
        )
        graph3_title = "3. PCA transformácia Y = Xc * T"

    _draw_scatter(canvas_right, transformed_2d, graph3_title, "y", "#9467bd", "PC1", "PC2")

    if parent is None:
        window.mainloop()
