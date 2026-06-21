import streamlit as st
import os
import shutil
from auth import add_book, get_user_books, delete_book
from rag import build_vector_store
from utils import inject_css, section_header

UPLOADS_DIR = os.path.join(os.path.dirname(__file__), "..", "uploads")
VECTORS_DIR = os.path.join(os.path.dirname(__file__), "..", "vectors")

def show_home():
    inject_css()
    user = st.session_state.user
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, rgba(79,142,247,0.1), rgba(124,92,252,0.08));
        border: 1px solid rgba(79,142,247,0.2);
        border-radius: 20px;
        padding: 1.8rem 2rem;
        margin-bottom: 2rem;
        display: flex;
        align-items: center;
        gap: 1.2rem;
    ">
        <div style="
            width:55px;height:55px;
            background:#ede2ca;
            border-radius:16px;
            display:flex;align-items:center;justify-content:center;
            font-size:1.6rem;flex-shrink:0;
        ">👋</div>
        <div>
            <h3 style="margin:0;color:#2C1A0E;font-family:'Sora',sans-serif;font-size:1.3rem;font-weight:700;">
                Welcome back, {user['name']}!
            </h3>
            <p style="margin:0;color:#7A5C42;font-size:0.9rem;">
                Your personal AI study companion is ready. Upload a book to get started.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    section_header("My Book Library", "Upload your PDFs and let AI learn from them", "📚")
    
    # Upload Section
    with st.expander("➕ Upload New Book", expanded=False):
        st.markdown('<div style="padding:0.5rem 0; ">', unsafe_allow_html=True)
        uploaded_file = st.file_uploader(
            "Choose a PDF file", type=["pdf"],
            help="Upload your textbook, notes, or any study material as PDF"
        )
        book_name = st.text_input("Book Name", placeholder="e.g., Class 12 Physics NCERT")
        
        if st.button("📤 Upload & Process Book", use_container_width=True):
            if uploaded_file and book_name:
                with st.spinner("🔄 Processing your book... This may take a moment."):
                    try:
                        os.makedirs(UPLOADS_DIR, exist_ok=True)
                        os.makedirs(VECTORS_DIR, exist_ok=True)
                        
                        safe_name = "".join(c for c in book_name if c.isalnum() or c in " _-").strip()
                        user_upload_dir = os.path.join(UPLOADS_DIR, str(user['id']))
                        os.makedirs(user_upload_dir, exist_ok=True)
                        
                        pdf_filename = f"{safe_name.replace(' ','_')}_{uploaded_file.name}"
                        pdf_path = os.path.join(user_upload_dir, pdf_filename)
                        with open(pdf_path, "wb") as f:
                            f.write(uploaded_file.read())
                        
                        vector_dir = os.path.join(VECTORS_DIR, str(user['id']), safe_name.replace(' ', '_'))
                        num_chunks = build_vector_store(pdf_path, vector_dir)
                        
                        add_book(user['id'], book_name, pdf_path, vector_dir)
                        
                        st.success(f"✅ **{book_name}** uploaded! Indexed {num_chunks} chunks.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error processing book: {str(e)}")
            else:
                st.warning("Please choose a file and enter a book name.")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Books Grid
    books = get_user_books(user['id'])
    
    if not books:
        st.markdown("""
        <div style="
            text-align:center;
            padding:4rem 2rem;
               background: linear-gradient(145deg, rgb(235 149 0 / 65%), rgb(255 191 17 / 33%));
            border:2px dashed rgba(79,142,247,0.2);
            border-radius:20px;
            margin-top:1rem;
        ">
            <div style="font-size:4rem;margin-bottom:1rem;">📚</div>
            <h3 style="color:#7A5C42;font-family:'Sora',sans-serif;font-weight:600;">No books yet</h3>
            <p style="color:#4A5578;font-size:0.9rem;">Upload your first PDF book to get started with AI learning</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="margin-bottom:1rem;">
            <span style="color:#7A5C42;font-size:0.9rem;">
                📖 {len(books)} book{'s' if len(books) != 1 else ''} in your library
            </span>
        </div>
        """, unsafe_allow_html=True)
        
        cols = st.columns(3)
        for i, book in enumerate(books):
            col = cols[i % 3]
            with col:
                colors = ["#4F8EF7", "#7C5CFC", "#00C9A7", "#FFB830", "#F74F7B"]
                color = colors[i % len(colors)]
                emoji_list = ["📘", "📗", "📕", "📙", "📓", "📔"]
                emoji = emoji_list[i % len(emoji_list)]
                
                uploaded_date = book.get('uploaded_at', '')[:10] if book.get('uploaded_at') else 'Recently'
                
                st.markdown(f"""
                <div style="
                    background: linear-gradient(145deg, #FDF9F2, #F0E6D0);
                    border: 1px solid {color}30;
                    border-top: 3px solid {color};
                    border-radius: 16px;
                    padding: 1.4rem;
                    margin-bottom: 1rem;
                    transition: all 0.3s;
                    min-height: 180px;
                ">
                    <div style="
                        width:50px;height:60px;
                        background:linear-gradient(135deg,{color}30,{color}15);
                        border-radius:10px;
                        display:flex;align-items:center;justify-content:center;
                        font-size:1.8rem;margin-bottom:1rem;
                    ">{emoji}</div>
                    <h4 style="
                        margin:0 0 0.3rem;
                        color:#2C1A0E;
                        font-family:'Sora',sans-serif;
                        font-size:0.9rem;
                        font-weight:700;
                        line-height:1.3;
                    ">{book['book_name']}</h4>
                    <p style="margin:0 0 0.8rem;color:#7A5C42;font-size:0.75rem;">
                        📅 {uploaded_date}
                    </p>
                    <div style="display:flex;gap:0.4rem;flex-wrap:wrap;">
                        <span style="background:{color}20;color:{color};border-radius:20px;padding:2px 10px;font-size:0.7rem;font-weight:600;">Indexed ✓</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"🗑️ Delete", key=f"del_{book['id']}", use_container_width=True):
                    deleted = delete_book(book['id'], user['id'])
                    if deleted:
                        try:
                            if os.path.exists(deleted['file_path']):
                                os.remove(deleted['file_path'])
                            if os.path.exists(deleted['vector_path']):
                                shutil.rmtree(deleted['vector_path'])
                        except:
                            pass
                        st.success("Book deleted.")
                        st.rerun()
    
    # Stats row
    if books:
        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("📚 Total Books", len(books))
        with c2:
            st.metric("🤖 AI Ready", "Yes ✓")
        with c3:
            st.metric("🔍 RAG Status", "Active")
