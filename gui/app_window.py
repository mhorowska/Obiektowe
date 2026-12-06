import threading
from concurrent.futures import ThreadPoolExecutor
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib.pyplot as plt

from models.sir_model import SIRModel
from models.sis_model import SISModel
from storage.csv_exporter import CSVExporter
from storage.json_exporter import JSONExporter
from utils.exceptions import InvalidParameterError
from utils.logger import setup_logger


class EpidemicApp:
    MODELS = {
        "SIR (z odpornością)": SIRModel,
        "SIS (bez odporności)": SISModel,
    }
    EXPORTERS = {
        "CSV": (CSVExporter, ".csv"),
        "JSON": (JSONExporter, ".json"),
    }

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Symulator Modelu Epidemicznego")
        self.root.geometry("420x410")
        self.logger = setup_logger()
        self.last_results = None

        self._build_ui()

    def _build_ui(self):
        frame = ttk.Frame(self.root, padding=15)
        frame.pack(fill=tk.BOTH, expand=True)

        # Wybór modelu
        ttk.Label(frame, text="Model epidemiczny:").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.model_var = tk.StringVar(value="SIR (z odpornością)")
        ttk.Combobox(frame, textvariable=self.model_var, values=list(self.MODELS.keys()), state="readonly").grid(row=0, column=1, pady=4)

        # Pola parametrów
        self.entries = {}
        fields = [
            ("Populacja (N):", "population", "1000"),
            ("Początkowo zakażeni (I0):", "initial_infected", "10"),
            ("Transmisja (beta 0-1):", "beta", "0.3"),
            ("Wyzdrowienia (gamma 0-1):", "gamma", "0.1"),
            ("Liczba dni:", "days", "100"),
        ]

        for idx, (label, key, default) in enumerate(fields, start=1):
            ttk.Label(frame, text=label).grid(row=idx, column=0, sticky=tk.W, pady=4)
            entry = ttk.Entry(frame)
            entry.insert(0, default)
            entry.grid(row=idx, column=1, pady=4)
            self.entries[key] = entry

        # Format zapisu
        ttk.Label(frame, text="Format eksportu:").grid(row=6, column=0, sticky=tk.W, pady=4)
        self.export_var = tk.StringVar(value="JSON")
        ttk.Combobox(frame, textvariable=self.export_var, values=list(self.EXPORTERS.keys()), state="readonly").grid(row=6, column=1, pady=4)

        # Status pracy wątków
        self.status_var = tk.StringVar(value="Gotowy")
        ttk.Label(frame, textvariable=self.status_var, foreground="gray").grid(row=7, column=0, columnspan=2, pady=6)

        # Przyciski
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=5)

        self.run_btn = ttk.Button(btn_frame, text="Uruchom (wątek)", command=self.run_simulation_async)
        self.run_btn.pack(side=tk.LEFT, padx=4)

        self.compare_btn = ttk.Button(btn_frame, text="Porównaj modele", command=self.compare_models_async)
        self.compare_btn.pack(side=tk.LEFT, padx=4)

        self.save_btn = ttk.Button(btn_frame, text="Zapisz wyniki", command=self.save_results)
        self.save_btn.pack(side=tk.LEFT, padx=4)

    def _get_params(self) -> dict:
        return {
            "population": int(self.entries["population"].get()),
            "initial_infected": int(self.entries["initial_infected"].get()),
            "beta": float(self.entries["beta"].get()),
            "gamma": float(self.entries["gamma"].get()),
            "days": int(self.entries["days"].get()),
        }

    def _set_busy(self, busy: bool, message: str = "Gotowy"):
        state = tk.DISABLED if busy else tk.NORMAL
        self.run_btn.config(state=state)
        self.compare_btn.config(state=state)
        self.status_var.set(message)

    # --- WIELOWĄTKOWOŚĆ 1: Pojedyncza symulacja w tle ---
    def run_simulation_async(self):
        try:
            params = self._get_params()
            model_name = self.model_var.get()
            model_cls = self.MODELS[model_name]
            model = model_cls(**params)  # Walidacja parametrów przed startem wątku
        except (ValueError, InvalidParameterError) as e:
            self.logger.error(f"Błąd parametrów: {e}")
            messagebox.showerror("Błąd danych", str(e))
            return

        self._set_busy(True, "Obliczanie w tle...")

        def worker():
            try:
                results = model.run()
                self.logger.info(f"Zakończono symulację w wątku: {model_name}")
                # Bezpieczny powrót do głównego wątku GUI (Tkinter nie jest thread-safe)
                self.root.after(0, self._on_single_done, results, model_name)
            except Exception as e:
                self.logger.exception("Błąd w wątku symulacji")
                self.root.after(0, self._on_error, str(e))

        threading.Thread(target=worker, daemon=True).start()

    def _on_single_done(self, results, model_name):
        self.last_results = results
        self._set_busy(False, "Zakończono pomyślnie")
        self._plot_single(results, model_name)

    # --- WIELOWĄTKOWOŚĆ 2: Równoległe porównanie modeli (ThreadPoolExecutor) ---
    def compare_models_async(self):
        try:
            params = self._get_params()
            models = {name: cls(**params) for name, cls in self.MODELS.items()}
        except (ValueError, InvalidParameterError) as e:
            self.logger.error(f"Błąd parametrów: {e}")
            messagebox.showerror("Błąd danych", str(e))
            return

        self._set_busy(True, "Równoległe obliczanie modeli...")

        def worker():
            try:
                all_results = {}
                with ThreadPoolExecutor(max_workers=len(models)) as executor:
                    futures = {
                        executor.submit(model.run): name
                        for name, model in models.items()
                    }
                    for future, name in futures.items():
                        all_results[name] = future.result()

                self.logger.info("Zakończono równoległe porównanie modeli")
                self.root.after(0, self._on_compare_done, all_results)
            except Exception as e:
                self.logger.exception("Błąd podczas porównywania modeli")
                self.root.after(0, self._on_error, str(e))

        threading.Thread(target=worker, daemon=True).start()

    def _on_compare_done(self, all_results):
        self._set_busy(False, "Porównanie zakończone")
        self._plot_comparison(all_results)

    def _on_error(self, error_msg: str):
        self._set_busy(False, "Wystąpił błąd")
        messagebox.showerror("Błąd", error_msg)

    # --- WIZUALIZACJA (zawsze w głównym wątku) ---
    def _plot_single(self, results, model_name):
        days = [row["day"] for row in results]
        s_vals = [row["S"] for row in results]
        i_vals = [row["I"] for row in results]

        plt.figure(figsize=(8, 5))
        plt.plot(days, s_vals, label="Podatni (S)", color="blue")
        plt.plot(days, i_vals, label="Zakażeni (I)", color="red")

        if "R" in results[0]:
            r_vals = [row["R"] for row in results]
            plt.plot(days, r_vals, label="Wyzdrowiali (R)", color="green")

        plt.title(f"Symulacja epidemii - {model_name}")
        plt.xlabel("Dzień")
        plt.ylabel("Liczba osób")
        plt.legend()
        plt.grid(True)
        plt.show()

    def _plot_comparison(self, all_results):
        plt.figure(figsize=(8, 5))
        for model_name, results in all_results.items():
            days = [row["day"] for row in results]
            i_vals = [row["I"] for row in results]
            plt.plot(days, i_vals, label=f"Zakażeni (I) - {model_name}")

        plt.title("Porównanie liczby zakażonych między modelami (obliczenia równoległe)")
        plt.xlabel("Dzień")
        plt.ylabel("Liczba zakażonych")
        plt.legend()
        plt.grid(True)
        plt.show()

    def save_results(self):
        if not self.last_results:
            messagebox.showwarning("Brak danych", "Najpierw uruchom pojedynczą symulację.")
            return

        fmt = self.export_var.get()
        exporter_cls, ext = self.EXPORTERS[fmt]
        filepath = filedialog.asksaveasfilename(defaultextension=ext, filetypes=[(fmt, f"*{ext}")])

        if filepath:
            try:
                exporter = exporter_cls()
                exporter.export(self.last_results, filepath)
                self.logger.info(f"Zapisano wyniki do pliku: {filepath}")
                messagebox.showinfo("Sukces", f"Wyniki zapisano pomyślnie w:\n{filepath}")
            except Exception as e:
                self.logger.error(f"Błąd zapisu pliku: {e}")
                messagebox.showerror("Błąd zapisu", str(e))