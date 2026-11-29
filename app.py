import streamlit as st

from agent import ask_agent


# ==========================================
# 1. Page Configuration
# ==========================================

st.set_page_config(
    page_title="Telecom Agentic AI",
    page_icon="📡",
    layout="wide"
)


# ==========================================
# 2. Title
# ==========================================

st.title("📡 Telecom Agentic AI")

st.write(
    "Ask questions about Telecom documentation, "
    "FTTH data, or request a visualization."
)


# ==========================================
# 3. User Question
# ==========================================

question = st.text_input(
    "Ask your Telecom question:",
    placeholder=(
        "Example: What is OLT?"
    )
)


# ==========================================
# 4. Ask Button
# ==========================================

if st.button("Ask Question"):

    if not question.strip():

        st.warning(
            "Please enter a question."
        )

    else:

        # ==================================
        # Run Agent
        # ==================================

        with st.spinner(
            "Agent is working..."
        ):

            route, answer, fig = ask_agent(
                question
            )


        # ==================================
        # Show Route
        # ==================================

        st.info(
            f"Agent selected: **{route}**"
        )


        # ==================================
        # Show Answer
        # ==================================

        st.subheader("Answer")

        st.write(answer)


        # ==================================
        # Show Graph
        # ==================================

        if fig is not None:

            st.subheader(
                "📊 Visualization"
            )

            st.pyplot(fig)


# ==========================================
# 5. Footer
# ==========================================

st.divider()

st.caption(
    "Telecom Agentic AI | "
    "Document Search + Excel Analysis + Visualization"
)