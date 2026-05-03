import requests
from bs4 import BeautifulSoup
import os
from markdownify import markdownify as md

study_urls = [
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-1-cybersecurity-and-the-security-operations-center.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-2-windows-operating-system.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-3-linux-operating-system.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-4-network-protocols-and-services.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-5-network-infrastructure.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-6-principles-of-network-security.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-7-network-attacks-a-deeper-look.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-8-protecting-the-network.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-9-cryptography-and-the-public-key-infrastructure.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-10-endpoint-security-and-analysis.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-11-security-monitoring.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-12-intrusion-data-analysis.html",
    "https://itexamanswers.net/ccna-cyber-ops-version-1-1-chapter-13-incident-response-and-handling.html"
]

def download_study_material(url, folder="../cyber_ops/cyber_ops_study"):
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            content = soup.find('div', class_='thecontent')
            
            if not content: return

            # Remove absolute noise (ads, related posts, etc.)
            for noise in content.find_all(["div", "script", "style"], 
                                         class_=["shareit", "bottomad", "topad", "Related-Posts"]):
                noise.decompose()

            # Convert to Markdown to keep headers and lists
            markdown_content = md(str(content), heading_style="ATX")
            
            filename = url.split("/")[-1].replace(".html", ".md")
            with open(os.path.join(folder, filename), "w", encoding="utf-8") as f:
                f.write(markdown_content)
            print(f"Clean Markdown Saved: {filename}")
    except Exception as e:
        print(f"Error on {url}: {e}")

for url in study_urls:
    download_study_material(url)