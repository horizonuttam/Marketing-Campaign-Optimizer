"""Optimisation model for public campaign media selection.

Binary selection model that mirrors PUBL_CAM_OPTIMIZATION_TOOL.xlsm:

    maximise    sum_i  use_i * people_reached_i * perception_quality_i
    subject to  sum_i  use_i * unit_cost_i       <= budget
                sum_i  use_i * people_reached_i   >= people_to_target
                use_i in {0, 1}

Each medium is either used or not. The objective maximises perception-quality
weighted reach; the cost of the selected media must stay within budget and the
total people reached must meet the targeting requirement.
"""
from typing import List
import pandas as pd
import pulp

REQUIRED_COLUMNS: List[str] = [
    "media_type",
    "people_reached",
    "unit_cost",
    "perception_quality",
]


def optimize_media_selection(
    df: pd.DataFrame,
    budget: float,
    people_to_target: float,
) -> pd.DataFrame:
    """Select the media mix that maximises perception-quality weighted reach.

    Args:
        df: DataFrame with columns 'media_type', 'people_reached', 'unit_cost'
            and 'perception_quality' (one row per medium).
        budget: maximum total cost of the selected media.
        people_to_target: minimum total number of people the selection must reach.

    Returns:
        DataFrame (one row per medium) with the original variables plus:
            'selected'       — 1 if the medium is used, else 0
            'reach_achieved' — people_reached when selected, else 0
            'quality_value'  — selected * people_reached * perception_quality
        sorted with selected media first. Raises ValueError on bad input or
        when no feasible selection exists.
    """
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Input is missing required column(s): {', '.join(missing)}. "
            f"Expected columns: {', '.join(REQUIRED_COLUMNS)}"
        )

    df = df.copy().reset_index(drop=True)

    prob = pulp.LpProblem("public_campaign_media_selection", pulp.LpMaximize)

    # Binary decision variable per medium: use it (1) or not (0).
    use = {
        i: pulp.LpVariable(f"use_{i}", cat="Binary")
        for i in df.index
    }

    # Objective: maximise perception-quality weighted reach.
    prob += pulp.lpSum(
        use[i] * float(df.loc[i, "people_reached"]) * float(df.loc[i, "perception_quality"])
        for i in df.index
    )

    # Budget constraint: total cost of selected media must not exceed budget.
    prob += (
        pulp.lpSum(use[i] * float(df.loc[i, "unit_cost"]) for i in df.index) <= budget,
        "budget",
    )

    # Targeting constraint: total reach of selected media must meet the target.
    prob += (
        pulp.lpSum(use[i] * float(df.loc[i, "people_reached"]) for i in df.index)
        >= people_to_target,
        "people_to_target",
    )

    status = prob.solve(pulp.PULP_CBC_CMD(msg=0))

    if pulp.LpStatus[status] != "Optimal":
        raise ValueError(
            "No feasible media selection found. Try increasing the budget or "
            "lowering the number of people to target."
        )

    rows = []
    for i in df.index:
        selected = int(round(pulp.value(use[i]) or 0))
        reach = float(df.loc[i, "people_reached"])
        quality = float(df.loc[i, "perception_quality"])
        rows.append({
            "media_type": df.loc[i, "media_type"],
            "people_reached": reach,
            "unit_cost": float(df.loc[i, "unit_cost"]),
            "perception_quality": quality,
            "selected": selected,
            "reach_achieved": selected * reach,
            "quality_value": selected * reach * quality,
        })

    res = pd.DataFrame(rows)
    res = res.sort_values(
        ["selected", "quality_value"], ascending=[False, False]
    ).reset_index(drop=True)
    return res
