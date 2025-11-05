import matplotlib.pyplot as plt
import numpy as np
from . import calculations
import plotly.graph_objects as go

def plot_bohr_atom_plotly(atom, n: int, mode: str = 'scaled'):
    """
    Creates an interactive Bohr atom plot using Plotly.
    """
    if not (isinstance(n, int) and n > 0):
        raise ValueError("The quantum number n must be a positive integer.")
    if mode not in ['scaled', 'schematic']:
        raise ValueError("Mode must be either 'scaled' or 'schematic'.")

    Z = atom.Z
    fig = go.Figure()

    # --- Nucleus ---
    first_radius = calculations.calculate_orbit_radius(atom, 1)
    nucleus_radius = 0.1 * first_radius

    # Add a circle for the nucleus boundary (optional, for visual grouping)
    fig.add_shape(type="circle",
                  xref="x", yref="y",
                  x0=-nucleus_radius, y0=-nucleus_radius,
                  x1=nucleus_radius, y1=nucleus_radius,
                  line_color="black",
                  fillcolor="rgba(0,0,0,0)")

    # Add protons inside the nucleus
    proton_locations = np.linspace(0, 2 * np.pi, Z, endpoint=False)
    proton_x = [nucleus_radius * 0.6 * np.cos(p) for p in proton_locations]
    proton_y = [nucleus_radius * 0.6 * np.sin(p) for p in proton_locations]
    fig.add_trace(go.Scatter(x=proton_x, y=proton_y, mode='markers+text',
                             marker=dict(color='red', size=12, line=dict(color='black', width=1.5)),
                             text=['+'] * Z,
                             textfont=dict(color='white', size=10, family="Arial, sans-serif"),
                             hoverinfo='none'))

    # --- Orbits and Electron ---
    if mode == 'scaled':
        radii = [calculations.calculate_orbit_radius(atom, i) for i in range(1, n + 1)]
        title = f"Bohr Model (Z={Z}, n={n}) - Scaled Radii"
    else:  # 'schematic'
        last_radius = calculations.calculate_orbit_radius(atom, n)
        radii = np.linspace(first_radius, last_radius, n)
        title = f"Bohr Model (Z={Z}, n={n}) - Schematic (Not to Scale)"

    for r in radii:
        fig.add_shape(type="circle",
                      xref="x", yref="y",
                      x0=-r, y0=-r, x1=r, y1=r,
                      line=dict(color="gray", dash="dash"))

    # Electron
    electron_radius = radii[-1]
    fig.add_trace(go.Scatter(x=[electron_radius], y=[0], mode='markers+text',
                             marker=dict(color='blue', size=10, line=dict(color='black', width=1.5)),
                             text=['-'],
                             textfont=dict(color='white', size=12, family="Arial, sans-serif"),
                             hoverinfo='none',
                             name='Electron'))

    # --- Layout ---
    max_radius = radii[-1]
    axis_range = [-max_radius * 1.2, max_radius * 1.2]
    fig.update_layout(
        title=title,
        xaxis=dict(title="x (meters)", range=axis_range, constrain='domain'),
        yaxis=dict(title="y (meters)", range=axis_range, scaleanchor="x", scaleratio=1),
        showlegend=False,
        width=600,
        height=600,
        plot_bgcolor='rgba(240, 240, 240, 0.95)'
    )

    return fig

def plot_bohr_atom(atom, n: int, mode: str = 'scaled', ax=None):
    """
    Plots a schematic Bohr-type atom on a given matplotlib axes.

    Args:
        atom: An instance of the BohrAtom class.
        n (int): The principal quantum number of the outermost electron.
        mode (str): Plotting mode ('scaled' or 'schematic').
        ax: A matplotlib axes object to plot on. If None, a new plot is
            created and shown.
    """
    if not (isinstance(n, int) and n > 0):
        raise ValueError("The quantum number n must be a positive integer.")
    if mode not in ['scaled', 'schematic']:
        raise ValueError("Mode must be either 'scaled' or 'schematic'.")

    Z = atom.Z
    show_plot = ax is None
    if show_plot:
        fig, ax = plt.subplots(figsize=(8, 8))

    ax.clear() # Clear previous plots on the axes

    # --- Draw Nucleus ---
    proton_locations = np.linspace(0, 2 * np.pi, Z, endpoint=False)
    # Use the first Bohr radius as a reference for nucleus size
    first_radius = calculations.calculate_orbit_radius(atom, 1)
    nucleus_radius = 0.1 * first_radius
    for i in range(Z):
        x = nucleus_radius * np.cos(proton_locations[i])
        y = nucleus_radius * np.sin(proton_locations[i])
        ax.plot(x, y, 'o', color='red', markersize=12, markeredgecolor='black', markeredgewidth=1.5)
        ax.text(x, y, "+", color='white', fontsize=8, ha='center', va='center', fontweight='bold')

    # --- Determine Radii based on Mode ---
    if mode == 'scaled':
        # Physically accurate radii (r ∝ n^2)
        radii = [calculations.calculate_orbit_radius(atom, i) for i in range(1, n + 1)]
        title = f"Bohr Model (Z={Z}, n={n}) - Scaled Radii"
    else: # mode == 'schematic'
        # Illustrative, evenly spaced radii (r ∝ n)
        last_radius = calculations.calculate_orbit_radius(atom, n)
        # Create n evenly spaced points from the first radius to the last
        radii = np.linspace(first_radius, last_radius, n)
        title = f"Bohr Model (Z={Z}, n={n}) - Schematic (Not to Scale)"

    # --- Draw Orbits and Electron ---
    for r in radii:
        circle = plt.Circle((0, 0), r, color='gray', fill=False, linestyle='--')
        ax.add_artist(circle)

    electron_radius = radii[-1]
    ax.plot(electron_radius, 0, 'o', color='blue', markersize=10, markeredgecolor='black', markeredgewidth=1.5)
    ax.text(electron_radius, 0, "-", color='white', fontsize=10, ha='center', va='center', fontweight='bold')

    # --- Final Plot Configuration ---
    max_radius = radii[-1]
    ax.set_aspect('equal', 'box')
    ax.set_xlim(-max_radius * 1.2, max_radius * 1.2)
    ax.set_ylim(-max_radius * 1.2, max_radius * 1.2)
    ax.set_xlabel("x (meters)")
    ax.set_ylabel("y (meters)")
    ax.set_title(title)
    ax.grid(True, linestyle=':')
    if show_plot:
        plt.show()

