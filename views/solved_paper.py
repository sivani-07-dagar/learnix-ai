import streamlit as st
import os
import json
import tempfile
from auth import get_user_books
from rag import search_chunks, solve_question, extract_questions_from_paper
from utils import inject_css, section_header, text_to_pdf_bytes

def show_solved_paper():
    inject_css()
    user = st.session_state.user

    # ✅ FIX: Initialize all session state variables at the start
    if 'extracted_questions' not in st.session_state:
        st.session_state.extracted_questions = None
    if 'solved_paper' not in st.session_state:
        st.session_state.solved_paper = None
    if 'paper_book' not in st.session_state:
        st.session_state.paper_book = None
    if 'paper_book_data' not in st.session_state:
        st.session_state.paper_book_data = None

    section_header("Solved Paper", "Upload question papers and get answers from your books", "📄")
    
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
    
    # Step 1: Upload & Select
    st.markdown("""
    <div style="background:linear-gradient(145deg,#FDF9F2,#0F1629);border:1px solid rgba(247,79,123,0.2);
        border-radius:18px;padding:1.5rem;margin-bottom:1.5rem;">
    <h4 style="color:#2C1A0E;font-family:'Sora',sans-serif;margin:0 0 1rem;font-size:1rem;">
        Step 1: Upload Question Paper & Select Book
    </h4>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        paper_file = st.file_uploader("📄 Upload Question Paper (PDF)", type=["pdf"], key="paper_upload")
    with col2:
        book_names = [b['book_name'] for b in books]
        selected_book_name = st.selectbox("📚 Select Study Book", book_names, key="paper_book_select")
    
    selected_book = next((b for b in books if b['book_name'] == selected_book_name), None)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Step 2: Extract Questions
    if paper_file and st.button("🔍 Extract Questions from Paper", use_container_width=True):
        with st.spinner("📄 Reading question paper..."):
            tmp_dir = tempfile.gettempdir()
            tmp_path = os.path.join(tmp_dir, f"paper_{user['id']}.pdf")
            with open(tmp_path, "wb") as f:
                f.write(paper_file.read())
        
        with st.spinner("🤖 Extracting questions..."):
            try:
                questions = extract_questions_from_paper(tmp_path)
                st.session_state.extracted_questions = questions
                st.session_state.paper_book = selected_book_name
                st.session_state.paper_book_data = selected_book
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except Exception as e:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
                st.error(f"❌ Error extracting questions: {str(e)}")
    
    # Step 3: Preview & Solve
    if st.session_state.extracted_questions:
        questions = st.session_state.extracted_questions
        
        st.markdown(f"""
        <div style="background:rgba(79,142,247,0.08);border:1px solid rgba(79,142,247,0.25);
            border-radius:16px;padding:1.2rem 1.5rem;margin-bottom:1.5rem;">
            <h4 style="color:#4F8EF7;margin:0 0 0.3rem;font-family:'Sora',sans-serif;">
                ✅ {len(questions)} Questions Extracted
            </h4>
            <p style="color:#7A5C42;margin:0;font-size:0.85rem;">
                Review the questions below, then click "Solve Paper" to generate answers.
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Preview questions
        with st.expander("👁️ Preview Extracted Questions", expanded=True):
            for i, q in enumerate(questions[:5]):
                st.markdown(f"""
                <div style="background:#FDF9F2;border:1px solid rgba(79,142,247,0.15);border-radius:12px;
                    padding:1rem;margin-bottom:0.7rem;">
                    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:1rem;">
                        <div style="flex:1;">
                            <span style="color:#4F8EF7;font-weight:700;font-family:'Sora',sans-serif;font-size:0.85rem;">
                                {q.get('number', f'Q{i+1}')}
                            </span>
                            <p style="color:#2C1A0E;margin:0.3rem 0 0;font-size:0.9rem;line-height:1.5;">
                                {q.get('text', '')[:200]}{'...' if len(q.get('text',''))>200 else ''}
                            </p>
                        </div>
                        <span style="background:rgba(255,184,48,0.15);color:#FFB830;
                            border:1px solid #FFB83040;border-radius:20px;padding:3px 10px;
                            font-size:0.75rem;font-weight:600;white-space:nowrap;flex-shrink:0;">
                            {q.get('marks', '?')} marks
                        </span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            if len(questions) > 5:
                st.markdown(f"<p style='color:#7A5C42;font-size:0.85rem;'>...and {len(questions)-5} more questions</p>", unsafe_allow_html=True)
        
        # Solve button
        if st.button("⚡ Solve Complete Paper", use_container_width=True):
            # ✅ FIX: Safe access with fallback to currently selected book
            sel_book = st.session_state.paper_book_data or selected_book
            
            if not sel_book:
                st.error("❌ No book selected. Please select a book and extract questions again.")
                return

            solved = []
            progress = st.progress(0)
            status = st.empty()
            
            for idx, q in enumerate(questions):
                status.markdown(f"<p style='color:#7A5C42;'>🔍 Solving Q{idx+1}/{len(questions)}...</p>", unsafe_allow_html=True)
                try:
                    chunks = search_chunks(q.get('text',''), sel_book['vector_path'], top_k=5)
                    marks = q.get('marks', 5)
                    answer = solve_question(q.get('text',''), marks, chunks)
                    solved.append({**q, 'answer': answer})
                except Exception as e:
                    solved.append({**q, 'answer': f"Error generating answer: {str(e)}"})
                
                progress.progress((idx + 1) / len(questions))
            
            st.session_state.solved_paper = solved
            status.empty()
            progress.empty()
            st.success(f"✅ All {len(solved)} questions solved!")
    
    # Display solved paper
    if st.session_state.solved_paper:
        solved = st.session_state.solved_paper
        
        st.markdown(f"""
        <div style="margin:1.5rem 0 1rem;">
            <h3 style="color:#2C1A0E;font-family:'Sora',sans-serif;font-size:1.3rem;font-weight:700;">
                📋 Solved Paper — {st.session_state.paper_book or 'Your Book'}
            </h3>
        </div>
        """, unsafe_allow_html=True)
        
        for i, item in enumerate(solved):
            marks = item.get('marks', '?')
            colors = {"1":"#00C9A7","2":"#4F8EF7","3":"#7C5CFC","5":"#FFB830","8":"#F74F7B","10":"#FF6B35"}
            color = colors.get(str(marks), "#4F8EF7")
            
            st.markdown(f"""
            <div style="background:linear-gradient(145deg,#0D1829,#0A1020);
                border:1px solid rgba(79,142,247,0.15);border-radius:16px;
                padding:1.5rem;margin-bottom:1.2rem;">
                <div style="display:flex;justify-content:space-between;align-items:flex-start;
                    gap:1rem;margin-bottom:1rem;flex-wrap:wrap;">
                    <div style="flex:1;">
                        <span style="color:#4F8EF7;font-family:'Sora',sans-serif;
                            font-weight:700;font-size:0.85rem;">
                            {item.get('number', f'Q{i+1}')}
                        </span>
                        <p style="color:#C8D4F0;margin:0.4rem 0 0;font-size:0.95rem;line-height:1.5;">
                            {item.get('text','N/A')}
                        </p>
                    </div>
                    <span style="background:{color}20;color:{color};
                        border:1px solid {color}40;border-radius:20px;
                        padding:4px 12px;font-size:0.8rem;font-weight:700;white-space:nowrap;flex-shrink:0;">
                        [{marks} Marks]
                    </span>
                </div>
                <div style="background:rgba(79,142,247,0.05);border-radius:10px;
                    border-left:3px solid {color};padding:1rem;">
                    <p style="color:#4F8EF7;font-size:0.75rem;font-weight:700;
                        margin:0 0 0.5rem;font-family:'Sora',sans-serif;">ANSWER</p>
                    <div style="color:#C8D4F0;font-size:0.9rem;line-height:1.7;white-space:pre-wrap;">{item.get('answer','')}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Downloads
        st.markdown("#### 💾 Download Solved Paper")
        
        full_text = f"LEARNIX — SOLVED PAPER\nBook: {st.session_state.paper_book or ''}\n{'='*60}\n\n"
        for i, item in enumerate(solved):
            full_text += f"{item.get('number', f'Q{i+1}')} [{item.get('marks','?')} Marks]\n"
            full_text += f"Q: {item.get('text','')}\n\n"
            full_text += f"Answer:\n{item.get('answer','')}\n\n"
            full_text += "-"*50 + "\n\n"
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.download_button(
                "📄 Download TXT",
                data=full_text.encode("utf-8"),
                file_name="Learnix_Solved_Paper.txt",
                mime="text/plain",
                use_container_width=True
            )
        with col2:
            pdf_bytes = text_to_pdf_bytes(full_text, "Learnix — Solved Paper")
            st.download_button(
                "📑 Download PDF",
                data=pdf_bytes,
                file_name="Learnix_Solved_Paper.pdf",
                mime="application/pdf",
                use_container_width=True
            )
        with col3:
            if st.button("🔄 Solve New Paper", use_container_width=True):
                for key in ['solved_paper', 'extracted_questions', 'paper_book', 'paper_book_data']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()