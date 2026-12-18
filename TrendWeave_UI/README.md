# TrendWeave Enhancement

This folder contains a separate Streamlit dashboard and data-governance starter.
It reads CSV and PNG exports from the sibling `TrendWeave` project.

## Run

From this folder, use the original project's Python environment:

```powershell
..\TrendWeave\.venv\Scripts\python.exe -m streamlit run app.py
```

## Data location

The dashboard reads `../TrendWeave/outputs/data` and `../TrendWeave/outputs/figures`.
It does not rerun the model or modify the original project.

## Constraint 4

Every external dataset must be registered with its original source, URL,
licence/terms, collection method, attribution requirements and privacy status.
Do not mark a source as approved until the permission to reuse it has been
checked. Public accessibility alone is not proof of reuse permission.

The starter source registry deliberately marks sources as `unknown` until
the team verifies the exact original dataset identity and terms.
