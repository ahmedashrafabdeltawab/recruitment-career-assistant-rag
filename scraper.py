from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import pandas as pd
import time

# إعداد المتصفح (بدون واجهة)
options = Options()
options.add_argument("--headless")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")

# إنشاء WebDriver
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)

url = "https://www.careers-page.com/mbs#openings"
driver.get(url)

# انتظر تحميل الصفحة بالكامل
time.sleep(6)

# تحليل الصفحة
soup = BeautifulSoup(driver.page_source, "html.parser")

# جلب كل روابط الوظائف (أزرار Apply)
job_links = []
for link in soup.find_all("a", href=True):
    href = link["href"]
    if "/mbs/job/" in href:
        if not href.startswith("http"):
            href = "https://www.careers-page.com" + href
        job_links.append(href)

print(f"🔗 Found {len(job_links)} job links")

jobs_data = []

# زيارة كل صفحة وظيفة
for i, job_url in enumerate(job_links, start=1):
    driver.get(job_url)
    time.sleep(3)

    job_soup = BeautifulSoup(driver.page_source, "html.parser")

    # استخراج النص الكامل (About the job)
    text = job_soup.get_text(separator="\n", strip=True)
    title_tag = job_soup.find("h1") or job_soup.find("h2")
    title = title_tag.get_text(strip=True) if title_tag else "Unknown Title"

    print(f"✅ [{i}/{len(job_links)}] {title}")

    jobs_data.append({
        "title": title,
        "url": job_url,
        "details": text
    })

driver.quit()

# حفظ البيانات في CSV
df = pd.DataFrame(jobs_data)
df.to_csv("mbs_jobs.csv", index=False, encoding="utf-8")

print(f"\n✅ Saved {len(df)} jobs to mbs_jobs.csv")
