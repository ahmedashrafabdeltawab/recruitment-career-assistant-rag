import os
import streamlit as st
from openai import OpenAI
from PyPDF2 import PdfReader
from docx import Document
from langchain_community.vectorstores import Chroma as LangChroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
import re

# ============ CONFIG ============ #
st.set_page_config(page_title="MBS Career Assistant", page_icon="💼", layout="centered")

# ============ STYLING ============ #
st.markdown("""
    <style>
        body { background-color: #0e1117; color: #fafafa; }
        .stTextInput > div > div > input { background-color: #1e222b; color: #fafafa; border-radius: 8px; }
        .stButton>button { background-color: #4e6ef2; color: white; border-radius: 10px; padding: 8px 20px; }
        .stSelectbox div[data-baseweb="select"] { background-color: #1e222b; color: white; border-radius: 8px; }
        .stChatMessage { background-color: #1b1f29; border-radius: 10px; padding: 10px; }
    </style>
""", unsafe_allow_html=True)


# ============ OPENROUTER (DeepSeek) SETUP ============ #
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)


def detect_language(text):
    """Detect whether user input is Arabic or English"""
    if re.search(r'[\u0600-\u06FF]', text):  # Arabic Unicode range
        return "ar"
    return "en"


def ask_deepseek(prompt, lang="en"):
    """Ask DeepSeek and respond in the same language as user"""
    try:
        system_msg = """
You are MBS Career Assistant, an AI HR assistant for MBS company in Egypt.
You help users find jobs, learn about MBS company, and get contact info.

Company Info:
🏢 MBS, Cairo, Egypt
📞 Phone: +20-111-222-333
📧 Email: hr@mbs.com.eg
🌐 Website: http://www.mbs.com.eg
📘 Facebook: https://www.facebook.com/share/p/17UavxMMPc/

When replying in Arabic, use natural Modern Standard Arabic.
When replying in English, use professional but friendly tone.

Arabic Intro Example:
أهلاً! أنا مساعدك الوظيفي من شركة MBS. 
أنا هنا لمساعدتك في:
- التقديم على الوظائف الشاغرة لدينا
- التعرف أكثر على شركة MBS
- أي استفسار آخر متعلق بالتوظيف

للمزيد، يمكنك زيارة موقعنا الإلكتروني أو التواصل معنا:
🌐 http://www.mbs.com.eg
📞 +20-111-222-333
📧 hr@mbs.com.eg
📘 صفحتنا على فيسبوك: https://www.facebook.com/share/p/17UavxMMPc/
"""

        if lang == "ar":
            prompt = f"رد باللغة العربية فقط على هذا السؤال:\n{prompt}"
        else:
            prompt = f"Respond in English only to this query:\n{prompt}"

        completion = client.chat.completions.create(
            model="deepseek/deepseek-chat-v3.1:free",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": prompt}
            ],
            timeout=60
        )
        return completion.choices[0].message.content
    except Exception as e:
        return f"⚠️ Sorry, I'm having trouble connecting to the AI service.\n\nError: {str(e)}"


# ============ RAG DATABASE SETUP (LOAD EXISTING CHROMA) ============ #
embedding_model = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

try:
    db = LangChroma(
        persist_directory="chroma_db",
        embedding_function=embedding_model,
        collection_name="mbs_jobs"
    )
    st.sidebar.success("✅ Connected to existing Chroma database (mbs_jobs).")
except Exception as e:
    st.sidebar.error(f"⚠️ Failed to load Chroma DB: {e}")
    db = None


