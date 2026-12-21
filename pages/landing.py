"""Public landing page for the Gen Astra AI developer workbench."""
import streamlit as st


def show():
    st.markdown("""
    <section class="landing-hero">
      <div class="eyebrow">GEN ASTRA AI · GROK-POWERED DEVELOPER WORKSPACE</div>
      <h1>Understand your code.<br>Improve what matters.</h1>
      <p>One focused workspace to explain code, surface defects, propose safer changes and run supported programs inside an isolated sandbox.</p>
      <div class="hero-pills">
        <span>AI code review</span><span>Issue detection</span><span>Sandbox execution</span>
      </div>
    </section>
    """, unsafe_allow_html=True)

    st.markdown("### From source code to a clearer next step")
    features = [
        ("01 · Understand", "Get a plain-language explanation of purpose, inputs, outputs and likely complexity."),
        ("02 · Review", "Inspect potential syntax, logic, runtime and security findings with suggested fixes."),
        ("03 · Improve & run", "Compare an AI-proposed version, then run supported code in a restricted Docker sandbox."),
    ]
    columns = st.columns(3)
    for column, (title, description) in zip(columns, features):
        with column:
            st.markdown(
                f'<div class="feature-card"><div class="feature-number">{title[:2]}</div><h3>{title[5:]}</h3><p>{description}</p></div>',
                unsafe_allow_html=True,
            )

    st.markdown("""
    <div class="landing-note">
      <strong>Built for transparent reviews.</strong>
      <span>AI suggestions are not proof of correctness. Review generated changes and run tests before using them.</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div class='landing-cta'>", unsafe_allow_html=True)
    if st.button("Open your workspace", type="primary", use_container_width=True):
        st.session_state.show_auth = True
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    st.caption("AI analysis requires an xAI Grok API key (or configured Groq compatibility key). Secure execution requires Docker and the sandbox image on the app host.")
