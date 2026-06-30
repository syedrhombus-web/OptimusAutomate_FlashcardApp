import streamlit as st
import json
import os
from datetime import datetime
import random

# Page configuration
st.set_page_config(
    page_title="Flashcard Quiz App",
    page_icon="📚",
    layout="wide"
)
# Force dark text
st.markdown("""
    <style>
    body, .stApp, .stApp * {
        color: #000000 !important;
    }
    .stSidebar, .stSidebar * {
        color: #000000 !important;
        background-color: #f0f2f6 !important;
    }
    h1, h2, h3, p, label, span {
        color: #000000 !important;
    }
    .stButton button {
        color: #000000 !important;
        background-color: #e0e0e0 !important;
    }
    </style>
""", unsafe_allow_html=True)
# Custom CSS for better styling
st.markdown("""
    <style>
    .big-font {
        font-size: 20px !important;
        font-weight: bold;
    }
    .card-box {
        background-color: #f0f2f6;
        padding: 30px;
        border-radius: 15px;
        border: 2px solid #4CAF50;
        margin: 10px 0;
    }
    .answer-box {
        background-color: #d4edda;
        padding: 20px;
        border-radius: 10px;
        border: 2px solid #28a745;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# File to store flashcards
DATA_FILE = "flashcards.json"

# Load flashcards from file
def load_flashcards():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                return data if data else []
        except:
            return []
    return []

# Save flashcards to file
def save_flashcards(flashcards):
    with open(DATA_FILE, 'w') as f:
        json.dump(flashcards, f, indent=2)

# Initialize session state
if 'flashcards' not in st.session_state:
    st.session_state.flashcards = load_flashcards()
    
    # Add default flashcards if empty
    if len(st.session_state.flashcards) == 0:
        st.session_state.flashcards = [
            {
                "question": "What is Python?",
                "answer": "Python is a high-level, interpreted programming language.",
                "created": datetime.now().strftime("%Y-%m-%d %H:%M")
            },
            {
                "question": "What is Streamlit?",
                "answer": "Streamlit is a Python library for building web apps quickly.",
                "created": datetime.now().strftime("%Y-%m-%d %H:%M")
            },
            {
                "question": "What is a variable in Python?",
                "answer": "A variable is a container for storing data values.",
                "created": datetime.now().strftime("%Y-%m-%d %H:%M")
            },
            {
                "question": "What is a function?",
                "answer": "A function is a block of reusable code that performs a specific task.",
                "created": datetime.now().strftime("%Y-%m-%d %H:%M")
            },
            {
                "question": "What is a list?",
                "answer": "A list is a collection of items in a specific order.",
                "created": datetime.now().strftime("%Y-%m-%d %H:%M")
            }
        ]
        save_flashcards(st.session_state.flashcards)

if 'current_index' not in st.session_state:
    st.session_state.current_index = 0

if 'show_answer' not in st.session_state:
    st.session_state.show_answer = False

if 'edit_mode' not in st.session_state:
    st.session_state.edit_mode = False

if 'edit_index' not in st.session_state:
    st.session_state.edit_index = None

# Sidebar - Add New Flashcard
with st.sidebar:
    st.header("➕ Add New Flashcard")
    with st.form("add_flashcard_form"):
        new_question = st.text_area("Question:", placeholder="Enter your question here...")
        new_answer = st.text_area("Answer:", placeholder="Enter the answer here...")
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button("➕ Add Flashcard", use_container_width=True)
        with col2:
            clear = st.form_submit_button("🗑️ Clear All", use_container_width=True)
        
        if submitted and new_question and new_answer:
            st.session_state.flashcards.append({
                "question": new_question,
                "answer": new_answer,
                "created": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            save_flashcards(st.session_state.flashcards)
            st.success("✅ Flashcard added successfully!")
            st.rerun()
        
        if clear:
            if st.session_state.flashcards:
                st.session_state.flashcards = []
                save_flashcards(st.session_state.flashcards)
                st.session_state.current_index = 0
                st.warning("🗑️ All flashcards deleted!")
                st.rerun()
    
    st.divider()
    
    # Statistics
    st.header("📊 Statistics")
    total = len(st.session_state.flashcards)
    st.metric("Total Flashcards", total)
    if total > 0:
        st.progress(1.0, text=f"📚 {total} cards ready")
    
    # Manage Flashcards Section
    st.divider()
    st.header("📝 Manage Flashcards")
    
    # Edit existing flashcards
    if total > 0:
        card_options = [f"Card {i+1}: {card['question'][:30]}..." for i, card in enumerate(st.session_state.flashcards)]
        selected_card = st.selectbox("Select card to edit or delete:", card_options)
        selected_index = card_options.index(selected_card) if selected_card in card_options else 0
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("✏️ Edit", use_container_width=True):
                st.session_state.edit_mode = True
                st.session_state.edit_index = selected_index
        with col2:
            if st.button("🗑️ Delete", use_container_width=True):
                if selected_index < len(st.session_state.flashcards):
                    del st.session_state.flashcards[selected_index]
                    save_flashcards(st.session_state.flashcards)
                    if st.session_state.current_index >= len(st.session_state.flashcards):
                        st.session_state.current_index = max(0, len(st.session_state.flashcards) - 1)
                    st.rerun()
        
        # Edit mode
        if st.session_state.get('edit_mode', False) and st.session_state.edit_index == selected_index:
            with st.form("edit_flashcard_form"):
                edit_question = st.text_area("Edit Question:", value=st.session_state.flashcards[selected_index]['question'])
                edit_answer = st.text_area("Edit Answer:", value=st.session_state.flashcards[selected_index]['answer'])
                col1, col2 = st.columns(2)
                with col1:
                    if st.form_submit_button("💾 Save Changes", use_container_width=True):
                        st.session_state.flashcards[selected_index]['question'] = edit_question
                        st.session_state.flashcards[selected_index]['answer'] = edit_answer
                        save_flashcards(st.session_state.flashcards)
                        st.session_state.edit_mode = False
                        st.success("✅ Flashcard updated!")
                        st.rerun()
                with col2:
                    if st.form_submit_button("❌ Cancel", use_container_width=True):
                        st.session_state.edit_mode = False
                        st.rerun()

# Main content
st.title("📚 Flashcard Quiz App")

# Check if there are flashcards
if len(st.session_state.flashcards) == 0:
    st.info("👋 No flashcards yet! Add some using the sidebar.")
    st.stop()

# Ensure current_index is valid
if st.session_state.current_index >= len(st.session_state.flashcards):
    st.session_state.current_index = 0

# Get current flashcard
current_card = st.session_state.flashcards[st.session_state.current_index]

# Display card count
st.caption(f"Card {st.session_state.current_index + 1} of {len(st.session_state.flashcards)}")

# Display flashcard
st.markdown(f"""
<div class="card-box">
    <p class="big-font">❓ Question:</p>
    <h3>{current_card['question']}</h3>
</div>
""", unsafe_allow_html=True)

# Show Answer button
col1, col2, col3 = st.columns([1, 2, 1])
with col1:
    if st.button("💡 Show Answer", use_container_width=True):
        st.session_state.show_answer = not st.session_state.show_answer

if st.session_state.show_answer:
    st.markdown(f"""
    <div class="answer-box">
        <p class="big-font">✅ Answer:</p>
        <h3>{current_card['answer']}</h3>
        <p style="color: #666; font-size: 12px;">Added: {current_card.get('created', 'Unknown')}</p>
    </div>
    """, unsafe_allow_html=True)

# Navigation buttons
st.divider()
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    if st.button("⏮️ First", use_container_width=True):
        st.session_state.current_index = 0
        st.session_state.show_answer = False
        st.rerun()

with col2:
    if st.button("◀️ Previous", use_container_width=True):
        if st.session_state.current_index > 0:
            st.session_state.current_index -= 1
            st.session_state.show_answer = False
            st.rerun()

with col3:
    if st.button("▶️ Next", use_container_width=True):
        if st.session_state.current_index < len(st.session_state.flashcards) - 1:
            st.session_state.current_index += 1
            st.session_state.show_answer = False
            st.rerun()

with col4:
    if st.button("⏭️ Last", use_container_width=True):
        st.session_state.current_index = len(st.session_state.flashcards) - 1
        st.session_state.show_answer = False
        st.rerun()

with col5:
    if st.button("🎲 Random", use_container_width=True):
        st.session_state.current_index = random.randint(0, len(st.session_state.flashcards) - 1)
        st.session_state.show_answer = False
        st.rerun()

# Footer
st.divider()
st.caption(f"📅 Total cards: {len(st.session_state.flashcards)} | Created with ❤️ using Streamlit")