import chromadb
from chromadb.utils import embedding_functions
import pandas as pd

CSV_PATH = "mbs_jobs.csv"

def build_chroma():
    df = pd.read_csv(CSV_PATH)

    # إنشاء ChromaDB محلية وتخزينها في مجلد دائم
    chroma_client = chromadb.PersistentClient(path="chroma_db")

    # إنشاء collection (لو مش موجودة)
    if "mbs_jobs" in [c.name for c in chroma_client.list_collections()]:
        chroma_client.delete_collection("mbs_jobs")
    collection = chroma_client.create_collection(name="mbs_jobs")

    # إعداد embedding model
    embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )

    # إضافة البيانات للـ collection
    for i, row in df.iterrows():
        collection.add(
            ids=[str(i)],
            documents=[row["details"]],
            metadatas=[{"title": row["title"], "url": row["url"], "date": row.get("date", "N/A")}],
            embeddings=embedding_func([row["details"]])
        )

    print(f"✅ Added {len(df)} job postings to Chroma database!")

if __name__ == "__main__":
    build_chroma()
