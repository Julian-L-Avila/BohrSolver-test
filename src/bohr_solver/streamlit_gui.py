import streamlit as st
from . import atom, visualization, calculations

def main():
    st.set_page_config(layout="wide")
    st.title("Interactive Bohr Atom Model")

    # --- Sidebar for Inputs ---
    with st.sidebar:
        st.header("Atom Properties")
        z_number = st.number_input("Atomic Number (Z)", min_value=1, value=1, step=1,
                                   help="The number of protons in the nucleus.")

        try:
            atom_instance = atom.BohrAtom(Z=z_number)
        except ValueError as e:
            st.error(f"Error creating atom: {e}")
            return

        st.header("Visualization Controls")
        # Controls for the atom visualization plot
        n_vis = st.slider("Principal Quantum Number (n) for Atom Plot", min_value=1, max_value=10, value=3)
        plot_mode = st.radio("Plot Mode", ('scaled', 'schematic'), index=0,
                             help="'Scaled' shows physically accurate radii (r ∝ n^2). "
                                  "'Schematic' shows evenly spaced orbits for clarity.")

        st.markdown("---")

        # Controls for the energy transition plot
        st.header("Energy Transition")
        n_initial = int(st.number_input("Initial n", min_value=1, value=2, step=1))
        n_final = int(st.number_input("Final n", min_value=1, value=1, step=1))

    # --- Main Content Area ---
    st.header(f"Visualizing a {atom_instance.name} Atom (Z={z_number})")

    # --- Tabs for different views ---
    tab1, tab2, tab3 = st.tabs(["Atom Visualization", "Energy Level Diagram", "Calculations"])

    with tab1:
        st.subheader("Bohr Atom Structure")
        try:
            fig_atom = visualization.plot_bohr_atom_plotly(atom_instance, n_vis, mode=plot_mode)
            st.plotly_chart(fig_atom, use_container_width=True)
        except ValueError as e:
            st.error(f"Error plotting atom: {e}")

    with tab2:
        st.subheader("Electronic Energy Transition")
        try:
            if n_initial == n_final:
                st.warning("Initial and final quantum numbers are the same. No transition occurs.")
            fig_transition = visualization.plot_energy_transition_plotly(atom_instance, n_initial, n_final)
            st.plotly_chart(fig_transition, use_container_width=True)
        except ValueError as e:
            st.error(f"Error plotting transition: {e}")

    with tab3:
        st.subheader("Perform Calculations")

        # Energy Level Calculation
        st.markdown("#### Calculate Energy Level")
        n_energy = int(st.number_input("Quantum Number (n) for Energy", min_value=1, value=1, step=1, key="n_energy"))
        if st.button("Calculate Energy"):
            try:
                energy_ev = atom_instance.calculate_energy_level(n_energy, 'eV')
                energy_j = atom_instance.calculate_energy_level(n_energy, 'J')
                st.metric(label=f"Energy for n={n_energy}", value=f"{energy_ev:.4f} eV", delta=f"{energy_j:.4e} J")
            except ValueError as e:
                st.error(str(e))

        st.markdown("---")

        # Orbit Radius Calculation
        st.markdown("#### Calculate Orbit Radius")
        n_radius = int(st.number_input("Quantum Number (n) for Radius", min_value=1, value=1, step=1, key="n_radius"))
        if st.button("Calculate Radius"):
            try:
                radius = atom_instance.calculate_orbit_radius(n_radius)
                st.metric(label=f"Radius for n={n_radius}", value=f"{radius:.4e} meters")
            except ValueError as e:
                st.error(str(e))

        st.markdown("---")

        # Transition Calculation
        st.markdown("#### Calculate Transition Properties")
        col1, col2 = st.columns(2)
        with col1:
            n_initial_calc = int(st.number_input("Initial n", min_value=1, value=2, step=1, key="n_initial_calc"))
        with col2:
            n_final_calc = int(st.number_input("Final n", min_value=1, value=1, step=1, key="n_final_calc"))

        if st.button("Calculate Transition"):
            try:
                data = atom_instance.calculate_transition(n_initial_calc, n_final_calc)
                if data is None:
                    st.info("No transition for n_initial = n_final.")
                else:
                    st.json(data)
            except ValueError as e:
                st.error(str(e))


if __name__ == "__main__":
    main()
