# Public Campaign Optimization (Python package)

This repository provides a Python package that implements a public campaign media-selection optimisation model with a Streamlit UI. The package helps users to download the repository and directly run the application on their system by using a command on the terminal : 

streamlit run public_cam_optimization/ui.py

The package gives users flexibility to change the variables related to media type "Perception quality", "Cost", "Reach", depending on the location where the advertisement needs to be done, both in media-data.csv and during application run.

Read more about background research and optimization model in "Report_Optmization" as attached in the repository.

Quickstart

- Install dependencies:

```
pip install -r requirements.txt
```

- Run the Streamlit app:

```
streamlit run public_cam_optimization/ui.py
```

Usage

- Provide a CSV or Excel file with columns: `media_type`, `people_reached`, `unit_cost`, `perception_quality` (an editable `media_data.csv` is included with the default values).
- Set the budget and the number of people to target in the UI, then click "Optimise media mix".
- The model selects the media mix that maximises perception-quality weighted reach, subject to the budget and the targeting requirement.

Notes

- This implementation uses a binary integer program (pulp): each medium is either used or not.
- See `USER_MANUAL.md` for the full model definition and file layout.

# More about Pulp

PuLP is a linear and mixed integer programming modeler written in Python. With PuLP, it is simple to create MILP optimisation problems and solve them with the latest open-source (or proprietary) solvers. PuLP can generate MPS or LP files and call solvers such as GLPK, COIN-OR CLP/CBC, CPLEX, GUROBI, MOSEK, XPRESS, CHOCO, MIPCL, HiGHS, SCIP/FSCIP.

reference: https://pypi.org/project/PuLP/


