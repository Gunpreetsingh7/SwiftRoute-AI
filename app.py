import streamlit as st
from openai import OpenAIError
import re

from qa import generate_answer, load_chunks, retrieve

st.set_page_config(page_title="SwiftRoute Support Assistant")
st.title("SwiftRoute Support Assistant")
st.caption("Ask about delivery, returns, or damaged parcels.")

if "last_question" not in st.session_state:
    st.session_state.last_question = ""

with st.form("question_form"):
    question = st.text_input("Your question")
    submitted = st.form_submit_button("Ask")

if submitted:
    question = question.strip()

    if not question:
        st.info("Enter a question first.")

    else:
        previous = st.session_state.last_question
        q = question.lower()

        is_follow_up = (
            q.startswith(("and ", "what about ", "how about "))
            or bool(re.search(
                r"\b(it|its|they|them|this|that|these|those)\b", q
            ))
            or len(q.split()) <= 5
        )

        query = question

        if previous and is_follow_up:
            query = (
                f"Previous question: {previous}\n"
                f"Current question: {question}"
            )

        results = retrieve(query, load_chunks())

        try:
            with st.spinner("Checking the policies..."):
                answer = generate_answer(query, results)

        except OpenAIError as error:
            st.error(f"OpenAI request failed: {type(error).__name__}")

        else:
            st.session_state.last_question = question

            if previous and is_follow_up:
                st.caption(f"Using previous question: {previous}")

            st.subheader("Answer")
            st.write(answer)

            if results:
                with st.expander("Retrieved policy passages"):
                    for result in results:
                        st.write(f"**{result['source']}**")
                        st.write(result["text"])