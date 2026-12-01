# 💼 Recruitment Career Assistant (RAG)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![ChromaDB](https://img.shields.io/badge/ChromaDB-vector%20search-FF6B6B)
![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek%20V3.1%20(OpenRouter)-6E56CF)
![Selenium](https://img.shields.io/badge/Selenium-scraping-43B02A?logo=selenium&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)

A bilingual (**Arabic / English**) AI assistant for a recruitment agency. It scrapes the agency's open positions, indexes them for semantic search, and lets **candidates** find matching jobs while **customers** (hiring companies) submit inquiries through a conversational interface.

## How it works

```
careers page ─► scraper.py (Selenium + BeautifulSoup) ─► jobs CSV ─► build_index.py ─► ChromaDB (sentence-transformer embeddings)
                                                                                        │ semantic job search
user ─► app.py (Streamlit) ─► language detection (AR/EN) ─► retrieve matching jobs ─► DeepSeek V3.1 answer + "Apply here" links
          ├─ Candidate: upload CV (PDF/DOCX) → profile saved → job recommendations
          └─ Customer: inquiry form → lead captured
```

| Component | Technology |
|---|---|
| Scraping | Selenium (headless Chrome) + BeautifulSoup |
| Embeddings / vector store | Sentence-Transformers + ChromaDB |
| LLM | `deepseek/deepseek-chat-v3.1` via OpenRouter |
| CV parsing | PyPDF2, python-docx |
| UI | Streamlit chat + forms |

## Run

```bash
pip install -r requirements.txt
cp .env.example .env            # OPENROUTER_API_KEY
python scraper.py               # scrape open positions → mbs_jobs.csv
python build_index.py           # build the Chroma index
streamlit run app.py
```

## Privacy

Candidate profiles, customer inquiries and chat logs are written to local CSV files that are **git-ignored**. No personal data is included in this repository.

## Author

**Ahmed Ashraf AbdelTawab**, AI Engineer · [LinkedIn](https://www.linkedin.com/in/ahmed-ashraf-aa00b5304) · [Kaggle](https://www.kaggle.com/ahmedashraf299)

MIT License.
