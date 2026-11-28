import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from physics import calculate_transition


st.set_page_config(
    page_title="Quantum Dot Size vs. Emission",
    page_icon="⚛️",
    layout="wide"
)


def wavelength_to_color(wavelength):
    # Rough mapping from visible wavelength to RGB color.

    if wavelength < 380:
        return "rgb(120,120,120)"

    if wavelength < 440:
        red = -(wavelength - 440) / 60
        green = 0
        blue = 1

    elif wavelength < 490:
        red = 0
        green = (wavelength - 440) / 50
        blue = 1

    elif wavelength < 510:
        red = 0
        green = 1
        blue = -(wavelength - 510) / 20

    elif wavelength < 580:
        red = (wavelength - 510) / 70
        green = 1
        blue = 0

    elif wavelength < 645:
        red = 1
        green = -(wavelength - 645) / 65
        blue = 0

    elif wavelength <= 750:
        red = 1
        green = 0
        blue = 0

    else:
        return "rgb(120,120,120)"

    red = int(max(0, min(1, red)) * 255)
    green = int(max(0, min(1, green)) * 255)
    blue = int(max(0, min(1, blue)) * 255)

    return f"rgb({red},{green},{blue})"



st.markdown(
    """
    <style>
        .stMainBlockContainer, [data-testid="stAppViewContainer"] .block-container {
            max-width: 1180px;
            padding-top: 3.35rem;
            padding-bottom: 1.25rem;
        }
        [data-testid="stHeading"] h1 {
            padding: 0 0 .15rem;
            font-size: clamp(1.7rem, 4vw, 2.45rem);
            letter-spacing: -.035em;
        }
        [data-testid="stHeading"] h2 {
            padding: 0 0 .12rem;
            font-size: 1.15rem;
        }
        .qd-stage {
            height: 182px;
            display: grid;
            place-items: center;
            overflow: hidden;
            border-radius: 12px;
            background: radial-gradient(ellipse at center, #222d47 0%, #101829 70%);
        }
        .qd-dot {
            width: var(--diameter);
            aspect-ratio: 1;
            border-radius: 50%;
            border: 1px solid rgba(255, 255, 255, .48);
            background: radial-gradient(circle at 34% 29%,
                #fff 0%, var(--highlight) 21%, var(--surface) 56%, var(--emission) 100%);
            box-shadow: 0 0 24px var(--halo), 0 0 55px var(--glow);
        }
        [data-testid="stMetricValue"] {
            font-size: clamp(1.15rem, 2.3vw, 1.55rem);
        }
        @media (min-width: 768px) and (max-height: 820px) {
            .stMainBlockContainer, [data-testid="stAppViewContainer"] .block-container {
                padding-top: 2.6rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Quantum Dot Size vs. Optical Transition")
st.caption("Adjust the size of a CdSe quantum dot to see how its predicted wavelength changes.")

controls, chart = st.columns([1, 1.75], gap="medium")

with controls:
    diameter = st.slider(
        "Quantum dot diameter",
        min_value=3.0,
        max_value=8.0,
        value=5.0,
        step=0.1,
        format="%.1f nm",
    )
    energy, wavelength = calculate_transition(diameter)
    color = wavelength_to_color(wavelength)
    channels = tuple(int(channel) for channel in color[4:-1].split(","))
    red, green, blue = channels
    highlight = tuple(round(channel * .30 + 255 * .70) for channel in channels)
    surface = tuple(round(channel * .72 + 255 * .28) for channel in channels)
    dot_size = round(64 + (diameter - 3) * 14)

    st.markdown(
        f"""
        <div class="qd-stage" role="img"
             aria-label="Illustration of a {diameter:.1f} nanometer quantum dot at {wavelength:.0f} nanometers"
             style="--diameter:{dot_size}px; --emission:{color};
                    --highlight:rgb{highlight}; --surface:rgb{surface};
                    --halo:rgba({red},{green},{blue},.7);
                    --glow:rgba({red},{green},{blue},.38);">
            <div class="qd-dot"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    wavelength_metric, energy_metric = st.columns(2)
    wavelength_metric.metric("Wavelength", f"{wavelength:.0f} nm")
    energy_metric.metric("Transition energy", f"{energy:.2f} eV")

with chart:
    st.subheader("Diameter vs. wavelength")

    diameters = np.linspace(3, 8, 200)
    wavelengths = [calculate_transition(size)[1] for size in diameters]

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=diameters,
            y=wavelengths,
            mode="lines",
            name="Brus model",
            line=dict(color="#8faaff", width=3),
            hovertemplate="%{x:.2f} nm diameter<br>%{y:.1f} nm wavelength<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[diameter],
            y=[wavelength],
            mode="markers",
            marker=dict(size=15, color=color, line=dict(width=2, color="white")),
            name="Selected quantum dot",
            hovertemplate="%{x:.1f} nm diameter<br>%{y:.1f} nm wavelength<extra>Selected</extra>",
        )
    )
    fig.update_layout(
        template="plotly_dark",
        height=340,
        margin=dict(l=12, r=18, t=12, b=10),
        paper_bgcolor="#101829",
        plot_bgcolor="#101829",
        font=dict(color="#dfe8ff"),
        showlegend=False,
    )
    fig.update_xaxes(title="Diameter (nm)", gridcolor="#2a3650", automargin=True)
    fig.update_yaxes(title="Wavelength (nm)", gridcolor="#2a3650", automargin=True)
    st.plotly_chart(fig, use_container_width=True, config={"displaylogo": False}, theme=None)

if "measurements" not in st.session_state:
    st.session_state.measurements = []

if st.button("Save current measurement"):
    st.session_state.measurements.append(
        {
            "Diameter (nm)": round(diameter, 2),
            "Energy (eV)": round(energy, 3),
            "Wavelength (nm)": round(wavelength, 1),
        }
    )

measurements = st.session_state.measurements
with st.expander(f"Saved predictions ({len(measurements)})"):
    if measurements:
        dataframe = pd.DataFrame(measurements)
        st.dataframe(dataframe, use_container_width=True)
        download, clear = st.columns(2)
        download.download_button(
            "Download CSV",
            dataframe.to_csv(index=False),
            file_name="quantum_dot_measurements.csv",
            mime="text/csv",
        )
        if clear.button("Clear measurements"):
            measurements.clear()
            st.rerun()
    else:
        st.caption("Use Save current measurement to record the current prediction.")

with st.expander("How the model works"):
    st.markdown(
        "A smaller quantum dot confines electrons and holes more strongly, "
        "increasing the transition energy and shortening the wavelength."
    )
    st.latex(
        r"""
        E(R)=E_{g,\mathrm{bulk}}
        +\frac{\pi^2\hbar^2}{2R^2}
        \left(\frac{1}{m_e^*}+\frac{1}{m_h^*}\right)
        -\frac{1.8e^2}{4\pi\epsilon_0\epsilon_rR}
        """
    )
    st.caption(
        "The Brus equation uses a simplified effective-mass model. Real results "
        "also depend on surface states, ligands, defects, crystal structure, and size distributions. "
        "The displayed color is approximate."
    )
