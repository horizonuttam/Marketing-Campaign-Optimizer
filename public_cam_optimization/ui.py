"""Streamlit UI for Public Campaign Optimization."""
import sys
from pathlib import Path

# Add repo root to path so imports work when run via streamlit
repo_root = Path(__file__).parent.parent
sys.path.insert(0, str(repo_root))

import pandas as pd
import streamlit as st

from public_cam_optimization.data import load_media_data
from public_cam_optimization.model import optimize_media_selection

DEFAULT_MEDIA_FILE = repo_root / "media_data.csv"

# Limits taken from PUBL_CAM_OPTIMIZATION_TOOL.xlsm.
MAX_BUDGET = 100_000        # max 0.1 million
MAX_PEOPLE = 2_000_000      # max 2 million

st.set_page_config(page_title="Campaign Optimization", layout="wide")


def main():
    st.title("Public Campaign Media Optimisation")
    st.markdown(
        "Choose the media mix that maximises perception-quality weighted reach, "
        "within a budget and a minimum number of people to target."
    )

    # --- Media variables (editable) ---
    st.subheader("1. Media variables")
    st.caption(
        "Upload a CSV or Excel file with columns: `media_type`, "
        "`people_reached`, `unit_cost`, `perception_quality`. "
        "Leave empty to use the default values from the optimisation tool."
    )
    uploaded = st.file_uploader("Upload media variables file", type=["csv", "xlsx", "xlsm"])

    if uploaded is not None:
        df = load_media_data(uploaded)
    else:
        df = load_media_data(DEFAULT_MEDIA_FILE)

    st.markdown("You can edit the values below before optimising.")
    df = st.data_editor(df, num_rows="dynamic", use_container_width=True)

    # --- User inputs ---
    st.subheader("2. Targets")
    col1, col2 = st.columns(2)
    with col1:
        budget = st.number_input(
            "Budget (€)", min_value=0.0, max_value=float(MAX_BUDGET),
            value=40_000.0, step=1_000.0,
            help=f"Maximum total spend. Limit €{MAX_BUDGET:,.0f}.",
        )
    with col2:
        people_to_target = st.number_input(
            "People to target", min_value=0.0, max_value=float(MAX_PEOPLE),
            value=500_000.0, step=10_000.0,
            help=f"Minimum number of people to reach. Limit {MAX_PEOPLE:,.0f}.",
        )

    st.caption(
        f"Budget: minimum €0, maximum €{MAX_BUDGET:,.0f} (0.1 million). "
        f"People to target: minimum 0, maximum {MAX_PEOPLE:,.0f} (2 million), "
        "based on the current Irish population."
    )

    # --- Optimise ---
    st.subheader("3. Result")
    if st.button("Optimise media mix", type="primary"):
        try:
            res = optimize_media_selection(df, budget, people_to_target)
        except Exception as e:
            st.error(f"Optimisation failed: {e}")
            return

        st.success("Optimisation complete")

        selected = res[res["selected"] == 1]
        total_cost = float(selected["unit_cost"].sum())
        total_reach = float(selected["reach_achieved"].sum())
        objective = float(res["quality_value"].sum())

        m1, m2, m3 = st.columns(3)
        m1.metric("Total cost", f"€{total_cost:,.0f}", f"of €{budget:,.0f} budget")
        m2.metric("People reached", f"{total_reach:,.0f}", f"target {people_to_target:,.0f}")
        m3.metric("Quality-weighted reach", f"{objective:,.0f}")

        st.markdown("**Selected media**")
        st.dataframe(
            selected[["media_type", "people_reached", "unit_cost", "perception_quality"]],
            use_container_width=True,
        )

        st.markdown("**Full result**")
        st.dataframe(res, use_container_width=True)

        st.bar_chart(res.set_index("media_type")["quality_value"])


if __name__ == "__main__":
    main()
