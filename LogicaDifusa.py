# Requisitos:
#   pip install scikit-fuzzy numpy matplotlib
# (Opcional para generar .exe en Windows)
#   pip install pyinstaller
#   pyinstaller --onefile --noconsole app_riego_difuso.py

import tkinter as tk
from tkinter import ttk, messagebox

import numpy as np
import matplotlib
matplotlib.use("TkAgg")  # backend para Tkinter
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import skfuzzy as fuzz
from skfuzzy import control as ctrl

# =========================
# 1) Definir sistema difuso
# =========================
humedad   = ctrl.Antecedent(np.arange(0, 100.1, 0.1), 'humedad')       # %
radiacion = ctrl.Antecedent(np.arange(0, 1000.1, 1), 'radiacion')      # W/m²
riego     = ctrl.Consequent(np.arange(0, 30.1, 0.1), 'riego')          # min

# Membresías
humedad['seca']   = fuzz.trapmf(humedad.universe, [0, 0, 15, 30])
humedad['media']  = fuzz.trimf(humedad.universe, [20, 45, 70])
humedad['humeda'] = fuzz.trapmf(humedad.universe, [60, 80, 100, 100])

radiacion['baja']  = fuzz.trapmf(radiacion.universe, [0, 0, 100, 200])
radiacion['media'] = fuzz.trimf(radiacion.universe, [150, 400, 650])
radiacion['alta']  = fuzz.trapmf(radiacion.universe, [600, 800, 1000, 1000])

riego['corto'] = fuzz.trapmf(riego.universe, [0, 0, 3, 6])
riego['medio'] = fuzz.trimf(riego.universe, [5, 12, 18])
riego['largo'] = fuzz.trapmf(riego.universe, [15, 22, 30, 30])

# Reglas (todas son AND)
rule1 = ctrl.Rule(humedad['seca']   & radiacion['alta'],  riego['largo'])
rule2 = ctrl.Rule(humedad['seca']   & radiacion['media'], riego['largo'])
rule3 = ctrl.Rule(humedad['seca']   & radiacion['baja'],  riego['medio'])
rule4 = ctrl.Rule(humedad['media']  & radiacion['alta'],  riego['medio'])
rule5 = ctrl.Rule(humedad['media']  & radiacion['media'], riego['medio'])
rule6 = ctrl.Rule(humedad['media']  & radiacion['baja'],  riego['corto'])
rule7 = ctrl.Rule(humedad['humeda'] & radiacion['alta'],  riego['corto'])
rule8 = ctrl.Rule(humedad['humeda'] & radiacion['media'], riego['corto'])
rule9 = ctrl.Rule(humedad['humeda'] & radiacion['baja'],  riego['corto'])

riego_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4, rule5, rule6, rule7, rule8, rule9])

# Helpers: grados de pertenencia
def mu_humedad(h):
    return {
        'seca'  : fuzz.interp_membership(humedad.universe, humedad['seca'].mf, h),
        'media' : fuzz.interp_membership(humedad.universe, humedad['media'].mf, h),
        'humeda': fuzz.interp_membership(humedad.universe, humedad['humeda'].mf, h),
    }

def mu_radiacion(r):
    return {
        'baja'  : fuzz.interp_membership(radiacion.universe, radiacion['baja'].mf, r),
        'media' : fuzz.interp_membership(radiacion.universe, radiacion['media'].mf, r),
        'alta'  : fuzz.interp_membership(radiacion.universe, radiacion['alta'].mf, r),
    }

