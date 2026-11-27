# Power Designer Toolkit — prototype v0.1

A browser-based prototype for preliminary electrical calculations.

## Included modules

- Dashboard
- Three-phase electrical calculator
- Preliminary cable voltage-drop estimator
- CT and circuit-breaker preliminary screening
- Engineering review checklist

## Important limitations

This is an educational / preliminary engineering prototype. It does not generate relay settings, prove protection coordination, validate a complete cable design, or approve equipment for operation. Inputs and assumptions must be reviewed by a qualified engineer against project data, manufacturer documentation, and applicable standards.

Do not upload confidential company or project data to a public hosting service.

## Deploy using a browser

### Option A: GitHub + Streamlit Community Cloud

1. Create a GitHub account if you do not already have one.
2. Create a **private repository** named `power-designer-toolkit`.
3. Upload `app.py` and `requirements.txt`.
4. Open Streamlit Community Cloud and connect the repository.
5. Select `app.py` as the main file and deploy.
6. Verify the app with non-confidential test data.

**Access-control warning:** a private GitHub repository does not automatically make a deployed app private. Confirm the hosting plan's current access-control features before using it for a team. If the deployment does not support the required authenticated access, do not use it for confidential work; use an organization-approved hosting platform with SSO/authentication and access controls.

Official links:
- https://github.com/
- https://share.streamlit.io/
- https://docs.streamlit.io/deploy/streamlit-community-cloud

### Option B: Browser development

You can edit code in a browser-based development environment such as GitHub Codespaces, then commit the files to your repository. The app still needs a hosting service to be reachable by teammates through a stable URL.

## Local test (optional, for the developer)

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

End users do not need to install anything when the app is properly deployed and accessible.

## Suggested next steps

1. Add validated manufacturer equipment catalogues.
2. Add authenticated access and role-based permissions.
3. Add calculation test cases and independent verification.
4. Add versioned project inputs and audit trail.
5. Add validated protection curves and coordination analysis only after the calculation model has been specified and tested.
