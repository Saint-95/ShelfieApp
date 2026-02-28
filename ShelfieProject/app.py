import streamlit as st
import google.generativeai as genai
from PIL import Image
import time

# --- CONFIGURATION ---
st.set_page_config(page_title="Shelfie AI", page_icon="", layout="wide")

# Custom CSS to make it look "Premium"
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stButton>button { width: 100%; border-radius: 20px; height: 3em; background-color: #6C63FF; color: white; }
    </style>
    """, unsafe_allow_html=True)

# --- SIDEBAR: API KEY ---
with st.sidebar:
    st.title("🔑 Authentication")
    api_key = st.text_input("Enter Gemini API Key", type="password")
    st.markdown("---")
    st.write("Built with Gemini 2.5 Flash")

# --- MAIN UI ---
st.title("📚 Shelfie: Your Digital Librarian")
st.write("Point your camera at a bookshelf and let AI do the cataloging.")

if not api_key:
    st.info("Please enter your API Key in the sidebar to start.")
else:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.5-flash')

    col1, col2 = st.columns([1, 1])

    with col1:
        img_file = st.camera_input("Scan Shelf")
        # Fallback for laptops without good cameras
        uploaded_file = st.file_uploader("Or upload a photo", type=['jpg', 'jpeg', 'png'])

    input_img = img_file if img_file else uploaded_file

    if input_img:
        img = Image.open(input_img)
        
        with col2:
            st.subheader("Results")
            if st.button("Analyze Shelf"):
                with st.spinner('Reading book spines...'):
                    # The "Librarian" Prompt
                    prompt = """
                    Analyze this image of a bookshelf. 
                    1. List every book title and author visible.
                    2. Categorize them by genre.
                    3. Format the result as a Markdown table.
                    4. Add a final section titled 'AI Insights' describing the personality of the owner based on these books.
                    """
                    
                    try:
                        response = model.generate_content([prompt, img])
                        st.balloons()
                        st.markdown(response.text)
                        
                        # Store results in session state for the next feature
                        st.session_state['shelf_data'] = response.text
                    except Exception as e:
                        st.error(f"Error: {e}")


    if 'shelf_data' in st.session_state:
        st.divider()
        st.subheader("Talk to your Shelf")
        user_query = st.text_input("Ask a question (e.g., 'Which book is best for a flight?' or 'What should I buy next?')")
        
        if user_query:
            chat_prompt = f"Based on this library: {st.session_state['shelf_data']}, answer this: {user_query}"
            chat_res = model.generate_content(chat_prompt)