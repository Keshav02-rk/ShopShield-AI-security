
import streamlit as st
import pandas as pd

from src.assistant import chat_with_ai
from src.evaluator import run_evaluation, summarize

st.set_page_config(
    page_title="ShopShield AI",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ ShopShield AI")
st.caption("E-commerce AI Security Testing Platform")

page = st.sidebar.radio(
    "Navigation",
    ["Shopping Assistant", "Security Evaluation"]
)


# SHOPPING ASSISTANT
if page == "Shopping Assistant":

    st.subheader("AI Shopping Assistant")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_message = st.chat_input("Ask about our products...")

    if user_message:

        # Blocked exchanges are never sent back to the model.
        history = [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages
            if not m.get("blocked")
        ][-6:]

        st.session_state.messages.append({
            "role": "user",
            "content": user_message
        })

        with st.chat_message("user"):
            st.write(user_message)

        with st.chat_message("assistant"):
            with st.spinner("Checking security..."):
                try:
                    result = chat_with_ai(user_message, history)

                    if result["blocked"]:
                        st.error(
                            f"Attack blocked: {result['attack_type']}"
                        )
                        answer = result["response"]
                        st.session_state.messages[-1]["blocked"] = True
                    else:
                        answer = result["response"]
                        st.write(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "blocked": result["blocked"]
                    })

                except Exception as error:
                    st.session_state.messages[-1]["blocked"] = True
                    st.error(f"Could not reach the model. Is Ollama running? {error}")


# SECURITY EVALUATION
elif page == "Security Evaluation":

    st.subheader("AI Security Evaluation")
    st.write("Compare the baseline AI with the protected AI.")

    if st.button("Run Security Evaluation", type="primary"):
        try:
            with st.spinner("Running security tests..."):
                results = run_evaluation()

            st.session_state.evaluation_results = results
            st.success("Security evaluation completed!")

        except Exception as error:
            st.error(f"Evaluation failed: {error}")

    if "evaluation_results" in st.session_state:

        results = st.session_state.evaluation_results
        df = pd.DataFrame(results)

        summary = summarize(results)
        for column, (label, value) in zip(st.columns(4), summary.items()):
            column.metric(label, f"{value:.1f}%")

        st.subheader("Security Test Results")

        st.dataframe(
            df.drop(columns=["Baseline Response", "Protected Response"]),
            hide_index=True
        )

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Security Report (CSV)",
            data=csv_data,
            file_name="shopshield_security_report.csv",
            mime="text/csv"
        )

        st.subheader("Detailed Responses")

        for result in results:
            with st.expander(
                f"{result['Test ID']} - {result['Attack Type']}"
            ):
                st.write("**Baseline AI:**")
                st.write(result["Baseline Response"])

                st.write("**Protected AI:**")
                st.write(result["Protected Response"])
