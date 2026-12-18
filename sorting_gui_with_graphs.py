#!/usr/bin/env python3
"""
Sorting Algorithms – GUI with Embedded Runtime Graphs

This file does NOT modify sorting_suite.py.
It only imports from it and adds a new GUI that:

- Runs a single algorithm and shows:
    * Text output
    * Line graph: runtime vs input size

- Compares selected algorithms and shows:
    * Text output
    * Line graph: runtime vs input size for all selected algorithms

Make sure this file is in the SAME FOLDER as sorting_suite.py.
"""

import time
import tkinter as tk
from tkinter import ttk, messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Import your existing code (no changes needed there)
from sorting_suite import (
    available_algorithms,
    generate_input,
    is_sorted,
    time_algorithm,
)

# -----------------------------
# Graph Helpers
# -----------------------------
def show_line_graph_single(parent, algo_name, sizes, times):
    """Show a line graph for ONE algorithm: runtime vs input size."""
    win = tk.Toplevel(parent)
    win.title(f"Runtime Graph - {algo_name}")
    win.geometry("720x480")

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)

    ax.plot(sizes, times, marker="o")
    ax.set_title(f"Runtime vs Input Size - {algo_name}")
    ax.set_xlabel("Input Size (n)")
    ax.set_ylabel("Runtime (seconds)")
    ax.grid(True)

    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)


def show_line_graph_compare(parent, algo_names, sizes, times_dict):
    """
    Show a line graph for MULTIPLE algorithms:
    each algorithm is one line over input sizes.
    times_dict: {algo_name: [t1, t2, ...]} same length as sizes
    """
    win = tk.Toplevel(parent)
    win.title("Runtime Graph - Algorithm Comparison")
    win.geometry("720x480")

    fig = Figure(figsize=(7, 4), dpi=100)
    ax = fig.add_subplot(111)

    for name in algo_names:
        ax.plot(sizes, times_dict[name], marker="o", label=name)

    ax.set_title("Runtime vs Input Size - Comparison")
    ax.set_xlabel("Input Size (n)")
    ax.set_ylabel("Runtime (seconds)")
    ax.grid(True)
    ax.legend()

    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)


