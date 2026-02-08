import pypdf

def load_file_content(uploaded_file):
    """Extracts text from uploaded PDF or TXT files."""
    text = ""
    if uploaded_file.name.endswith(".pdf"):
        reader = pypdf.PdfReader(uploaded_file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    else:
        # Assume text file
        text = uploaded_file.read().decode("utf-8")
    return text