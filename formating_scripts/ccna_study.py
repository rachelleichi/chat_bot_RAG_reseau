import requests
from bs4 import BeautifulSoup
import os
from markdownify import markdownify as md

# Combined URLs for all CCNA Study Materials
study_data = {
    "ccna1": [
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-1-explore-the-network.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-2-configure-a-network-operating-system.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-3-network-protocols-and-communications.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-4-network-access.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-5-ethernet.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-6-network-layer.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-7-ip-addressing.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-8-subnetting-ip-networks.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-9-transport-layer.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-10-application-layer.html",
        "https://itexamanswers.net/introduction-to-networks-6-0-instructor-materials-chapter-11-build-a-small-network.html"
    ],
    "ccna2": [
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-1-routing-concepts.html",
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-2-static-routing.html",
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-3-dynamic-routing.html",
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-4-switched-networks.html",
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-5-switch-configuration.html",
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-6-vlans.html",
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-7-access-control-lists.html",
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-8-dhcp.html",
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-9-network-address-translation-for-ipv4.html",
        "https://itexamanswers.net/routing-and-switching-essentials-6-0-instructor-materials-chapter-10-device-discovery-management-and-maintenance.html"
    ],
    "ccna3": [
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-1-lan-design.html",
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-2-scaling-vlans.html",
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-3-stp.html",
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-4-etherchannel-and-hsrp.html",
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-5-dynamic-routing.html",
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-6-eigrp.html",
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-7-eigrp-tuning-and-troubleshooting.html",
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-8-single-area-ospf.html",
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-9-multiarea-ospf.html",
        "https://itexamanswers.net/scaling-networks-v6-0-instructor-materials-chapter-10-ospf-tuning-and-troubleshooting.html"
    ]
}

def download_study_material(url, folder):
    if not os.path.exists(folder): os.makedirs(folder)
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            content = soup.find('div', class_='thecontent')
            if not content: return

            # Strip noise[cite: 14]
            for noise in content.find_all(["div", "script", "style"], 
                                         class_=["shareit", "bottomad", "topad", "Related-Posts"]):
                noise.decompose()

            markdown_content = md(str(content), heading_style="ATX")
            filename = url.split("/")[-1].replace(".html", ".md")
            with open(os.path.join(folder, filename), "w", encoding="utf-8") as f:
                f.write(markdown_content)
            print(f"Study MD Saved to {folder}: {filename}")
    except Exception as e:
        print(f"Error on {url}: {e}")

# Main execution loop
for ccna_level, urls in study_data.items():
    target_folder = f"../ccna_data/{ccna_level}/study_md"
    for url in urls:
        download_study_material(url, target_folder)