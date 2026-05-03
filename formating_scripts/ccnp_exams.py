import requests
from bs4 import BeautifulSoup
import os
import json

# Dictionary containing all CCNP ENCOR v8 URLs from the screenshots
encor_data = {
    "checkpoint_exams": [
        "https://itexamanswers.net/chapters-1-5-l2-redundancy-exam-answers.html",
        "https://itexamanswers.net/chapters-6-7-routing-essentials-and-eigrp-exam-answers.html",
        "https://itexamanswers.net/chapters-8-10-ospf-exam-answers.html",
        "https://itexamanswers.net/chapters-11-12-bgp-exam-answers.html",
        "https://itexamanswers.net/chapters-13-14-multicast-and-qos-exam-answers.html",
        "https://itexamanswers.net/chapters-15-16-ip-services-and-vpns-exam-answers.html",
        "https://itexamanswers.net/chapters-17-19-wireless-essentials-exam-answers.html",
        "https://itexamanswers.net/chapters-20-21-wireless-security-and-connectivity-exam-answers.html",
        "https://itexamanswers.net/chapters-22-24-network-design-and-monitoring-exam-answers.html",
        "https://itexamanswers.net/chapters-25-26-access-control-and-infrastructure-security-exam-answers.html",
        "https://itexamanswers.net/chapters-27-29-virtualization-automation-and-programmability-exam-answers.html"
    ],
    "module_quizzes": [
        "https://itexamanswers.net/chapter-1-quiz-packet-forwarding-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-2-quiz-spanning-tree-protocol-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-3-quiz-advanced-spanning-tree-tuning-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-4-quiz-multiple-spanning-tree-protocol-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-5-quiz-vlan-trunks-and-etherchannel-bundles-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-6-quiz-ip-routing-essentials-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-7-quiz-eigrp-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-8-quiz-ospf-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-9-quiz-advanced-ospf-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-10-quiz-ospfv3-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-11-quiz-bgp-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-12-quiz-advanced-bgp-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-13-quiz-multicast-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-14-quiz-qos-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-15-quiz-ip-services-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-16-quiz-overlay-tunnels-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-17-quiz-wireless-signals-and-modulation-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-18-quiz-wireless-architecture-infrastructure-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-19-quiz-understanding-wireless-roaming-and-location-services-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-20-quiz-authenticating-wireless-clients-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-21-quiz-troubleshooting-wireless-connectivity-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-22-quiz-enterprise-network-architecture-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-23-quiz-fabric-technologies-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-24-quiz-network-assurance-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-25-quiz-secure-network-access-control-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-26-quiz-network-device-access-control-and-infrastructure-security-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-27-quiz-virtualization-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-28-quiz-foundational-network-programmability-concepts-answers-ccnpv8-encor.html",
        "https://itexamanswers.net/chapter-29-quiz-introduction-to-automation-tools-answers-ccnpv8-encor.html"
    ]
}

def download_ccnp_json(url, folder):
    if not os.path.exists(folder): os.makedirs(folder)
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code != 200: return

        soup = BeautifulSoup(response.content, 'html.parser')
        content = soup.find('div', class_='thecontent')
        if not content: return

        title = soup.find('h1', class_='title').get_text(strip=True)
        data = {"chapter": title, "url": url, "questions": []}

        # Parse questions using the logic for CCNP structures
        paragraphs = content.find_all('p')
        for p in paragraphs:
            text = p.get_text(strip=True).replace('\u200b', '') # Clean special spaces
            
            # Identify questions (e.g., "1. What is...")
            if text and text[0].isdigit() and "." in text[:4]:
                question = {"text": text, "options": [], "answer": "", "explanation": ""}
                
                # Check for options in the sibling list
                options_list = p.find_next_sibling(['ul', 'ol'])
                if options_list:
                    for li in options_list.find_all('li'):
                        opt_text = li.get_text(strip=True).replace('\u200b', '')
                        question["options"].append(opt_text)
                        
                        # Identify red answers (style or span)
                        if li.find('span', style=lambda s: s and '#ff0000' in s.lower()) or \
                           (li.has_attr('style') and '#ff0000' in li['style'].lower()):
                            question["answer"] = opt_text
                
                # Look for the green explanation box
                current = p.next_sibling
                while current and (current.name != 'p' or not (current.get_text(strip=True)[:1].isdigit())):
                    if current.name == 'div' and 'message_box' in current.get('class', []):
                        question["explanation"] = current.get_text(strip=True)
                    current = current.next_sibling

                data["questions"].append(question)

        filename = url.split("/")[-1].replace(".html", ".json")
        with open(os.path.join(folder, filename), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f" Saved: {folder}/{filename}")

    except Exception as e:
        print(f"❌ Error on {url}: {e}")

# Run for all categories
for category, urls in encor_data.items():
    folder_path = f"../ccnp_encor_v8/{category}"
    for url in urls:
        download_ccnp_json(url, folder_path)