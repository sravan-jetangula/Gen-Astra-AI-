"""Clean public landing page for Gen Astra AI."""
import streamlit as st


def show():
    st.markdown("""
    <section class="landing-hero">
      <div class="eyebrow">DEVELOPER WORKSPACE</div>
      <h1>Gen Astra AI</h1>
      <p>Understand, review, improve and safely run your code.</p>
    </section>
    """, unsafe_allow_html=True)

    features = [
        ("Code understanding", "Get a clear explanation of what your code does."),
        ("Issue detection", "Review potential syntax, logic and security problems."),
        ("Code improvement", "Generate an improved version and inspect the changes."),
        ("Safe execution", "Run supported snippets in an isolated Docker sandbox."),
    ]
    columns = st.columns(4)
    for column, (title, description) in zip(columns, features):
        with column:
            st.markdown(
                f'<div class="feature-card"><h3>{title}</h3><p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown("<div class='landing-cta'>", unsafe_allow_html=True)
    if st.button("Get started", type="primary", use_container_width=True):
        st.session_state.show_auth = True
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    st.caption("AI-powered developer tools. Review generated changes before using them.")
