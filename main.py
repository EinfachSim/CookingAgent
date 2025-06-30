### Very basic chat for prototyping

import streamlit as st
from agents import MasterModel
from dotenv import load_dotenv
load_dotenv()

st.title("💬 Simple Chatbot")
model = MasterModel("mistral/mistral-small-2506")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
if prompt := st.chat_input("Type your message..."):
    # User message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Bot response (simple echo or dummy logic)

    with st.status("🤖 Thinking... please wait", expanded=False) as status:
        response = model.respond(prompt)
        status.update(label="✅ Done!", state="complete")
    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        st.markdown(response)
