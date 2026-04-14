import streamlit as st

def apply_styles():
    st.markdown(
        """
        <style>

        .stApp {
            background-color: #F0F4F8;
            font-family: 'Inter', 'Segoe UI', sans-serif;
        }

        h1 {
            text-align: center !important;
            color: #1A365D !important;
            font-weight: 800 !important;
            letter-spacing: -0.5px;
            margin-bottom: 5px;
        }
        h2, h3 {
            color: #1A202C !important;
            font-weight: 700 !important;
        }

        /* Subtitle */
        .stMarkdown p {
            text-align: center;
            font-size: 16px;
            color: #4A5568 !important;
            margin-bottom: 20px;
        }

        .stButton > button {
            background-color: #1A365D !important;
            color: #FFFFFF !important;
            border-radius: 12px !important;
            border: none !important;
            height: 50px !important;
            font-weight: 700 !important;
            font-size: 16px !important;
            box-shadow: 0 4px 12px rgba(47, 128, 237, 0.35) !important;
            transition: all 0.25s ease !important;
            width: 100% !important;
        }

        .stButton > button:hover {
            background-color: #1A66CB !important;
            box-shadow: 0 6px 16px rgba(47, 128, 237, 0.5) !important;
            transform: translateY(-2px) !important;
        }

        div[data-baseweb="select"] > div {
            min-height: 55px !important;
            display: flex !important;
            align-items: center !important;
            padding: 0 12px !important;
            background-color: #FFFFFF !important;
            border-radius: 12px !important;
            border: 1px solid #E2E8F0 !important;
            color: #1A202C !important;
        }

        div[data-baseweb="select"] span {
            font-size: 15px !important;
            line-height: 1.5 !important;
        }

        /* Date + input fields */
        .stDateInput input, 
        .stTextInput input {
            height: 55px !important;
            border-radius: 12px !important;
            border: 1px solid #E2E8F0 !important;
            padding: 0 12px !important;
            font-size: 15px !important;
            color: #1A202C !important;
        }

        .stTextInput input,
        .stDateInput input {
            color: #FBFCF8 !important;  
            -webkit-text-fill-color: #FBFCF8 !important; 
            opacity: 1 !important;
        }

        div[data-baseweb="select"] > div:focus-within,
        .stDateInput input:focus,
        .stTextInput input:focus {
            border-color: #2F80ED !important;
            box-shadow: 0 0 0 1px #2F80ED !important;
        }

        div[data-testid="stAlert"] {
            background-color: #FFFFFF !important;
            border-radius: 16px !important;
            padding: 20px !important;
            box-shadow: 0 8px 20px rgba(0,0,0,0.06) !important;
            border: none !important;
            border-left: 6px solid #2F80ED !important;
        }

        div[data-testid="stAlert"] p {
            color: #2D3748 !important;
            font-size: 15px !important;
            line-height: 1.6 !important;
        }

        hr {
            border-top: 2px dashed #CBD5E0 !important;
            margin: 2em 0 !important;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {background-color: transparent !important;}

        label, .stSelectbox label, .stDateInput label {
            color: #1A202C !important;
            font-weight: 600 !important;
        }

        .stMarkdown, .stText {
            color: #2D3748 !important;
            font-size: 15px;
        }

        div[data-testid="stText"] {
            color: #1A202C !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )

