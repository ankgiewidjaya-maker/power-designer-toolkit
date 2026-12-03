import streamlit as st

def show_guide(title, purpose, steps, fields, formula=None, result=None, cautions=None, example=None):
    """Render contextual in-app instructions for the current engineering module."""
    with st.expander(f"📘 How to Use · {title}", expanded=False):
        st.markdown(f"**Purpose**  \n{purpose}")
        st.markdown("#### Workflow")
        for idx, step in enumerate(steps, 1):
            st.markdown(f"{idx}. {step}")
        st.markdown("#### Input field guide")
        for name, meaning in fields:
            st.markdown(f"- **{name}:** {meaning}")
        if example:
            st.info(f"**Example / training data:** {example}")
        if formula:
            st.markdown("#### Calculation basis")
            st.latex(formula)
        if result:
            st.markdown(f"**How to read the result:** {result}")
        if cautions:
            st.warning("**Engineering checks:**\n\n" + "\n".join(f"- {x}" for x in cautions))
