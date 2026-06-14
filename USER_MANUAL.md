# User Manual — Public Campaign Media Optimisation

This document explains how to install the package, run the optimiser programmatically, and use the CLI, Streamlit UI and Docker container.

1) Installing

- Clone the repository:

```
git clone <repo-url>
cd Repository
```

- Install dependencies (recommended to use a virtual environment):

```
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2) The media variables file

The model reads the media variables from an editable file (`media_data.csv` by default) so the values can be changed without touching the code. It needs four columns, one row per medium:

| Column | Meaning |
| --- | --- |
| `media_type` | Name of the medium (e.g. TV spot) |
| `people_reached` | Potential people reached if the medium is used |
| `unit_cost` | Cost of using the medium (€) |
| `perception_quality` | Perception quality score |

`media_data.csv` ships with the values from PUBL_CAM_OPTIMIZATION_TOOL.xlsm. Edit it, or supply your own CSV/Excel file. Common header variants (including the original xlsm labels such as "People Potentially Reached") are recognised automatically.

3) Importing the package in Python

```python
import pandas as pd
from public_cam_optimization.data import load_media_data
from public_cam_optimization.model import optimize_media_selection

df = load_media_data("media_data.csv")
result = optimize_media_selection(df, budget=40000, people_to_target=500000)
print(result)
```

4) Command-line usage

```
python main.py --input media_data.csv --budget 40000 --people-to-target 500000 --output selection.csv
```

5) Streamlit UI

```
streamlit run public_cam_optimization/ui.py
```

In the UI you upload or edit the media variables, enter the budget and the number of people to target, then click "Optimise media mix".

6) Docker

- Build the image and run the container (serves the Streamlit UI on port 8501):

```
docker build -t cam-opt .
docker run -p 8501:8501 cam-opt
```

7) File layout

- `public_cam_optimization/` — Python package
- `media_data.csv` — editable media variables (default input)
- `requirements.txt` — Python dependencies
- `main.py` — simple runner for the CLI
- `Dockerfile` — container image for the Streamlit app

8) Model

The optimiser is a binary selection model (using PuLP) that mirrors PUBL_CAM_OPTIMIZATION_TOOL.xlsm. Each medium is either used or not:

```
maximise    sum_i  use_i * people_reached_i * perception_quality_i
subject to  sum_i  use_i * unit_cost_i       <= budget
            sum_i  use_i * people_reached_i   >= people_to_target
            use_i in {0, 1}
```

It maximises perception-quality weighted reach, keeps total cost within budget and ensures the selection reaches at least the target number of people.

9) Extending the package

To add constraints or change the objective, edit `public_cam_optimization/model.py`. New parameters can be exposed through the CLI (`optimizer.py`) and the UI (`ui.py`).
