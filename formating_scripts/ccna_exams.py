import requests
from bs4 import BeautifulSoup
import os
import json

# Combined URLs for all CCNA Exam Answers
exam_data_urls = {
    "ccna1": [
        "https://itexamanswers.net/ccna-1-pretest-v5-1-v6-0-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-1-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-2-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-3-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-4-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-5-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-6-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-7-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-8-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-9-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-10-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-v5-1-v6-0-chapter-11-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-practice-final-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-1-final-exam-answers-v5-1-v6-0-introduction-to-networks.html"
    ],
    "ccna2": [
        "https://itexamanswers.net/ccna-2-pretest-exam-answers-v5-03-v5-1-v6-0-full-100.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-1-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-2-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-3-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-4-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-5-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-6-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-7-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-8-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-9-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-chapter-10-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v5-0-3-v6-0-practice-final-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-2-v6-0-final-exam-answers-routing-switching-essentials.html"
    ],
    "ccna3": [
        "https://itexamanswers.net/ccna-3-pretest-exam-answers-v5-0-3-v6-0-full-100.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-1-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-2-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-3-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-4-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-5-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-6-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-7-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-8-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-9-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-v5-0-3-v6-0-chapter-10-exam-answers-100-full.html",
        "https://itexamanswers.net/ccna-3-practice-final-exam-answers-v5-0-3-v6-0-full-100.html",
        "https://itexamanswers.net/ccna-3-final-exam-answers-v5-0-3-v6-0-scaling-networks.html"
    ]
}

def download_ccna_exam_json(url, folder):
    if not os.path.exists(folder): os.makedirs(folder)
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        return

    soup = BeautifulSoup(response.content, 'html.parser')
    content = soup.find('div', class_='thecontent')
    if not content: return

    title = soup.find('h1', class_='title').get_text(strip=True)
    data = {"chapter": title, "questions": []}

    # On cherche tous les paragraphes qui sont des questions (ex: "1. text")
    paragraphs = content.find_all('p')
    for p in paragraphs:
        text = p.get_text(strip=True)
        
        if text and text[0].isdigit() and "." in text[:4]:
            question = {"text": text, "options": [], "answer": "", "explanation": ""}
            
            # 1. Extraction des options dans la liste suivante
            options_list = p.find_next_sibling(['ul', 'ol'])
            if options_list:
                for li in options_list.find_all('li'):
                    opt_text = li.get_text(strip=True)
                    question["options"].append(opt_text)
                    
                    # Vérification de la couleur rouge (style direct ou span)
                    is_red = False
                    if li.find('span', style=lambda s: s and '#ff0000' in s.lower() or 'red' in s.lower()):
                        is_red = True
                    if li.has_attr('style') and ('#ff0000' in li['style'].lower() or 'red' in li['style'].lower()):
                        is_red = True
                        
                    if is_red:
                        question["answer"] = opt_text

            # 2. Recherche de la réponse dans les blocs "Explanation" ou "Correct Answer"
            # On regarde les éléments suivants jusqu'à la prochaine question
            current = p.next_sibling
            while current and (current.name != 'p' or not (current.get_text(strip=True)[:1].isdigit())):
                if current.name == 'div' and 'success' in current.get('class', []):
                    # Souvent la réponse est répétée ici
                    exp_text = current.get_text(strip=True)
                    question["explanation"] = exp_text
                    if not question["answer"] and "Answer:" in exp_text:
                        question["answer"] = exp_text.split("Answer:")[-1].strip()
                current = current.next_sibling

            data["questions"].append(question)

    filename = url.split("/")[-1].replace(".html", ".json")
    with open(os.path.join(folder, filename), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"JSON CCNA Sauvegardé : {filename}")

# Main execution loop
for ccna_level, urls in exam_data_urls.items():
    target_folder = f"../ccna_data/{ccna_level}/exam_json"
    for url in urls:
        download_ccna_exam_json(url, target_folder)