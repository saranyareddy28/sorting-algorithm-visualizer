#!/usr/bin/env python3
"""
Sorting Algorithm Suite + GUI
--------------------------------
Implements and compares the following algorithms from scratch:

- Merge Sort
- Heap Sort
- Quick Sort (Regular: pivot=first|last|random)
- Quick Sort (Median-of-3)
- Insertion Sort
- Selection Sort
- Bubble Sort

Features
- Modular functions
- Runtime measurement (seconds, milliseconds)
- Dynamic input (randomly generated or user-provided list)
- No third-party packages
- Tkinter GUI (dropdown/select, input size, run, compare)
- CLI interface for headless runs

Author: Saranya Reddy Pulicherla
"""
from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Callable, List, Tuple, Dict, Any, Optional

# -----------------------------
# Utilities
# -----------------------------
def is_sorted(a: List[int]) -> bool:
    return all(a[i] <= a[i+1] for i in range(len(a)-1))

def copy(a: List[int]) -> List[int]:
    return list(a)

def median3(a: List[int], lo: int, hi: int) -> int:
    """Return index of median-of-three among a[lo], a[mid], a[hi]."""
    mid = (lo + hi) // 2
    trio = [(a[lo], lo), (a[mid], mid), (a[hi], hi)]
    trio.sort(key=lambda x: x[0])
    return trio[1][1]

# -----------------------------
# Insertion Sort
# -----------------------------
def insertion_sort(a: List[int]) -> List[int]:
    arr = copy(a)
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j+1] = arr[j]
            j -= 1
        arr[j+1] = key
    return arr

# -----------------------------
# Selection Sort
# -----------------------------
def selection_sort(a: List[int]) -> List[int]:
    arr = copy(a)
    n = len(arr)
    for i in range(n):
        m = i
        for j in range(i+1, n):
            if arr[j] < arr[m]:
                m = j
        arr[i], arr[m] = arr[m], arr[i]
    return arr

# -----------------------------
# Bubble Sort
# -----------------------------
def bubble_sort(a: List[int]) -> List[int]:
    arr = copy(a)
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n-i-1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr

# -----------------------------
# Merge Sort
# -----------------------------
def _merge(left: List[int], right: List[int]) -> List[int]:
    i = j = 0
    out = []
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out

def merge_sort(a: List[int]) -> List[int]:
    arr = copy(a)
    if len(arr) <= 1: return arr
    mid = len(arr)//2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    return _merge(left, right)

# -----------------------------
# Heap Sort
# -----------------------------
def _heapify(arr: List[int], n: int, i: int):
    largest = i
    l = 2*i + 1
    r = 2*i + 2
    if l < n and arr[l] > arr[largest]:
        largest = l
    if r < n and arr[r] > arr[largest]:
        largest = r
    if largest != i:
        arr[i], arr[largest] = arr[largest], arr[i]
        _heapify(arr, n, largest)

