import tkinter as tk
from tkinter import ttk, messagebox
from . import atom
from . import visualization
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class BohrApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bohr Atom Calculator")
        self.geometry("800x600")
        self.atom_instance = None
        self.create_widgets()

    def _get_inputs(self, *vars):
        """Helper to get and validate integer inputs from tkinter variables."""
        try:
            return [int(v.get()) for v in vars]
        except ValueError:
            messagebox.showerror("Invalid Input", "All inputs must be integers.")
            return None

    def _update_output(self, content):
        """Clears and inserts new content into the output text widget."""
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete('1.0', tk.END)
        self.output_text.insert(tk.END, content)
        self.output_text.config(state=tk.DISABLED)

    def _create_atom(self):
        """Creates or updates the BohrAtom instance."""
        inputs = self._get_inputs(self.z_var)
        if inputs is None:
            return False

        z = inputs[0]
        try:
            self.atom_instance = atom.BohrAtom(Z=z)
            return True
        except ValueError as e:
            messagebox.showerror("Error", f"Failed to create atom: {e}")
            return False

    def calculate_energy(self):
        if not self._create_atom():
            return
        inputs = self._get_inputs(self.n_energy_var)
        if inputs is None:
            return
        n = inputs[0]
        try:
            energy_ev = self.atom_instance.calculate_energy_level(n, 'eV')
            energy_j = self.atom_instance.calculate_energy_level(n, 'J')
            result = (f"Energy for Z={self.atom_instance.Z}, n={n}:\n"
                      f"  - {energy_ev:.4f} eV\n"
                      f"  - {energy_j:.4e} J")
            self._update_output(result)
        except ValueError as e:
            messagebox.showerror("Calculation Error", str(e))

    def calculate_radius(self):
        if not self._create_atom():
            return
        inputs = self._get_inputs(self.n_radius_var)
        if inputs is None:
            return
        n = inputs[0]
        try:
            radius = self.atom_instance.calculate_orbit_radius(n)
            result = (f"Orbit Radius for Z={self.atom_instance.Z}, n={n}:\n"
                      f"  - {radius:.4e} meters")
            self._update_output(result)
        except ValueError as e:
            messagebox.showerror("Calculation Error", str(e))

    def calculate_transition(self):
        if not self._create_atom():
            return
        inputs = self._get_inputs(self.n_initial_var, self.n_final_var)
        if inputs is None:
            return
        n_initial, n_final = inputs
        try:
            data = self.atom_instance.calculate_transition(n_initial, n_final)
            if data is None:
                result = "No transition occurs for n_initial = n_final."
            else:
                result = (f"Transition for Z={self.atom_instance.Z} (n={n_initial} -> n={n_final}):\n"
                          f"  - Type: {data['type']}\n"
                          f"  - Wavelength: {data['wavelength_nm']:.4f} nm\n"
                          f"  - Frequency: {data['frequency_Hz']:.4e} Hz\n"
                          f"  - Energy: {data['energy_eV']:.4f} eV")
            self._update_output(result)
        except ValueError as e:
            messagebox.showerror("Calculation Error", str(e))

    def plot_atom(self):
        if not self._create_atom():
            return
        inputs = self._get_inputs(self.n_vis_var)
        if inputs is None:
            return
        n = inputs[0]
        try:
            self.fig.clear()
            ax = self.fig.add_subplot(111)
            visualization.plot_bohr_atom(self.atom_instance, n, ax=ax)
            self.canvas.draw()
        except ValueError as e:
            messagebox.showerror("Plotting Error", str(e))

    def plot_transition(self):
        if not self._create_atom():
            return
        inputs = self._get_inputs(self.n_initial_vis_var, self.n_final_vis_var)
        if inputs is None:
            return
        n_initial, n_final = inputs
        try:
            self.fig.clear()
            ax = self.fig.add_subplot(111)
            visualization.plot_energy_transition(self.atom_instance, n_initial, n_final, ax=ax)
            self.canvas.draw()
        except ValueError as e:
            messagebox.showerror("Plotting Error", str(e))

    def create_widgets(self):
        # --- Main Frame ---
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Input Frame ---
        input_frame = ttk.LabelFrame(main_frame, text="Inputs", padding="10")
        input_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        # Atomic Number (Z)
        ttk.Label(input_frame, text="Atomic Number (Z):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.z_var = tk.StringVar(value="1")
        ttk.Entry(input_frame, textvariable=self.z_var, width=10).grid(row=0, column=1, sticky=tk.W)

        # --- Calculations Frame ---
        calc_frame = ttk.LabelFrame(input_frame, text="Calculations", padding="10")
        calc_frame.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=10)

        # Energy Level
        ttk.Label(calc_frame, text="Quantum Number (n):").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.n_energy_var = tk.StringVar(value="1")
        ttk.Entry(calc_frame, textvariable=self.n_energy_var, width=10).grid(row=0, column=1, sticky=tk.W)
        ttk.Button(calc_frame, text="Calculate Energy", command=self.calculate_energy).grid(row=1, column=0, columnspan=2, pady=5)

        # Orbit Radius
        ttk.Label(calc_frame, text="Quantum Number (n):").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.n_radius_var = tk.StringVar(value="1")
        ttk.Entry(calc_frame, textvariable=self.n_radius_var, width=10).grid(row=2, column=1, sticky=tk.W)
        ttk.Button(calc_frame, text="Calculate Radius", command=self.calculate_radius).grid(row=3, column=0, columnspan=2, pady=5)

        # --- Transition Frame ---
        trans_frame = ttk.LabelFrame(input_frame, text="Transitions", padding="10")
        trans_frame.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=10)

        ttk.Label(trans_frame, text="Initial n:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.n_initial_var = tk.StringVar(value="2")
        ttk.Entry(trans_frame, textvariable=self.n_initial_var, width=10).grid(row=0, column=1, sticky=tk.W)

        ttk.Label(trans_frame, text="Final n:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.n_final_var = tk.StringVar(value="1")
        ttk.Entry(trans_frame, textvariable=self.n_final_var, width=10).grid(row=1, column=1, sticky=tk.W)
        ttk.Button(trans_frame, text="Calculate Transition", command=self.calculate_transition).grid(row=2, column=0, columnspan=2, pady=5)

        # --- Visualization Frame ---
        vis_frame = ttk.LabelFrame(input_frame, text="Visualizations", padding="10")
        vis_frame.grid(row=3, column=0, columnspan=2, sticky=tk.W, pady=10)

        ttk.Label(vis_frame, text="Outermost n:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.n_vis_var = tk.StringVar(value="3")
        ttk.Entry(vis_frame, textvariable=self.n_vis_var, width=10).grid(row=0, column=1, sticky=tk.W)
        ttk.Button(vis_frame, text="Plot Atom", command=self.plot_atom).grid(row=1, column=0, columnspan=2, pady=5)

        ttk.Label(vis_frame, text="Initial n:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.n_initial_vis_var = tk.StringVar(value="2")
        ttk.Entry(vis_frame, textvariable=self.n_initial_vis_var, width=10).grid(row=2, column=1, sticky=tk.W)

        ttk.Label(vis_frame, text="Final n:").grid(row=3, column=0, sticky=tk.W, pady=5)
        self.n_final_vis_var = tk.StringVar(value="1")
        ttk.Entry(vis_frame, textvariable=self.n_final_vis_var, width=10).grid(row=3, column=1, sticky=tk.W)
        ttk.Button(vis_frame, text="Plot Transition", command=self.plot_transition).grid(row=4, column=0, columnspan=2, pady=5)


        # --- Output/Plot Frame ---
        output_frame = ttk.LabelFrame(main_frame, text="Output", padding="10")
        output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Tabbed view for plot and text
        self.notebook = ttk.Notebook(output_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        plot_tab = ttk.Frame(self.notebook)
        text_tab = ttk.Frame(self.notebook)
        self.notebook.add(plot_tab, text='Plot')
        self.notebook.add(text_tab, text='Calculation Results')

        # Matplotlib Figure and Canvas
        self.fig = Figure(figsize=(5, 4), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_tab)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.output_text = tk.Text(text_tab, height=10, width=50, state=tk.DISABLED)
        self.output_text.pack(fill=tk.BOTH, expand=True)

def main():
    app = BohrApp()
    app.mainloop()

if __name__ == "__main__":
    main()