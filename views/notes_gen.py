import streamlit as st
import io
from auth import get_user_books
from rag import search_chunks, generate_notes
from utils import inject_css, section_header, text_to_pdf_bytes

def show_notes():
    inject_css()

    # ✅ Safe session state init
    if "notes_style" not in st.session_state:
        st.session_state.notes_style = "Detailed Notes"
    if "generated_notes" not in st.session_state:
        st.session_state.generated_notes = ""

    user = st.session_state.user
    
    section_header("Notes Generator", "Create structured, exam-ready notes from your books", "📝")
    
    books = get_user_books(user['id'])
    
    if not books:
        st.markdown("""
        <div style="text-align:center;padding:3rem;background:linear-gradient(145deg,#FDF9F2,#0F1629);
            border:2px dashed rgba(79,142,247,0.2);border-radius:20px;">
            <div style="font-size:3rem;margin-bottom:1rem;">📚</div>
            <h3 style="color:#7A5C42;font-family:'Sora',sans-serif;">No books found</h3>
            <p style="color:#4A5578;">Please upload a book from the Home page first.</p>
        </div>""", unsafe_allow_html=True)
        return
    
    st.markdown("""
    <div style="background:linear-gradient(145deg,#FDF9F2,#0F1629);border:1px solid rgba(79,142,247,0.2);
        border-radius:18px;padding:1.5rem;margin-bottom:1.5rem;">
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])

    with col1:
        book_names = [b['book_name'] for b in books]
        selected_book_name = st.selectbox("📚 Select Book", book_names, key="notes_book")

    with col2:
        # ✅ Bind directly with session_state
        notes_style = st.selectbox(
            "📋 Notes Style",
            ["Detailed Notes", "Short Notes", "Revision Notes", "Exam Notes"],
            key="notes_style"
        )
    
    selected_book = next((b for b in books if b['book_name'] == selected_book_name), None)
    
    # ✅ Topic input (NO manual overwrite later)
    topic = st.text_input(
        "Chapter / Topic Name",
        placeholder="e.g., Photosynthesis / Chapter 2: Chemical Bonding / Mughal Empire",
        key="notes_topic"
    )
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # ✅ BUTTON LOGIC (FIXED)
    if st.button("✨ Generate Notes", use_container_width=True):
        if topic and selected_book:
            with st.spinner("🔍 Finding relevant content..."):
                try:
                    chunks = search_chunks(topic, selected_book['vector_path'], top_k=8)
                    
                    if not chunks:
                        st.warning("❌ Topic not found in the selected book.")
                        return
                    
                    with st.spinner("📝 Generating your notes..."):
                        notes = generate_notes(topic, chunks, notes_style)
                    
                    # ✅ Only store output (NOT widget keys)
                    st.session_state.generated_notes = notes

                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        else:
            st.warning("Please select a book and enter a topic.")
    
    # ✅ DISPLAY NOTES
    if st.session_state.generated_notes:
        st.markdown(f"""
        <div style="
            background:linear-gradient(145deg,#0D1829,#0A1020);
            border:1px solid rgba(0,201,167,0.25);
            border-left:4px solid #00C9A7;
            border-radius:18px;padding:2rem;margin-top:1.5rem;
        ">
        <div style="display:flex;align-items:center;gap:1rem;margin-bottom:1.5rem;flex-wrap:wrap;">
            <div style="
                background:linear-gradient(135deg,#00C9A7,#4F8EF7);
                border-radius:12px;padding:0.4rem 1rem;
                font-family:'Sora',sans-serif;font-size:0.8rem;font-weight:700;color:white;
            ">📝 AI Generated Notes</div>
            <span style="background:rgba(79,142,247,0.1);color:#4F8EF7;
                border:1px solid #4F8EF730;border-radius:20px;padding:0.3rem 0.9rem;font-size:0.75rem;">
                {st.session_state.notes_style}
            </span>
            <span style="color:#7A5C42;font-size:0.8rem;">
                📚 {st.session_state.notes_book} · 📖 {st.session_state.notes_topic}
            </span>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(st.session_state.generated_notes)
        st.markdown("</div>", unsafe_allow_html=True)
        
        # ✅ DOWNLOAD OPTIONS
        st.markdown("#### 💾 Download Notes")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            txt_bytes = st.session_state.generated_notes.encode("utf-8")
            st.download_button(
                "📄 Download TXT",
                data=txt_bytes,
                file_name=f"Learnix_Notes_{st.session_state.notes_topic[:20]}.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        with col2:
            pdf_bytes = text_to_pdf_bytes(
                st.session_state.generated_notes,
                f"Notes: {st.session_state.notes_topic}"
            )
            st.download_button(
                "📑 Download PDF",
                data=pdf_bytes,
                file_name=f"Learnix_Notes_{st.session_state.notes_topic[:20]}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        
        with col3:
            if st.button("🔄 Generate New", use_container_width=True):
                st.session_state.generated_notes = ""
                st.rerun()