def plot_energy_transition_plotly(atom, n_initial: int, n_final: int):
    """
    Creates an interactive energy level transition plot using Plotly.
    """
    n_max = max(n_initial, n_final, 5)
    levels = np.arange(1, n_max + 2)
    energies_ev = [calculations.calculate_energy_level(atom, n, unit='eV') for n in levels]

    fig = go.Figure()

    # Energy levels
    for n, energy in zip(levels, energies_ev):
        fig.add_trace(go.Scatter(
            x=[0, 1], y=[energy, energy],
            mode='lines',
            line=dict(color='blue', width=1),
            hoverinfo='text',
            text=f'n={n}, E={energy:.2f} eV',
            name=f'n={n}'
        ))
        fig.add_annotation(
            x=1.05, y=energy, text=f"n={n}",
            showarrow=False, xanchor="left"
        )

    # Transition arrow
    e_initial = calculations.calculate_energy_level(atom, n_initial, unit='eV')
    e_final = calculations.calculate_energy_level(atom, n_final, unit='eV')

    if n_initial != n_final:
        color = 'red' if n_initial > n_final else 'green'
        transition_energy = abs(e_final - e_initial)

        fig.add_annotation(
            x=0.5, y=e_initial,
            ax=0.5, ay=e_final,
            xref="x", yref="y",
            axref="x", ayref="y",
            showarrow=True,
            arrowhead=2,
            arrowsize=1.5,
            arrowwidth=2,
            arrowcolor=color
        )

        # Text for transition energy
        fig.add_annotation(
            x=0.45, y=(e_initial + e_final) / 2,
            text=f"ΔE = {transition_energy:.2f} eV",
            showarrow=False,
            xanchor="right",
            font=dict(color=color)
        )

    # Layout
    fig.update_layout(
        title=f'Electronic Transition (Z={atom.Z})',
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.1, 1.4]),
        yaxis=dict(title='Energy (eV)'),
        showlegend=False,
        height=600,
        plot_bgcolor='rgba(240, 240, 240, 0.95)'
    )

    return fig


def plot_energy_transition(atom, n_initial: int, n_final: int, ax=None):
    show_plot = ax is None
    if show_plot:
        fig, ax = plt.subplots(figsize=(5, 7))
    ax.clear()
    n_max = max(n_initial, n_final, 5)
    levels = [calculations.calculate_energy_level(atom, n, unit='eV') for n in range(1, n_max + 1)]
    for n, energy_ev in enumerate(levels, start=1):
        ax.hlines(energy_ev, xmin=0, xmax=1, color='b', alpha=0.7)
        ax.text(1.05, energy_ev, f"n={n}", va='center', ha='left')
    E_initial = calculations.calculate_energy_level(atom, n_initial, unit='eV')
    E_final = calculations.calculate_energy_level(atom, n_final, unit='eV')
    transition_energy = abs(E_final - E_initial)
    color = 'red' if n_initial > n_final else 'green'
    ax.annotate("", xy=(0.5, E_final), xytext=(0.5, E_initial),
                arrowprops=dict(facecolor=color, shrink=0.05, width=2, headwidth=8))
    ax.text(0.45, (E_initial + E_final) / 2, f"ΔE = {transition_energy:.2f} eV",
            color=color, va='center', ha='right')
    ax.set_xlim(0, 1.5)
    ax.set_xticks([])
    ax.set_ylabel('Energy (eV)')
    ax.set_title(f'Electronic Transition (Z={atom.Z})')
    if show_plot:
        plt.show()