# Calcula activación de cada regla (min) y recortes por etiqueta de salida (max)
def calcular_activaciones(gh, gr):
    reglas = [
        ("R1", "Si humedad es SECA y radiación es ALTA → RIEGO LARGO",  min(gh['seca'],  gr['alta']),  'largo'),
        ("R2", "Si humedad es SECA y radiación es MEDIA → RIEGO LARGO", min(gh['seca'],  gr['media']), 'largo'),
        ("R3", "Si humedad es SECA y radiación es BAJA → RIEGO MEDIO",  min(gh['seca'],  gr['baja']),  'medio'),
        ("R4", "Si humedad es MEDIA y radiación es ALTA → RIEGO MEDIO", min(gh['media'], gr['alta']),  'medio'),
        ("R5", "Si humedad es MEDIA y radiación es MEDIA → RIEGO MEDIO",min(gh['media'], gr['media']), 'medio'),
        ("R6", "Si humedad es MEDIA y radiación es BAJA → RIEGO CORTO", min(gh['media'], gr['baja']),  'corto'),
        ("R7", "Si humedad es HÚMEDA y radiación es ALTA → RIEGO CORTO",min(gh['humeda'],gr['alta']),  'corto'),
        ("R8", "Si humedad es HÚMEDA y radiación es MEDIA → RIEGO CORTO",min(gh['humeda'],gr['media']),'corto'),
        ("R9", "Si humedad es HÚMEDA y radiación es BAJA → RIEGO CORTO", min(gh['humeda'],gr['baja']), 'corto'),
    ]
    # Recorte por etiqueta (agregación = max)
    recortes = {
        'corto': max([act for (_, _, act, out) in reglas if out == 'corto'] + [0.0]),
        'medio': max([act for (_, _, act, out) in reglas if out == 'medio'] + [0.0]),
        'largo': max([act for (_, _, act, out) in reglas if out == 'largo'] + [0.0]),
    }
    return reglas, recortes

