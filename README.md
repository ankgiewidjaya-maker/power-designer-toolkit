# Power Designer Toolkit — v0.2.0

Industrial-themed Streamlit application for preliminary electrical engineering calculations.

## Included modules
- Dashboard with temporary session calculation history
- Three-phase electrical calculator
- Cable voltage-drop estimator (3-phase AC, 1-phase AC, DC)
- Preliminary 50/51 and 50N/51N protection screening
- Engineering review checklist
- CSV calculation exports

## Architecture
- `pages/`: Streamlit user interface
- `calculations/`: calculation functions separated from the UI
- `utils/`: CSV export and session history
- `tests/`: automated calculation tests

## Run locally
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Run tests:
```bash
pytest -q
```

## Important engineering limitations
This is an educational / preliminary engineering prototype. It does not prove protection coordination, generate approved relay settings, validate complete cable sizing, or approve equipment for operation. Verify all formulas, assumptions, manufacturer data, project requirements and applicable standards independently.

Session history is temporary. Do not upload confidential company or project data to public hosting.
