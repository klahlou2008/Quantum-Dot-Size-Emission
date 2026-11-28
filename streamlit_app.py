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


def wavelength_to_rgb(wavelength):
    # Rough mapping from visible wavelength to RGB color.

    if wavelength < 380:
        return 120, 120, 120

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
        return 120, 120, 120

    red = int(max(0, min(1, red)) * 255)
    green = int(max(0, min(1, green)) * 255)
    blue = int(max(0, min(1, blue)) * 255)

    return red, green, blue



diameter_control = st.components.v2.component(
    "quantum_dot_diameter",
    html="""
        <div class="diameter-slider">
            <label for="diameter">Quantum dot diameter</label>
            <output id="diameter-value" for="diameter"></output>
            <input id="diameter" type="range" min="3" max="8" step="0.1" value="5">
        </div>
        <div class="qd-stage" role="img">
            <div class="qd-dot"></div>
        </div>
        <dl class="qd-metrics">
            <div><dt>Wavelength</dt><dd id="wavelength"></dd></div>
            <div><dt>Transition energy</dt><dd id="energy"></dd></div>
        </dl>
    """,
    css="""
        .diameter-slider {
            display: grid;
            grid-template-columns: 1fr auto;
            gap: .45rem .75rem;
            align-items: baseline;
            padding-bottom: .9rem;
            font-size: .875rem;
        }
        .diameter-slider output, .qd-metrics dd {
            font-variant-numeric: tabular-nums;
        }
        .diameter-slider input {
            grid-column: 1 / -1;
            width: 100%;
            margin: 0;
            color-scheme: dark;
            accent-color: var(--st-primary-color, #2c8a5b);
            cursor: pointer;
        }
        .diameter-slider input:focus-visible {
            outline: 2px solid #61e6a1;
            outline-offset: 4px;
            border-radius: 4px;
        }
        .qd-stage {
            height: 182px;
            display: grid;
            place-items: center;
            overflow: hidden;
            border-radius: 12px;
            background: #fff;
        }
        .qd-dot {
            width: var(--diameter);
            aspect-ratio: 1;
            box-sizing: border-box;
            border-radius: 50%;
            border: 1px solid rgba(13, 23, 40, .25);
            background: radial-gradient(circle at 34% 29%,
                #fff 0%, var(--highlight) 21%, var(--surface) 56%, var(--emission) 100%);
            box-shadow: 0 0 24px var(--halo), 0 0 55px var(--glow);
        }
        .qd-metrics {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: .75rem;
            margin: .9rem 0 0;
        }
        .qd-metrics dt {
            font-size: .875rem;
        }
        .qd-metrics dd {
            margin: .15rem 0 0;
            font-size: clamp(1.15rem, 2.3vw, 1.55rem);
        }
    """,
    js="""
        export default function ({ parentElement, data, setStateValue }) {
            const slider = parentElement.querySelector("#diameter");
            const diameterValue = parentElement.querySelector("#diameter-value");
            const wavelengthValue = parentElement.querySelector("#wavelength");
            const energyValue = parentElement.querySelector("#energy");
            const stage = parentElement.querySelector(".qd-stage");
            const dot = parentElement.querySelector(".qd-dot");

            function updatePreview() {
                const diameter = Number(slider.value);
                const index = Math.round((diameter - Number(slider.min)) / Number(slider.step));
                const { energy, wavelength, rgb, size } = data.samples[index];
                const diameterText = diameter.toFixed(1) + " nm";
                const wavelengthText = wavelength.toFixed(0) + " nm";

                diameterValue.textContent = diameterText;
                wavelengthValue.textContent = wavelengthText;
                energyValue.textContent = energy.toFixed(2) + " eV";
                slider.setAttribute("aria-valuetext", diameterText);
                stage.setAttribute("aria-label", "Quantum dot: " + diameterText + ", wavelength: " + wavelengthText);

                dot.style.setProperty("--diameter", size + "px");
                const emission = rgb.join(",");
                const highlight = rgb.map(channel => Math.round(channel * .30 + 255 * .70)).join(",");
                const surface = rgb.map(channel => Math.round(channel * .72 + 255 * .28)).join(",");
                dot.style.setProperty("--emission", "rgb(" + emission + ")");
                dot.style.setProperty("--highlight", "rgb(" + highlight + ")");
                dot.style.setProperty("--surface", "rgb(" + surface + ")");
                dot.style.setProperty("--halo", "rgba(" + emission + ",.7)");
                dot.style.setProperty("--glow", "rgba(" + emission + ",.38)");
            }

            slider.value = data.diameter;
            updatePreview();
            slider.oninput = updatePreview;
            slider.onchange = () => setStateValue("diameter", Number(slider.value));
        }
    """,
)


def diameter_samples():
    samples = []
    for step in range(51):
        diameter = (30 + step) / 10
        energy, wavelength = calculate_transition(diameter)
        samples.append(
            {
                "energy": float(energy),
                "wavelength": float(wavelength),
                "rgb": wavelength_to_rgb(wavelength),
                "size": round(64 + (diameter - 3) * 14),
            }
        )
    return samples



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
    slider_key = "quantum_dot_slider"
    selected = st.session_state.get(slider_key, {}).get("diameter", 5.0)
    selection = diameter_control(
        data={"diameter": selected, "samples": diameter_samples()},
        default={"diameter": selected},
        key=slider_key,
        on_diameter_change=lambda: None,
    )
    diameter = selection.diameter
    energy, wavelength = calculate_transition(diameter)
    red, green, blue = wavelength_to_rgb(wavelength)
    color = f"rgb({red},{green},{blue})"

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
            line=dict(color="#61e6a1", width=3),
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
        paper_bgcolor="#0d1728",
        plot_bgcolor="#0d1728",
        font=dict(color="#f7f9fc"),
        showlegend=False,
    )
    fig.update_xaxes(title="Diameter (nm)", gridcolor="#2b374c", automargin=True)
    fig.update_yaxes(title="Wavelength (nm)", gridcolor="#2b374c", automargin=True)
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