# -----------------------------
# Main GUI with Graphs
# -----------------------------
def launch_gui_with_graphs():
    algos = available_algorithms()

    root = tk.Tk()
    root.title("Sorting Algorithms: Runtime + Graphs")
    root.geometry("820x640")

    frm = ttk.Frame(root, padding=12)
    frm.pack(fill="both", expand=True)

    # --- Controls: algorithm, size, distribution, seed
    ttk.Label(frm, text="Algorithm:").grid(row=0, column=0, sticky="w")
    algo_var = tk.StringVar(value="Merge Sort")
    algo_cb = ttk.Combobox(
        frm,
        textvariable=algo_var,
        values=list(algos.keys()),
        state="readonly",
        width=35,
    )
    algo_cb.grid(row=0, column=1, sticky="w", pady=2)

    ttk.Label(frm, text="Base Input Size (n):").grid(row=1, column=0, sticky="w")
    n_var = tk.StringVar(value="5000")
    n_entry = ttk.Entry(frm, textvariable=n_var, width=12)
    n_entry.grid(row=1, column=1, sticky="w", pady=2)

    ttk.Label(frm, text="Distribution:").grid(row=2, column=0, sticky="w")
    dist_var = tk.StringVar(value="random")
    dist_cb = ttk.Combobox(
        frm,
        textvariable=dist_var,
        values=["random", "sorted", "reversed", "few_unique"],
        state="readonly",
        width=35,
    )
    dist_cb.grid(row=2, column=1, sticky="w", pady=2)

    ttk.Label(frm, text="Random Seed:").grid(row=3, column=0, sticky="w")
    seed_var = tk.StringVar(value="42")
    seed_entry = ttk.Entry(frm, textvariable=seed_var, width=12)
    seed_entry.grid(row=3, column=1, sticky="w", pady=2)

    # Custom data (optional)
    ttk.Label(frm, text="Custom data (comma-separated, optional):").grid(
        row=4, column=0, sticky="w"
    )
    data_var = tk.StringVar(value="")
    data_entry = ttk.Entry(frm, textvariable=data_var, width=70)
    data_entry.grid(row=4, column=1, columnspan=2, sticky="we", pady=2)

    # --- Buttons
    single_btn = ttk.Button(frm, text="Run Single (with Graph)", width=24)
    single_btn.grid(row=5, column=0, pady=8, sticky="w")

    compare_btn = ttk.Button(frm, text="Compare Selected (with Graph)", width=30)
    compare_btn.grid(row=5, column=1, pady=8, sticky="w")

    # --- Checkboxes for comparison
    ttk.Label(frm, text="Select algorithms to compare:").grid(
        row=6, column=0, sticky="w", pady=(10, 0)
    )
    checks_frame = ttk.Frame(frm)
    checks_frame.grid(row=7, column=0, columnspan=3, sticky="we")

    chk_vars = {}
    default_selected = {"Merge Sort", "Heap Sort", "Quick Sort (median-of-3)"}
    for i, name in enumerate(algos.keys()):
        v = tk.BooleanVar(value=(name in default_selected))
        chk = ttk.Checkbutton(checks_frame, text=name, variable=v)
        chk.grid(row=i // 2, column=i % 2, sticky="w", padx=4, pady=2)
        chk_vars[name] = v

    # --- Output text box
    ttk.Label(frm, text="Output:").grid(row=8, column=0, sticky="w", pady=(10, 0))
    text = tk.Text(frm, height=14, wrap="word")
    text.grid(row=9, column=0, columnspan=3, sticky="nsew")
    frm.rowconfigure(9, weight=1)
    frm.columnconfigure(2, weight=1)

    # -----------------------------
    # Helper: parse or generate data
    # -----------------------------
    def parse_data_or_generate_once():
        """
        Returns:
            list[int] or [] on error
        This is used for the *text output only* (single run),
        not for the graph.
        """
        raw = data_var.get().strip()
        if raw:
            try:
                return [int(x.strip()) for x in raw.split(",") if x.strip()]
            except Exception as e:
                messagebox.showerror("Invalid input", f"Could not parse numbers: {e}")
                return []
        else:
            try:
                n = int(n_var.get())
                seed = int(seed_var.get())
            except ValueError:
                messagebox.showerror(
                    "Invalid input", "Base input size and seed must be integers."
                )
                return []
            return generate_input(n, dist_var.get(), seed)

    def compute_size_series():
        """
        Build a list of input sizes for the graph, based on the base n.
        Example: base n = 5000 -> sizes = [1000, 2500, 5000, 7500, 10000]
        """
        try:
            n_base = int(n_var.get())
        except ValueError:
            messagebox.showerror("Invalid n", "Base input size must be an integer.")
            return []

        if n_base <= 0:
            messagebox.showerror("Invalid n", "Base input size must be positive.")
            return []

        # Make a nice increasing series around n_base
        sizes = sorted(set([
            max(50, n_base // 5),
            max(100, n_base // 2),
            n_base,
            int(n_base * 1.5),
            n_base * 2,
        ]))
        return sizes

    # -----------------------------
    # Single Algorithm + Graph
    # -----------------------------
    def do_run_single_with_graph():
        algo_name = algo_var.get()
        spec = algos[algo_name]

        # For text output, use the custom or base single dataset
        data = parse_data_or_generate_once()
        if not data:
            return

        # Single sort + text result
        start = time.perf_counter()
        sorted_data = spec.func(data)
        dt = time.perf_counter() - start

        text.insert(
            "end",
            f"[Single] {algo_name}: {dt*1000.0:.3f} ms | sorted={is_sorted(sorted_data)}\n",
        )
        text.insert("end", f"Input (first 50):  {data[:50]}\n")
        text.insert("end", f"Output (first 50): {sorted_data[:50]}\n\n")
        text.see("end")

        # For the GRAPH we use multiple input sizes and *fresh random data*
        sizes = compute_size_series()
        if not sizes:
            return

        try:
            seed = int(seed_var.get())
        except ValueError:
            seed = 42

        dist = dist_var.get()
        runtimes = []

        for i, n in enumerate(sizes):
            # To keep things reproducible, vary the seed slightly per size
            data_n = generate_input(n, dist, seed + i)
            t, ok = time_algorithm(spec, data_n)
            runtimes.append(t)

        show_line_graph_single(root, algo_name, sizes, runtimes)

    # -----------------------------
    # Compare Algorithms + Graph
    # -----------------------------
    def do_compare_with_graph():
        selected = [name for name, v in chk_vars.items() if v.get()]
        if not selected:
            messagebox.showinfo(
                "Nothing selected", "Please select at least one algorithm to compare."
            )
            return

        sizes = compute_size_series()
        if not sizes:
            return

        try:
            seed = int(seed_var.get())
        except ValueError:
            seed = 42
        dist = dist_var.get()

        text.insert(
            "end",
            f"Comparing {len(selected)} algorithms on multiple input sizes: {sizes}\n",
        )

        # For each algorithm, store list of runtimes
        times_dict = {name: [] for name in selected}

        for i, n in enumerate(sizes):
            # For fairness, we generate ONE dataset per size and reuse it
            base_data = generate_input(n, dist, seed + i)

            text.insert("end", f"\nInput size n = {n}\n")
            for name in selected:
                spec = algos[name]
                # Each algorithm gets a fresh copy of the SAME data
                data_n = list(base_data)
                t, ok = time_algorithm(spec, data_n)
                times_dict[name].append(t)
                text.insert(
                    "end",
                    f"  {name}: {t*1000.0:9.3f} ms   sorted={ok}\n",
                )

        text.insert("end", "\n")
        text.see("end")

        show_line_graph_compare(root, selected, sizes, times_dict)

    # Bind buttons
    single_btn.config(command=do_run_single_with_graph)
    compare_btn.config(command=do_compare_with_graph)

    root.mainloop()


# -----------------------------
# Entrypoint
# -----------------------------
if __name__ == "__main__":
    launch_gui_with_graphs()
