import streamlit as st
import os
import pdfplumber
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import fitz  # PyMuPDF

# Page configuration
st.set_page_config(page_title="Resume Analyzer", page_icon="📄", layout="wide")

st.title("📄 Resume Analyzer")
st.write("Enter a job description and upload resumes to find the best matching ones.")

# Job description input
job_desc = st.text_area(
    "Enter Job Description",
    placeholder="Example: Looking for Web Developer with skills in HTML, CSS, JavaScript, React...",
    height=150
)

# File uploader for resumes
uploaded_files = st.file_uploader(
    "Browse and select resume files (PDF only)",
    type=["pdf"],
    accept_multiple_files=True
)

# Function to clean and preprocess text
def preprocess_text(text):
    text = text.lower()
    text = ''.join(c if c.isalnum() or c.isspace() else ' ' for c in text)
    words = text.split()
    return ' '.join(words)

# Function to extract text from PDF bytes
def extract_text_from_pdf(file_bytes, filename=""):
    text = ""
    try:
        # Try with pdfplumber first
        with pdfplumber.open(stream=file_bytes, filetype="pdf") as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text
    except Exception as e:
        # If pdfplumber fails, try with PyMuPDF
        try:
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text += page.get_text()
            doc.close()
        except Exception as e2:
            st.warning(f"Error extracting text from {filename}: {str(e2)}")
    
    return text

# Function to convert PDF to images
def pdf_to_images(file_bytes):
    images = []
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5))  # Higher quality
            img = pix.tobytes("png")
            images.append(img)
        doc.close()
    except Exception as e:
        pass
    return images

# Button
if st.button("Find Best Resumes", type="primary"):

    if job_desc == "":
        st.warning("Please enter job description.")
    elif not uploaded_files:
        st.warning("Please upload at least one resume file.")
    else:

        st.info(f"📁 Processing {len(uploaded_files)} uploaded resume files...")
        
        # Deduplicate by filename (and keep first occurrence)
        unique_files = {}
        for f in uploaded_files:
            if f.name not in unique_files:
                unique_files[f.name] = f
        if len(unique_files) < len(uploaded_files):
            st.warning(f"⚠️ Removed {len(uploaded_files) - len(unique_files)} duplicate filenames. Processing {len(unique_files)} unique files.")

        st.write("**Selected files:**", list(unique_files.keys()))

        resume_data = []
        progress_bar = st.progress(0)

        # Process uploaded files
        for idx, uploaded_file in enumerate(unique_files.values()):
            file_bytes = uploaded_file.read()
            if len(file_bytes) == 0:
                st.warning(f"⚠️ {uploaded_file.name} is empty or unreadable")
                continue

            text = extract_text_from_pdf(file_bytes, uploaded_file.name)

            if text.strip() == "":
                st.warning(f"⚠️ Could not extract text from {uploaded_file.name} - file might be scanned/image-based")
                continue

            resume_data.append((uploaded_file.name, text, file_bytes))
            progress_bar.progress((idx + 1) / len(unique_files))

        progress_bar.empty()

        st.success(f"✅ Successfully processed {len(resume_data)} valid resumes out of {len(unique_files)} unique files.")

        if len(resume_data) == 0:
            st.error("❌ No valid resumes found in uploaded files. Make sure PDFs contain extractable text (not scanned images).")
        else:

            resume_texts = [data[1] for data in resume_data]
            
            # Preprocess all texts
            processed_job_desc = preprocess_text(job_desc)
            processed_resumes = [preprocess_text(text) for text in resume_texts]

            # Add job description
            documents = processed_resumes + [processed_job_desc]

            # Convert text to TF-IDF vectors with improved parameters
            vectorizer = TfidfVectorizer(
                stop_words="english",
                max_features=500,
                min_df=1,
                max_df=0.95,
                ngram_range=(1, 2)  # Include bigrams for better matching
            )
            vectors = vectorizer.fit_transform(documents)

            # Calculate similarity
            similarity = cosine_similarity(vectors[-1], vectors[:-1])
            scores = similarity.flatten()
            
            # Normalize scores to 0-100 range (multiply by 100)
            scores = scores * 100

            # Combine data and scores
            results = list(zip(resume_data, scores))

            # Sort by best match
            results = sorted(results, key=lambda x: x[1], reverse=True)

            st.subheader("🏆 Top Matching Resumes")
            st.info(f"📊 Found {len(results)} resumes. Showing matches sorted by relevance.")

            for (file_name, _, file_bytes), score in results[:10]:
                st.markdown(f"### 📄 {file_name} → **{round(score,2)}% match**")
                
                # Display PDF as images
                images = pdf_to_images(file_bytes)
                if images:
                    cols = st.columns(2)
                    for idx, img_bytes in enumerate(images):
                        with cols[idx % 2]:
                            st.image(img_bytes, caption=f"Page {idx+1} - {file_name}", use_column_width=True)
                else:
                    st.warning(f"Could not display images for {file_name}")
                
                st.divider()
