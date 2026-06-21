import streamlit as st
from auth import get_user_books
from rag import search_chunks, generate_answer
from utils import inject_css, section_header

def show_ai_tutor():
    inject_css()
    user = st.session_state.user
    
    section_header("AI Tutor", "Ask anything from your books — get smart, exam-ready answers", "🤖")
    
    books = get_user_books(user['id'])
    
    if not books:
        st.markdown("""
        <div style="
            text-align:center;padding:3rem;
            # background:linear-gradient(145deg,#FDF9F2,#0F1629);
                background: linear-gradient(145deg, rgb(235 149 0 / 65%), rgb(255 191 17 / 33%));
            border:2px dashed rgba(79,142,247,0.2);border-radius:20px;
        ">
            <div style="font-size:3rem;margin-bottom:1rem;">📚</div>
            <h3 style="color:#7A5C42;font-family:'Sora',sans-serif;">No books found</h3>
            <p style="color:#4A5578;">Please upload a book from the Home page first.</p>
        </div>
        """, unsafe_allow_html=True)
        return
    
    # Config Panel
    with st.container():
        st.markdown("""
        <div style="
            background:linear-gradient(145deg,#FDF9F2,#0F1629);
            border:1px solid rgba(79,142,247,0.2);
            border-radius:18px;padding:1.5rem;margin-bottom:1.5rem;
        ">
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([2, 1])
        with col1:
            book_names = [b['book_name'] for b in books]
            selected_book_name = st.selectbox("📚 Select Book", book_names)
        with col2:
            mode = st.selectbox("🎯 Explain Mode", ["Easy Explain", "Exam Style", "Short Explain", "Detailed Explain"])
        
        selected_book = next((b for b in books if b['book_name'] == selected_book_name), None)
        st.markdown("</div>", unsafe_allow_html=True)
    
    # Question Input
    st.markdown("""
    <div style="
        background:linear-gradient(145deg,#FDF9F2,#0F1629);
        border:1px solid rgba(79,142,247,0.15);
        border-radius:18px;padding:1.5rem;margin-bottom:1.5rem;
    ">
    <h4 style="color:#2C1A0E;font-family:'Sora',sans-serif;margin:0 0 1rem;font-size:1rem;">
        💬 What would you like to learn?
    </h4>
    """, unsafe_allow_html=True)
    
    question = st.text_area(
        "Your Question",
        placeholder="e.g., Explain Photosynthesis\ne.g., What is Newton's First Law?\ne.g., Describe the French Revolution",
        height=100,
        label_visibility="collapsed"
    )
    
    if st.button("🚀 Ask AI Tutor", use_container_width=True):
        if question and selected_book:
            with st.spinner("🔍 Searching your book..."):
                try:
                    chunks = search_chunks(question, selected_book['vector_path'])
                    
                    if not chunks:
                        st.warning("❌ Relevant content not found in the selected book.")
                        return
                    
                    with st.spinner("🤖 Generating explanation..."):
                        answer = generate_answer(question, chunks, mode)
                    
                    st.session_state.tutor_answer = answer
                    st.session_state.tutor_question = question
                    st.session_state.tutor_book = selected_book_name
                    st.session_state.tutor_mode = mode
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        else:
            st.warning("Please enter a question.")
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Answer Display
    if hasattr(st.session_state, 'tutor_answer') and st.session_state.tutor_answer:
        st.markdown(f"""
        <div style="
            background:linear-gradient(145deg,#0D1829,#0A1020);
            border:1px solid rgba(79,142,247,0.25);
            border-left:4px solid #4F8EF7;
            border-radius:18px;padding:2rem;margin-top:1rem;
        ">
        <div style="display:flex;align-items:center;gap:1rem;margin-bottom:1.5rem;flex-wrap:wrap;">
            <div style="
                background:linear-gradient(135deg,#4F8EF7,#7C5CFC);
                border-radius:12px;padding:0.4rem 1rem;
                font-family:'Sora',sans-serif;font-size:0.8rem;font-weight:700;color:white;
            ">🤖 AI Tutor Response</div>
            <div style="
                background:rgba(0,201,167,0.15);color:#00C9A7;
                border:1px solid #00C9A730;border-radius:20px;padding:0.3rem 0.9rem;
                font-size:0.75rem;font-weight:600;
            ">{st.session_state.tutor_mode}</div>
            <div style="
                background:rgba(255,184,48,0.1);color:#FFB830;
                border:1px solid #FFB83030;border-radius:20px;padding:0.3rem 0.9rem;
                font-size:0.75rem;
            ">📚 {st.session_state.tutor_book}</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(st.session_state.tutor_answer)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Copy button
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📋 Copy Answer", use_container_width=True):
                st.code(st.session_state.tutor_answer)
        with col2:
            if st.button("🔄 Ask New Question", use_container_width=True):
                del st.session_state.tutor_answer
                st.rerun()
    
    # Tips
    with st.expander("💡 Tips for better answers"):
        st.markdown("""
        <div style="color:#7A5C42;font-size:0.9rem;line-height:1.8;">
        • Be specific: "Explain mitosis in cell division" vs "explain biology"<br>
        • Use chapter names: "Explain Chapter 3: Chemical Bonding"<br>
        • Ask exam-style: "Define Newton's Second Law with example"<br>
        • Try different modes: Easy Explain for understanding, Exam Style before exams
        </div>
        """, unsafe_allow_html=True)