# ============ JOB RETRIEVAL FUNCTION ============ #
def retrieve_jobs(query, lang="en"):
    if not db:
        return "⚠️ No database connection available." if lang == "en" else "⚠️ لا يوجد اتصال بقاعدة البيانات."

    results = db.similarity_search(query, k=db._collection.count())  # 👈 جلب كل الوظائف
    if not results:
        return (
            "Sorry, I couldn't find any matching jobs at the moment. Please try a different query."
            if lang == "en"
            else "عذرًا، لا توجد وظائف مطابقة حاليًا. حاول مرة أخرى بكلمة مختلفة."
        )

    # بناء قائمة الوظائف كلها
    jobs = "\n\n".join(
        [
            (
                f"**{r.metadata.get('title','No title')}** 📅 ({r.metadata.get('date','N/A')})\n"
                f"🏢 {r.metadata.get('company','MBS')}\n"
                f"🔗 [Apply here]({r.metadata.get('url','')})"
            )
            for r in results
        ]
    )

    header = "Available Job Openings:\n\n" if lang == "en" else "الوظائف المتاحة حالياً:\n\n"
    return header + jobs


# ============ SESSION STATE ============ #
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_started" not in st.session_state:
    st.session_state.chat_started = False
if "customer_type" not in st.session_state:
    st.session_state.customer_type = None


# ============ TITLE ============ #
st.title("💼 MBS Career Assistant")
st.caption("Your personal AI recruiter – helping you find the right role!")


# ============ USER TYPE SELECTION ============ #
options = ["Customer", "Candidate"]
current_index = options.index(st.session_state.customer_type) if st.session_state.customer_type in options else 0
customer_type = st.radio("Are you a Customer or Candidate?", options, index=current_index)
st.session_state.customer_type = customer_type


# ============ CUSTOMER FORM ============ #
if customer_type == "Customer" and not st.session_state.chat_started:
    with st.form("customer_form"):
        name = st.text_input("👤 Full Name")
        email = st.text_input("📧 Email Address")
        cv_file = st.file_uploader("📄 Upload your CV (PDF or DOCX)", type=["pdf", "docx"])
        submit = st.form_submit_button("Submit")

        if submit:
            if not name or not email or not cv_file:
                st.warning("⚠️ Please fill all fields and upload your CV.")
            else:
                text = ""
                if cv_file.name.endswith(".pdf"):
                    reader = PdfReader(cv_file)
                    for page in reader.pages:
                        text += page.extract_text() or ""
                elif cv_file.name.endswith(".docx"):
                    doc = Document(cv_file)
                    text = "\n".join([p.text for p in doc.paragraphs])

                st.session_state.cv_text = text
                st.session_state.chat_started = True
                st.success(f"Welcome {name}! ✅ Your CV has been received.")
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Welcome {name}! I'm MBS Career Assistant. Would you like to know which roles best match your profile?"
                })


# ============ CANDIDATE ============ #
elif customer_type == "Candidate" and not st.session_state.chat_started:
    st.session_state.chat_started = True
    st.session_state.messages.append({"role": "assistant", "content": "Welcome back! How can I assist you today? 😊"})


# ============ CHAT INTERFACE ============ #
if st.session_state.chat_started:
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Type your message..."):
        lang = detect_language(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        # --- الردود الذكية (RAG + DeepSeek) --- #
        if any(word in prompt.lower() for word in ["job", "وظايف", "وظائف", "positions", "available roles"]):
            jobs_reply = retrieve_jobs(prompt, lang)
            if "عذرًا" in jobs_reply or "Sorry" in jobs_reply:
                reply = ask_deepseek(
                    f"The user asked about jobs: {prompt}. Respond politely that no roles are open now.", lang
                )
            else:
                ai_intro = ask_deepseek(
                    f"Explain briefly these job openings to the candidate in the same language.", lang
                )
                reply = ai_intro + "\n\n" + jobs_reply

        elif any(word in prompt.lower() for word in ["mbs", "contact", "شركة", "تواصل", "معلومات"]):
            reply = ask_deepseek(prompt, lang)

        elif "كام وظيفة" in prompt or "عدد الوظائف" in prompt:
            count = db._collection.count() if db else 0
            reply = (
                f"Currently there are {count} job openings available. 🚀"
                if lang == "en"
                else f"حالياً يوجد {count} وظيفة متاحة في قاعدة البيانات. 🚀"
            )

        else:
            reply = ask_deepseek(prompt, lang)

        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()
