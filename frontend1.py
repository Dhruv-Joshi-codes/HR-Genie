import streamlit as st
import requests
import json
import os
from dotenv import load_dotenv

# --- Load environment variables ---
load_dotenv()
FASTAPI_ENDPOINT = os.getenv("FASTAPI_ENDPOINT")

# --- Streamlit App Setup ---
st.set_page_config(page_title="HR Chat Console", layout="centered")

st.markdown(
    """
    <style>
    /* General body styling */
    body {
        font-family: 'Courier New', Courier, monospace; /* Typewriter retro font */
    }
    .main {
        background: linear-gradient(135deg, #f5e8d3, #e8d4b5); /* Parchment-like gradient */
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.2);
        border: 2px solid #d68c45; /* Deep orange border */
        display: flex;
        flex-direction: column;
        min-height: 90vh;
        position: relative;
    }

    /* Title styling */
    h1 {
        background: linear-gradient(45deg, #d9c2a8, #d68c45);
        padding: 20px 30px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        color: #2f2f2f;
        border: 2px dashed #6d8b8b; /* Teal dashed border */
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.02); }
        100% { transform: scale(1); }
    }

    /* Tools sidebar styling */
    .tools-sidebar {
        position: fixed;
        top: 120px;
        right: 20px;
        width: 220px;
        background: #f5e8d3; /* Beige background */
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.2);
        border: 2px solid #d68c45;
        animation: slideIn 0.7s ease-out;
    }
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    .tool-item {
        padding: 10px 15px;
        margin: 8px 0;
        background: #e8d4b5;
        border-radius: 5px;
        color: #6d8b8b;
        font-weight: bold;
        border: 1px solid #d68c45;
        transition: transform 0.3s, background-color 0.3s;
        text-align: center;
    }
    .tool-item:hover {
        transform: rotate(2deg) scale(1.1);
        background-color: #d9c2a8;
    }

    /* Chat message styling */
    .chat-message {
        padding: 15px 20px;
        border-radius: 10px;
        margin-bottom: 15px;
        max-width: 75%;
        word-wrap: break-word;
        font-size: 1.1em;
        line-height: 1.6;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        background: #fffaf0; /* Off-white for retro paper */
        border: 1px solid #d68c45;
        animation: fadeInUp 0.5s ease-out;
    }
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(15px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .user-message {
        align-self: flex-end;
        margin-left: auto;
        border-bottom-right-radius: 0;
    }
    .bot-message {
        align-self: flex-start;
        margin-right: auto;
        border-bottom-left-radius: 0;
    }

    /* Chat history container */
    # .chat-container {
    #     flex-grow: 1;
    #     display: flex;
    #     flex-direction: column;
    #     gap: 15px;
    #     padding: 15px;
    #     max-height: calc(80vh - 120px);
    #     overflow-y: auto;
    #     border: 2px groove #d68c45;
    #     border-radius: 10px;
    #     background: #fffaf0;
    #     margin-bottom: 100px;
    #     padding-bottom: 20px;
    # }

    /* Fixed input container at the bottom */
    .fixed-input-container {
        position: fixed;
        bottom: 0;
        left: 0;
        right: 0;
        background: #f5e8d3;
        padding: 15px 20px;
        box-shadow: 0 -6px 12px rgba(0,0,0,0.2);
        z-index: 1000;
        display: flex;
        align-items: center;
        justify-content: center;
        width: 100%;
        box-sizing: border-box;
        border-top: 2px solid #d68c45;
    }
    .fixed-input-inner {
        width: 100%;
        max-width: 700px;
        display: flex;
        gap: 15px;
        align-items: center;
    }

    /* Input field styling */
    .stTextInput > div > div > input {
        border-radius: 15px;
        padding: 12px 20px;
        border: 2px solid #6d8b8b;
        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1);
        font-size: 1em;
        flex-grow: 1;
        outline: none;
        background: #fffaf0;
        transition: border-color 0.3s, box-shadow 0.3s;
    }
    .stTextInput > div > div > input:focus {
        border-color: #d68c45;
        box-shadow: 0 0 0 4px rgba(214, 140, 69, 0.3);
    }

    /* Button styling */
    .stButton > button {
        border-radius: 15px;
        background: linear-gradient(45deg, #d68c45, #e8b07a);
        color: #2f2f2f;
        padding: 12px 25px;
        border: 2px outset #6d8b8b;
        font-size: 1em;
        font-weight: bold;
        border: 3px solid #d68c45;
        cursor: pointer;
        transition: transform 0.3s, box-shadow 0.3s;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(0,0,0,0.3);
    }
    .stButton > button:active {
        transform: translateY(0);
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.2);
    }

    /* Hide Streamlit's default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True
)

st.title(" 🎙️ HR Chat Console 🎙️ ")

# --- Tools Sidebar ---
st.markdown(
    """
    <div class="tools-sidebar">
        <h3 style="text-align: center; color: #d68c45; font-size: 1.2em; border-bottom: 1px dashed #6d8b8b;">Available Tools 📜</h3>
        <div class="tool-item">📋 get_leave_balance</div>
        <div class="tool-item">📅 apply_leave</div>
        <div class="tool-item">🌴 list_upcoming_holidays</div>
        <div class="tool-item">📜 list_policies</div>
        <div class="tool-item">🏠 get_wfh_balance</div>
        <div class="tool-item">✅ can_apply_leave</div>
        <div class="tool-item">👥 list_all_employees</div>
        <div class="tool-item">🔍 get_employee_details</div>
    </div>
    """,
    unsafe_allow_html=True
)

# --- Initialize chat history ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Display chat messages ---
chat_display_container = st.container()
with chat_display_container:
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)
    for message in st.session_state.messages:
        if message["role"] == "user":
            st.markdown(f'<div class="chat-message user-message">{message["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-message bot-message">{message["content"]}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# --- Chat Input (Fixed at Bottom) ---
def send_message():
    user_input = st.session_state.chat_input_key
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})

        try:
            response = requests.post(FASTAPI_ENDPOINT, json={"query": user_input})
            response.raise_for_status()
            bot_response = response.json().get("response", "Error: No response from bot.")
        except requests.exceptions.ConnectionError:
            bot_response = "Error: Could not connect to the FastAPI server. Please ensure it's running."
        except requests.exceptions.HTTPError as e:
            bot_response = f"Error: HTTP error occurred - {e}"
        except json.JSONDecodeError:
            bot_response = "Error: Invalid JSON response from server."
        except Exception as e:
            bot_response = f"An unexpected error occurred: {e}"

        st.session_state.messages.append({"role": "bot", "content": bot_response})
        st.session_state.chat_input_key = ""

st.markdown('<div class="fixed-input-container"><div class="fixed-input-inner">', unsafe_allow_html=True)
with st.form(key="chat_form", clear_on_submit=False):
    col1, col2 = st.columns([8, 1])
    with col1:
        user_query = st.text_input(
            "Message Copilot",
            key="chat_input_key",
            placeholder="Type your message here...",
            label_visibility="collapsed"
        )
    with col2:
        submit_button = st.form_submit_button("Send", on_click=send_message)
st.markdown('</div></div>', unsafe_allow_html=True)