def heap_sort(a: List[int]) -> List[int]:
    arr = copy(a)
    n = len(arr)
    # build max heap
    for i in range(n//2 - 1, -1, -1):
        _heapify(arr, n, i)
    # extract elements
    for i in range(n-1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        _heapify(arr, i, 0)
    return arr

# -----------------------------
# Quick Sort (Regular + Median-of-3)
# -----------------------------
def quick_sort_regular(a: List[int], pivot_strategy: str = "first") -> List[int]:
    """pivot_strategy in {'first','last','random'}"""
    arr = copy(a)
    def partition(lo, hi):
        if pivot_strategy == "first":
            p = lo
        elif pivot_strategy == "last":
            p = hi
        elif pivot_strategy == "random":
            p = random.randint(lo, hi)
        else:
            raise ValueError("pivot_strategy must be first|last|random")
        arr[hi], arr[p] = arr[p], arr[hi]  # move pivot to end
        pivot = arr[hi]
        i = lo - 1
        for j in range(lo, hi):
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
        arr[i+1], arr[hi] = arr[hi], arr[i+1]
        return i+1

    def qsort(lo, hi):
        if lo < hi:
            p = partition(lo, hi)
            qsort(lo, p-1)
            qsort(p+1, hi)
    qsort(0, len(arr)-1)
    return arr

def quick_sort_median3(a: List[int]) -> List[int]:
    arr = copy(a)
    def partition(lo, hi):
        p = median3(arr, lo, hi)
        arr[hi], arr[p] = arr[p], arr[hi]
        pivot = arr[hi]
        i = lo - 1
        for j in range(lo, hi):
            if arr[j] <= pivot:
                i += 1
                arr[i], arr[j] = arr[j], arr[i]
        arr[i+1], arr[hi] = arr[hi], arr[i+1]
        return i+1
    def qsort(lo, hi):
        if lo < hi:
            p = partition(lo, hi)
            qsort(lo, p-1)
            qsort(p+1, hi)
    qsort(0, len(arr)-1)
    return arr

# -----------------------------
# Benchmarking
# -----------------------------
@dataclass
class AlgoSpec:
    name: str
    func: Callable[[List[int]], List[int]]

def generate_input(n: int, distribution: str = "random", seed: Optional[int] = None) -> List[int]:
    rng = random.Random(seed)
    if distribution == "random":
        return [rng.randint(-10**6, 10**6) for _ in range(n)]
    if distribution == "sorted":
        return list(range(n))
    if distribution == "reversed":
        return list(range(n, 0, -1))
    if distribution == "few_unique":
        return [rng.choice([0,1,2,3,4,5,6,7,8,9]) for _ in range(n)]
    raise ValueError("Unknown distribution")

def time_algorithm(algo: AlgoSpec, data: List[int]) -> Tuple[float, bool]:
    start = time.perf_counter()
    out = algo.func(data)
    t = time.perf_counter() - start
    ok = is_sorted(out)
    return t, ok

def available_algorithms() -> Dict[str, AlgoSpec]:
    # Provide several quicksort variants
    algos = {
        "Insertion Sort": AlgoSpec("Insertion Sort", insertion_sort),
        "Selection Sort": AlgoSpec("Selection Sort", selection_sort),
        "Bubble Sort": AlgoSpec("Bubble Sort", bubble_sort),
        "Merge Sort": AlgoSpec("Merge Sort", merge_sort),
        "Heap Sort": AlgoSpec("Heap Sort", heap_sort),
        "Quick Sort (first pivot)": AlgoSpec("Quick Sort (first pivot)", lambda a: quick_sort_regular(a, "first")),
        "Quick Sort (last pivot)": AlgoSpec("Quick Sort (last pivot)", lambda a: quick_sort_regular(a, "last")),
        "Quick Sort (random pivot)": AlgoSpec("Quick Sort (random pivot)", lambda a: quick_sort_regular(a, "random")),
        "Quick Sort (median-of-3)": AlgoSpec("Quick Sort (median-of-3)", quick_sort_median3),
    }
    return algos

# -----------------------------
# CLI
# -----------------------------
def cli():
    import argparse, json
    parser = argparse.ArgumentParser(description="Sorting Algorithm Suite")
    parser.add_argument("--algo", type=str, default=None, help="Algorithm name (or 'all')")
    parser.add_argument("--n", type=int, default=1000, help="Input size (ignored if --data provided)")
    parser.add_argument("--distribution", type=str, default="random", choices=["random","sorted","reversed","few_unique"], help="Input distribution")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--repeats", type=int, default=1, help="Number of repeated runs to average")
    parser.add_argument("--data", type=str, default=None, help="Comma-separated integers to sort (overrides n/distribution)")
    args = parser.parse_args()

    algos = available_algorithms()
    if args.algo is None:
        print("Available algorithms:")
        for k in algos: print(" -", k)
        return

    if args.data:
        data = [int(x.strip()) for x in args.data.split(",") if x.strip()]
    else:
        data = generate_input(args.n, args.distribution, args.seed)

    to_run: List[AlgoSpec]
    if args.algo.lower() == "all":
        to_run = list(algos.values())
    else:
        if args.algo not in algos:
            print("Unknown algo. Choose from:")
            for k in algos: print(" -", k)
            return
        to_run = [algos[args.algo]]

    results = []
    for spec in to_run:
        times = []
        ok = True
        for _ in range(args.repeats):
            t, valid = time_algorithm(spec, data)
            times.append(t); ok = ok and valid
        avg = sum(times)/len(times)
        results.append({"algorithm": spec.name, "avg_seconds": avg, "min_seconds": min(times), "max_seconds": max(times), "valid": ok})

    # Pretty print
    w = max(len(r["algorithm"]) for r in results)
    print(f"{'Algorithm'.ljust(w)}  Avg (s)    Min (s)    Max (s)   OK")
    print("-"*(w+30))
    for r in results:
        print(f"{r['algorithm'].ljust(w)}  {r['avg_seconds']:.6f}  {r['min_seconds']:.6f}  {r['max_seconds']:.6f}  {str(r['valid'])}")

# -----------------------------
# GUI
# -----------------------------
def launch_gui():
    import tkinter as tk
    from tkinter import ttk, messagebox

    algos = available_algorithms()

    root = tk.Tk()
    root.title("Sorting Algorithms: Compare Runtime")
    root.geometry("720x560")

    # --- Controls
    frm = ttk.Frame(root, padding=12)
    frm.pack(fill="both", expand=True)

    # Algorithm dropdown
    ttk.Label(frm, text="Algorithm:").grid(row=0, column=0, sticky="w")
    algo_var = tk.StringVar(value="Merge Sort")
    algo_cb = ttk.Combobox(frm, textvariable=algo_var, values=list(algos.keys()), state="readonly", width=30)
    algo_cb.grid(row=0, column=1, sticky="w")

    # Input size
    ttk.Label(frm, text="Input size:").grid(row=1, column=0, sticky="w")
    n_var = tk.StringVar(value="1000")
    n_entry = ttk.Entry(frm, textvariable=n_var, width=12)
    n_entry.grid(row=1, column=1, sticky="w")

    # Distribution
    ttk.Label(frm, text="Distribution:").grid(row=2, column=0, sticky="w")
    dist_var = tk.StringVar(value="random")
    dist_cb = ttk.Combobox(frm, textvariable=dist_var, values=["random","sorted","reversed","few_unique"], state="readonly", width=30)
    dist_cb.grid(row=2, column=1, sticky="w")

    # Seed
    ttk.Label(frm, text="Seed:").grid(row=3, column=0, sticky="w")
    seed_var = tk.StringVar(value="42")
    seed_entry = ttk.Entry(frm, textvariable=seed_var, width=12)
    seed_entry.grid(row=3, column=1, sticky="w")

    # Custom data
    ttk.Label(frm, text="Custom data (comma-separated, optional):").grid(row=4, column=0, sticky="w")
    data_var = tk.StringVar(value="")
    data_entry = ttk.Entry(frm, textvariable=data_var, width=60)
    data_entry.grid(row=4, column=1, columnspan=2, sticky="we")

    # Buttons
    run_btn = ttk.Button(frm, text="Run (single)", width=20)
    run_btn.grid(row=5, column=0, pady=8, sticky="w")

    compare_btn = ttk.Button(frm, text="Compare Selected", width=20)
    compare_btn.grid(row=5, column=1, pady=8, sticky="w")

    # Compare checkboxes
    ttk.Label(frm, text="Select algorithms to compare:").grid(row=6, column=0, sticky="w", pady=(10,0))
    checks_frame = ttk.Frame(frm)
    checks_frame.grid(row=7, column=0, columnspan=3, sticky="we")

    chk_vars: Dict[str, tk.BooleanVar] = {}
    for i, name in enumerate(algos.keys()):
        v = tk.BooleanVar(value=name in ("Merge Sort","Heap Sort","Quick Sort (median-of-3)"))
        chk = ttk.Checkbutton(checks_frame, text=name, variable=v)
        chk.grid(row=i//2, column=i%2, sticky="w", padx=4, pady=2)
        chk_vars[name] = v

    # Output
    ttk.Label(frm, text="Output:").grid(row=8, column=0, sticky="w", pady=(10,0))
    text = tk.Text(frm, height=12, wrap="word")
    text.grid(row=9, column=0, columnspan=3, sticky="nsew")
    frm.rowconfigure(9, weight=1)
    frm.columnconfigure(2, weight=1)

    def parse_data_or_generate() -> List[int]:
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
            except:
                messagebox.showerror("Invalid input", "Input size and seed must be integers.")
                return []
            return generate_input(n, dist_var.get(), seed)

    def do_run_single():
        name = algo_var.get()
        data = parse_data_or_generate()
        if not data:
            return
        spec = algos[name]
        start = time.perf_counter()
        sorted_data = spec.func(data)
        t = time.perf_counter() - start
        ms = t * 1000.0
        text.insert("end", f"[Single] {name}: {ms:.3f} ms  | sorted={is_sorted(sorted_data)}\n")
        text.insert("end", f"Input:  {data}\n")
        text.insert("end", f"Output: {sorted_data}\n\n")
        text.see("end")

    def do_compare():
        selected = [name for name, v in chk_vars.items() if v.get()]
        if not selected:
            messagebox.showinfo("Nothing selected", "Please select at least one algorithm to compare.")
            return
        data = parse_data_or_generate()
        if not data:
            return
        text.insert("end", f"Comparing {len(selected)} algorithms on {len(data)} items...\n")
        results = []
        results = []
        sorted_versions = {}
        for name in selected:
            spec = algos[name]
            start = time.perf_counter()
            sorted_output = spec.func(data)
            t = time.perf_counter() - start
            sorted_versions[name] = sorted_output
            results.append((name, t, is_sorted(sorted_output)))

        width = max(len(n) for n,_,_ in results)
        text.insert("end", f"{'Algorithm'.ljust(width)}   Time (ms)   OK\n")
        text.insert("end", "-"*(width+20) + "\n")
        for nme, t, ok in sorted(results, key=lambda x: x[1]):
            text.insert("end", f"{nme.ljust(width)}   {t*1000.0:9.3f}   {ok}\n")
        text.insert("end", "\nSorted Output Preview:\n")
        for name in selected:
            preview = sorted_versions[name][:50]  # show only first 50 values
            text.insert("end", f"{name}: {preview} ...\n")
        text.insert("end", "\n")
        text.see("end")

    run_btn.config(command=do_run_single)
    compare_btn.config(command=do_compare)

    root.mainloop()

# -----------------------------
# Entrypoint
# -----------------------------
if __name__ == "__main__":
    import sys
    if "--gui" in sys.argv:
        launch_gui()
    else:
        cli()