# ==================================
# 2) App Tkinter + gráficas embebidas
# ==================================
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Control difuso de riego")
        self.geometry("1200x820")

        # Variables UI
        self.var_h = tk.DoubleVar(value=25.0)
        self.var_r = tk.DoubleVar(value=700.0)
        self.var_result = tk.StringVar(value="—")
        self.var_recortes = tk.StringVar(value="corto: — | medio: — | largo: —")

        # Top: Inputs
        top = ttk.Frame(self, padding=10)
        top.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(top, text="Humedad (%)").grid(row=0, column=0, sticky="w")
        self.entry_h = ttk.Entry(top, textvariable=self.var_h, width=8)
        self.entry_h.grid(row=0, column=1, padx=6)
        self.scale_h = ttk.Scale(top, from_=0, to=100, orient="horizontal",
                                 command=self._on_scale_h, length=320)
        self.scale_h.set(self.var_h.get())
        self.scale_h.grid(row=0, column=2, padx=6)

        ttk.Label(top, text="Radiación (W/m²)").grid(row=1, column=0, sticky="w", pady=(8,0))
        self.entry_r = ttk.Entry(top, textvariable=self.var_r, width=8)
        self.entry_r.grid(row=1, column=1, padx=6, pady=(8,0))
        self.scale_r = ttk.Scale(top, from_=0, to=1000, orient="horizontal",
                                 command=self._on_scale_r, length=320)
        self.scale_r.set(self.var_r.get())
        self.scale_r.grid(row=1, column=2, padx=6, pady=(8,0))

        self.btn_calc = ttk.Button(top, text="Calcular riego", command=self.calcular)
        self.btn_calc.grid(row=0, column=3, rowspan=2, padx=(18,0))

        # Resultado
        res_frame = ttk.LabelFrame(self, text="Resultado", padding=10)
        res_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        ttk.Label(res_frame, text="Tiempo de riego (min):",
                  font=("Segoe UI", 11)).pack(side=tk.LEFT)
        ttk.Label(res_frame, textvariable=self.var_result,
                  font=("Segoe UI", 16, "bold")).pack(side=tk.LEFT, padx=10)
        ttk.Label(res_frame, textvariable=self.var_recortes,
                  font=("Segoe UI", 10)).pack(side=tk.RIGHT)

        # Grados de pertenencia
        gp = ttk.LabelFrame(self, text="Grados de pertenencia (μ)", padding=10)
        gp.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)
        self.lbl_mu_h = ttk.Label(gp, text="Humedad → seca: —, media: —, húmeda: —")
        self.lbl_mu_h.pack(anchor="w")
        self.lbl_mu_r = ttk.Label(gp, text="Radiación → baja: —, media: —, alta: —")
        self.lbl_mu_r.pack(anchor="w")

        # Reglas activadas (tabla)
        rules_frame = ttk.LabelFrame(self, text="Reglas utilizadas (activación > 0)", padding=10)
        rules_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=False, padx=10, pady=5)

        cols = ("id", "si", "salida", "mu")
        self.tree = ttk.Treeview(rules_frame, columns=cols, show="headings", height=6)
        self.tree.heading("id", text="Regla")
        self.tree.heading("si", text="SI ...")
        self.tree.heading("salida", text="ENTONCES")
        self.tree.heading("mu", text="Fuerza μ")
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("si", width=560)
        self.tree.column("salida", width=180)
        self.tree.column("mu", width=100, anchor="e")
        self.tree.pack(fill=tk.BOTH, expand=True)

        # Área de gráficas
        fig_frame = ttk.Frame(self)
        fig_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.fig_h, self.ax_h = plt.subplots()
        self.fig_r, self.ax_r = plt.subplots()
        self.fig_y, self.ax_y = plt.subplots()

        self.canvas_h = FigureCanvasTkAgg(self.fig_h, master=fig_frame)
        self.canvas_r = FigureCanvasTkAgg(self.fig_r, master=fig_frame)
        self.canvas_y = FigureCanvasTkAgg(self.fig_y, master=fig_frame)

        fig_frame.grid_columnconfigure(0, weight=1)
        fig_frame.grid_columnconfigure(1, weight=1)
        fig_frame.grid_columnconfigure(2, weight=1)
        fig_frame.grid_rowconfigure(0, weight=1)

        self.canvas_h.get_tk_widget().grid(row=0, column=0, sticky="nsew", padx=5)
        self.canvas_r.get_tk_widget().grid(row=0, column=1, sticky="nsew", padx=5)
        self.canvas_y.get_tk_widget().grid(row=0, column=2, sticky="nsew", padx=5)

        # Entradas manuales
        self.entry_h.bind("<Return>", lambda e: self._sync_from_entries())
        self.entry_r.bind("<Return>", lambda e: self._sync_from_entries())
        self.entry_h.bind("<FocusOut>", lambda e: self._sync_from_entries())
        self.entry_r.bind("<FocusOut>", lambda e: self._sync_from_entries())

        # Primer cálculo
        self.calcular()

    # ======= Lógica de UI =======
    def _on_scale_h(self, _evt=None):
        self.var_h.set(round(float(self.scale_h.get()), 2))

    def _on_scale_r(self, _evt=None):
        self.var_r.set(round(float(self.scale_r.get()), 2))

    def _sync_from_entries(self):
        try:
            h = float(self.entry_h.get())
            r = float(self.entry_r.get())
        except ValueError:
            messagebox.showerror("Error", "Ingresa números válidos.")
            return
        if not (0 <= h <= 100):
            messagebox.showerror("Error", "Humedad debe estar entre 0 y 100.")
            return
        if not (0 <= r <= 1000):
            messagebox.showerror("Error", "Radiación debe estar entre 0 y 1000.")
            return
        self.scale_h.set(h)
        self.scale_r.set(r)
        self.calcular()

    # ======= Núcleo difuso + explicación =======
    def calcular(self):
        h = float(self.var_h.get())
        r = float(self.var_r.get())

        # Simulación difusa (para valor final defuzzificado)
        sim = ctrl.ControlSystemSimulation(riego_ctrl)
        sim.input['humedad'] = h
        sim.input['radiacion'] = r
        sim.compute()
        y = float(sim.output['riego'])
        self.var_result.set(f"{y:.2f}")

        # Grados de pertenencia de entradas
        g_h = mu_humedad(h)
        g_r = mu_radiacion(r)
        self.lbl_mu_h.config(text=f"Humedad → seca: {g_h['seca']:.3f}, "
                                  f"media: {g_h['media']:.3f}, "
                                  f"húmeda: {g_h['humeda']:.3f}")
        self.lbl_mu_r.config(text=f"Radiación → baja: {g_r['baja']:.3f}, "
                                  f"media: {g_r['media']:.3f}, "
                                  f"alta: {g_r['alta']:.3f}")

        # Activación por regla y recortes por salida
        reglas, recortes = calcular_activaciones(g_h, g_r)
        self.var_recortes.set(
            f"Recorte agregado → corto: {recortes['corto']:.3f} | "
            f"medio: {recortes['medio']:.3f} | largo: {recortes['largo']:.3f}"
        )
        self._llenar_tabla_reglas(reglas)

        # Redibujar gráficas
        self._plot_humedad(h, g_h)
        self._plot_radiacion(r, g_r)
        self._plot_riego(y)

    def _llenar_tabla_reglas(self, reglas):
        # Limpia
        for item in self.tree.get_children():
            self.tree.delete(item)
        # Solo muestra las activas (>0)
        for rid, texto, mu, salida in reglas:
            if mu > 0.0:
                self.tree.insert("", tk.END, values=(rid, texto, f"RIEGO {salida.upper()}", f"{mu:.3f}"))

    # Gráficas
    def _plot_humedad(self, h, g_h):
        self.ax_h.clear()
        self.ax_h.plot(humedad.universe, humedad['seca'].mf,   label='seca')
        self.ax_h.plot(humedad.universe, humedad['media'].mf,  label='media')
        self.ax_h.plot(humedad.universe, humedad['humeda'].mf, label='húmeda')
        for name, mu in g_h.items():
            self.ax_h.scatter([h], [mu])
            self.ax_h.annotate(f"{name}: μ={mu:.2f}",
                               (h, mu), xytext=(5, 6), textcoords='offset points')
        self.ax_h.set_title("Humedad - membresías")
        self.ax_h.set_xlabel("%"); self.ax_h.set_ylabel("μ")
        self.ax_h.grid(True); self.ax_h.legend()
        self.canvas_h.draw()

    def _plot_radiacion(self, r, g_r):
        self.ax_r.clear()
        self.ax_r.plot(radiacion.universe, radiacion['baja'].mf,  label='baja')
        self.ax_r.plot(radiacion.universe, radiacion['media'].mf, label='media')
        self.ax_r.plot(radiacion.universe, radiacion['alta'].mf,  label='alta')
        for name, mu in g_r.items():
            self.ax_r.scatter([r], [mu])
            self.ax_r.annotate(f"{name}: μ={mu:.2f}",
                               (r, mu), xytext=(5, 6), textcoords='offset points')
        self.ax_r.set_title("Radiación - membresías")
        self.ax_r.set_xlabel("W/m²"); self.ax_r.set_ylabel("μ")
        self.ax_r.grid(True); self.ax_r.legend()
        self.canvas_r.draw()

    def _plot_riego(self, y):
        self.ax_y.clear()
        self.ax_y.plot(riego.universe, riego['corto'].mf, label='corto')
        self.ax_y.plot(riego.universe, riego['medio'].mf, label='medio')
        self.ax_y.plot(riego.universe, riego['largo'].mf, label='largo')
        self.ax_y.axvline(y, linestyle='--')
        self.ax_y.annotate(f"Salida = {y:.2f} min",
                           (y, 0.95), xytext=(5, -10),
                           textcoords='offset points')
        self.ax_y.set_title("Riego - membresías y salida")
        self.ax_y.set_xlabel("min"); self.ax_y.set_ylabel("μ")
        self.ax_y.grid(True); self.ax_y.legend()
        self.canvas_y.draw()

# ===========
# Main
# ===========
if __name__ == "__main__":
    app = App()
    app.mainloop()
