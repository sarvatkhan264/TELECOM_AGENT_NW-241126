from docx import Document


# ==========================================
# Load Word Document
# ==========================================

def load_word_document(file_path):

    document = Document(file_path)

    text = []

    for paragraph in document.paragraphs:
        

        if paragraph.text.strip():

            text.append(paragraph.text)

    return "\n".join(text)


# ==========================================
# Test
# ==========================================

if __name__ == "__main__":

    file_path = "documents/telecom_knowledge.docx"

    text = load_word_document(file_path)

    print("Document loaded successfully!")

    print("\nDocument Content:")
    print("=" * 60)

    print(text[:400])
    

           