import os
import os.path
import pickle
import zipfile

import fitz  # PyMuPDF
from chromadb import PersistentClient
from chromadb.utils import embedding_functions
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from openai import OpenAI
from PIL import Image
from sentence_transformers import SentenceTransformer

# --- 1. PDF Analysis and Image Extraction ---


def extract_pdf_content(pdf_path, output_dir):
    doc = fitz.open(pdf_path)
    image_metadata = []

    for page_num in range(doc.page_count):
        page = doc[page_num]
        text = page.get_text()
        images = page.get_images(full=True)

        for img_index, img in enumerate(images):
            base_image = doc.extract_image(img[0])
            image_bytes = base_image["image"]
            image_ext = base_image["ext"]
            image_file_path = os.path.join(
                output_dir, f"page_{page_num}_img_{img_index}.{image_ext}"
            )
            with open(image_file_path, "wb") as f:
                f.write(image_bytes)
            image_metadata.append(
                {"page": page_num, "text_context": text, "image_path": image_file_path}
            )
    return image_metadata


def zip_images(output_dir, zip_file_path):
    with zipfile.ZipFile(zip_file_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(output_dir):
            for file in files:
                zipf.write(os.path.join(root, file), arcname=file)


# --- 2. Google Drive Upload ---
def upload_to_drive(zip_file_path, share_link=False):

    SCOPES = ["https://www.googleapis.com/auth/drive"]

    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = google_auth_httplib2.flow.InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())
    try:
        service = build("drive", "v3", credentials=creds)
        file_metadata = {"name": os.path.basename(zip_file_path)}
        media = MediaFileUpload(zip_file_path, mimetype="application/zip")
        file = (
            service.files()
            .create(body=file_metadata, media_body=media, fields="id")
            .execute()
        )
        print(f'File ID: {file.get("id")}')
        if share_link:
            user_permission = {
                "type": "anyone",
                "role": "reader",
            }
            service.permissions().create(
                fileId=file.get("id"), body=user_permission
            ).execute()
            link = (
                service.files()
                .get(fileId=file.get("id"), fields="webViewLink")
                .execute()
            )
            print(f'Shareable link : {link["webViewLink"]}')
            return link["webViewLink"]
    except Exception as e:
        print(f"An error occurred: {e}")
    return None


# --- 3. RAG System ---
def create_embeddings_and_index(text_chunks, vector_db_path):
    # Embedding model
    embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

    # Chroma db init
    client = PersistentClient(path=vector_db_path)
    sentence_transformer_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    collection = client.get_or_create_collection(
        name="pdf_data", embedding_function=sentence_transformer_ef
    )
    ids = [str(i) for i in range(len(text_chunks))]
    collection.add(documents=text_chunks, ids=ids)


def query_and_generate(query, vector_db_path, openai_api_key, top_k=5):
    # Embedding
    embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    query_embedding = embedding_model.encode(query).tolist()

    # Chroma database client
    client = PersistentClient(path=vector_db_path)
    collection = client.get_collection(name="pdf_data")
    results = collection.query(query_embeddings=[query_embedding], n_results=top_k)
    context = "\n\n".join(results["documents"][0])

    # Generate
    client = OpenAI(api_key=openai_api_key)
    prompt = f"""
        Given the following context:
        {context}
        Answer the following question, or generate key takeaways based on the context:
        {query}
    """
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful AI assistant that can summarize text.",
            },
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content


# --- Main function ---
if __name__ == "__main__":
    pdf_path = "your_pdf.pdf"
    output_dir = "extracted_data"
    zip_file_path = os.path.join(output_dir, "images.zip")
    vector_db_path = "chroma_db"
    os.makedirs(output_dir, exist_ok=True)

    # 1. Extract PDF content
    image_metadata = extract_pdf_content(pdf_path, output_dir)
    print("Images Extracted successfully")

    # 2. Zip extracted images
    zip_images(output_dir, zip_file_path)
    print("Images are zipped")

    # 3. Upload to Google Drive
    share_link = upload_to_drive(zip_file_path, share_link=True)
    print("Uploaded zip to Google Drive")
    if share_link:
        print(f"Google drive shareable link: {share_link}")

    # Extract text for RAG
    doc = fitz.open(pdf_path)
    full_text = ""
    for page_num in range(doc.page_count):
        page = doc[page_num]
        text = page.get_text()
        full_text += text

    text_chunks = [sentence for sentence in full_text.split(". ") if sentence]

    # 4. Create embeddings and store in vector db
    create_embeddings_and_index(text_chunks, vector_db_path)
    print("Embeddings are created and saved to the vector db")

    # 5. Query
    user_query = "Summarize the key takeaways from this PDF"

    # Replace with your actual API key
    openai_api_key = "YOUR_OPENAI_API_KEY"

    if not openai_api_key:
        print("Please set up your openai_api_key before using the app.")
    else:
        response = query_and_generate(user_query, vector_db_path, openai_api_key)
        print("Generated Summary:\n", response)
