import streamlit as st
import boto3
from botocore.exceptions import ClientError
import json
import os
from dotenv import load_dotenv
from bedrock_utils import query_knowledge_base, generate_response, valid_prompt

load_dotenv()


# Streamlit UI
st.title("Bedrock Chat Application")

# Sidebar for configurations
st.sidebar.header("Configuration")
model_options = ["anthropic.claude-3-haiku-20240307-v1:0", "anthropic.claude-3-5-sonnet-20240620-v1:0"]
default_model = os.getenv("DEFAULT_MODEL_ID", model_options[0])
default_model_index = model_options.index(default_model) if default_model in model_options else 0

default_kb_id = os.getenv("BEDROCK_KB_ID", "your-knowledge-base-id")
default_temperature = max(0.0, min(1.0, float(os.getenv("DEFAULT_TEMPERATURE", "1"))))
default_top_p = max(0.0, min(1.0, float(os.getenv("DEFAULT_TOP_P", "1"))))

model_id = st.sidebar.selectbox("Select LLM Model", model_options, index=default_model_index)
kb_id = st.sidebar.text_input("Knowledge Base ID", default_kb_id)
temperature = st.sidebar.select_slider("Temperature", [i / 10 for i in range(0, 11)], value=round(default_temperature, 1))
top_p = st.sidebar.select_slider("Top_P", [i / 1000 for i in range(0, 1001)], value=round(default_top_p, 3))

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("What would you like to know?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if valid_prompt(prompt, model_id):
        # Query Knowledge Base
        kb_results = query_knowledge_base(prompt, kb_id)
        
        # Prepare context from Knowledge Base results
        context = "\n".join([result['content']['text'] for result in kb_results])
        
        # Generate response using LLM
        full_prompt = f"Context: {context}\n\nUser: {prompt}\n\n"
        response = generate_response(full_prompt, model_id, temperature, top_p)
    else:
        response = "I'm unable to answer this, please try again"
    
    # Display assistant response
    with st.chat_message("assistant"):
        st.markdown(response)
    st.session_state.messages.append({"role": "assistant", "content": response})