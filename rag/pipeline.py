import os
import pickle
import numpy as np
import pdfplumber
import faiss
import tiktoken
from openai import OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
EMBED_MODEL = "text-embedding-3-small"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    enc = tiktoken.get_encoding("cl100k_base")
    tokens = enc.encode(text)
    chunks = []
    start = 0
    while start < len(tokens):
        end = min(start + chunk_size, len(tokens))
        chunk_tokens = tokens[start:end]
        chunks.append(enc.decode(chunk_tokens))
        start += chunk_size - overlap
    return chunks

def get_embeddings(texts):
    embeddings = []
    batch_size = 100
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        response = client.embeddings.create(model=EMBED_MODEL, input=batch)
        embeddings.extend([e.embedding for e in response.data])
    return np.array(embeddings, dtype="float32")

def build_vector_store(pdf_path, vector_store_dir):
    os.makedirs(vector_store_dir, exist_ok=True)
    text = extract_text_from_pdf(pdf_path)
    chunks = chunk_text(text)
    embeddings = get_embeddings(chunks)
    
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    
    faiss.write_index(index, os.path.join(vector_store_dir, "index.faiss"))
    with open(os.path.join(vector_store_dir, "chunks.pkl"), "wb") as f:
        pickle.dump(chunks, f)
    return len(chunks)

def load_vector_store(vector_store_dir):
    index = faiss.read_index(os.path.join(vector_store_dir, "index.faiss"))
    with open(os.path.join(vector_store_dir, "chunks.pkl"), "rb") as f:
        chunks = pickle.load(f)
    return index, chunks

def search_chunks(query, vector_store_dir, top_k=6):
    index, chunks = load_vector_store(vector_store_dir)
    query_emb = get_embeddings([query])
    distances, indices = index.search(query_emb, top_k)
    results = [chunks[i] for i in indices[0] if i < len(chunks)]
    return results

def generate_answer(query, context_chunks, mode="Easy Explain"):
    context = "\n\n---\n\n".join(context_chunks)
    
    mode_instructions = {
        "Easy Explain": "Explain in very simple, student-friendly language. Use analogies if helpful.",
        "Exam Style": "Give a structured, exam-ready answer with headings and key points.",
        "Short Explain": "Give a brief, concise explanation in 3-5 sentences.",
        "Detailed Explain": "Give a thorough, detailed explanation covering all aspects.",
    }
    
    system_prompt = f"""You are Learnix AI Tutor — an expert educational assistant.
Your job is to answer student questions STRICTLY based on the provided book content.
Mode: {mode}. {mode_instructions.get(mode, "")}

CRITICAL RULES:
- ONLY use the provided context. Do NOT use external knowledge.
- If the topic is NOT in the context, respond: "Relevant content not found in the selected book."
- Structure your response with: ## Topic, ### Simple Explanation, ### Key Points, ### Important Definitions, ### Example (if available), ### Summary
- Use markdown formatting, bullet points, and clear headings.
- Keep tone student-friendly and academic."""
    
    user_prompt = f"""Context from the book:
{context}

Student Question: {query}

Provide a well-structured answer based ONLY on the above context."""
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2,
        max_tokens=1500
    )
    return response.choices[0].message.content

def generate_notes(topic, context_chunks, notes_style="Detailed Notes"):
    context = "\n\n---\n\n".join(context_chunks)
    
    style_instructions = {
        "Short Notes": "Generate concise, bullet-point notes suitable for quick revision.",
        "Detailed Notes": "Generate comprehensive, detailed notes covering all aspects.",
        "Revision Notes": "Generate revision-focused notes with key points and mnemonics.",
        "Exam Notes": "Generate exam-oriented notes with likely exam questions and model answers.",
    }
    
    system_prompt = f"""You are Learnix Notes Generator — expert at creating academic notes.
Generate ONLY from the provided book context.
Style: {notes_style}. {style_instructions.get(notes_style, "")}

Format notes with:
# Title
## Introduction
## Main Concepts
## Important Definitions
## Key Points (bullet points)
## Important Terms
## Formulas (if applicable)
## Quick Revision Points
## Important Questions
## Summary

Use markdown. Be thorough and exam-ready."""
    
    user_prompt = f"""Book Context:
{context}

Topic/Chapter: {topic}

Generate well-structured {notes_style} based ONLY on the above content."""
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2,
        max_tokens=2000
    )
    return response.choices[0].message.content

def extract_questions_from_paper(pdf_path):
    text = extract_text_from_pdf(pdf_path)
    
    system_prompt = """You are an expert at extracting exam questions from question papers.
Extract ALL questions from the text. Return ONLY a JSON array like:
[{"number": "Q1", "text": "question text", "marks": 5}, ...]
If marks aren't mentioned, estimate based on question complexity (1/2/3/5/8/10).
No preamble, just the JSON array."""
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Question Paper:\n{text[:8000]}"}
        ],
        temperature=0.1,
        max_tokens=2000
    )
    import json, re
    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"```json|```", "", raw).strip()
    try:
        return json.loads(raw)
    except:
        return []

def solve_question(question_text, marks, context_chunks):
    context = "\n\n---\n\n".join(context_chunks)
    
    mark_instructions = {
        1: "Answer in 1-2 sentences only.",
        2: "Answer in 3-4 sentences.",
        3: "Answer in 5-6 sentences with a key point.",
        5: "Write a structured medium-length answer (150-200 words) with key points.",
        8: "Write a detailed answer (250-350 words) with headings, points, examples.",
        10: "Write a comprehensive answer (400-500 words) with full detail, examples, diagrams description.",
    }
    
    closest_mark = min([1,2,3,5,8,10], key=lambda x: abs(x - marks))
    instruction = mark_instructions.get(closest_mark, "Answer appropriately based on the marks.")
    
    system_prompt = f"""You are an exam answer writer. Generate answers ONLY from the provided book context.
This question is worth {marks} marks. {instruction}
Use proper academic language. Format: clear paragraphs or bullet points as appropriate.
If answer not found in context, write: "Answer based on general knowledge: [brief answer]" """
    
    user_prompt = f"""Book Context:
{context}

Question ({marks} marks): {question_text}

Write a {marks}-mark answer."""
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.2,
        max_tokens=800
    )
    return response.choices[0].message.content
