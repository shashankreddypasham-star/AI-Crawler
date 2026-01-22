import streamlit as st
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

# ------------------ PAGE CONFIG ------------------
st.set_page_config(page_title="AI Crawler", layout="wide")
# ------------------ CUSTOM BACKGROUND ------------------
st.markdown(
    """
    <style>
    /* Main app background */
    .stApp {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: white;
    }

    /* Input boxes */
    input, textarea {
        background-color: #1e1e1e !important;
        color: white !important;
    }

    /* Buttons */
    button {
        background-color: #00c6ff !important;
        color: black !important;
        border-radius: 8px !important;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1f2933;
        color: white;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ------------------ TITLE ------------------
st.title("🤖 AI Crawler")
st.write("Enter a website URL to crawl its internal pages.")

# ------------------ USER INPUT ------------------
start_url = st.text_input("Enter Website URL", placeholder="https://example.com")
max_pages = st.slider("Maximum pages to crawl", 1, 50, 10)

# ------------------ CRAWLER FUNCTION ------------------
def crawl_website(start_url, max_pages):
    visited = set()
    to_visit = [start_url]
    domain = urlparse(start_url).netloc
    results = []

    while to_visit and len(visited) < max_pages:
        url = to_visit.pop(0)
        if url in visited:
            continue

        try:
            response = requests.get(url, timeout=5)
            soup = BeautifulSoup(response.text, "html.parser")

            title = soup.title.string.strip() if soup.title else "No Title"
            text = soup.get_text(separator=" ", strip=True)[:500]

            results.append({
                "URL": url,
                "Title": title,
                "Content Preview": text
            })

            visited.add(url)

            for link in soup.find_all("a", href=True):
                full_url = urljoin(url, link["href"])
                parsed = urlparse(full_url)

                if parsed.netloc == domain and full_url not in visited:
                    to_visit.append(full_url)

        except Exception:
            st.warning(f"Failed to crawl {url}")

    return results

# ------------------ BUTTON ACTION ------------------
if st.button("🚀 Start Crawling"):
    if not start_url.startswith("http"):
        st.error("Please enter a valid URL starting with http or https")
    else:
        with st.spinner("Crawling website..."):
            data = crawl_website(start_url, max_pages)

        st.success(f"Crawled {len(data)} pages")

        for i, page in enumerate(data, 1):
            with st.expander(f"📄 Page {i}: {page['Title']}"):
                st.write(f"**URL:** {page['URL']}")
                st.write(page["Content Preview"])
