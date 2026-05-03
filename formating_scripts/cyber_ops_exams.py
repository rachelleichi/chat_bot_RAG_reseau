import requests
from bs4 import BeautifulSoup
import os
import json  # <--- Ajoutez cette ligne !

# Liste des URLs de vos chapitres
urls = [
    "https://itexamanswers.net/ccna-cyber-ops-chapter-1-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-2-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-3-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-4-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-5-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-6-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-7-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-8-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-9-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-10-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-11-exam-answers-full.html",  
    "https://itexamanswers.net/ccna-cyber-ops-chapter-12-exam-answers-full.html",
    "https://itexamanswers.net/ccna-cyber-ops-chapter-13-exam-answers-full.html", 
    "https://itexamanswers.net/ccna-cybersecurity-operations-v1-1-skills-assessment-answers.html"    
]

def download_exam_json(url, folder="../cyber_ops/cyber_ops_exams"):
    if not os.path.exists(folder): os.makedirs(folder)
    
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, 'html.parser')
        content = soup.find('div', class_='thecontent')
        
        # Sécurité au cas où la zone 'thecontent' n'est pas trouvée
        if not content:
            print(f"Erreur : contenu non trouvé pour {url}")
            return

        chapter_title = soup.find('h1', class_='title').get_text(strip=True)
        data = {"chapter": chapter_title, "questions": []}

        paragraphs = content.find_all('p')
        for p in paragraphs:
            text = p.get_text(strip=True)
            if text and text[0].isdigit() and "." in text[:4]:
                question = {"text": text, "options": [], "answer": ""}
                
                options_list = p.find_next_sibling(['ul', 'ol'])
                if options_list:
                    for li in options_list.find_all('li'):
                        opt_text = li.get_text(strip=True)
                        question["options"].append(opt_text)
                        
                        # Identification de la réponse correcte (couleur rouge)
                        if li.find('span', style=lambda s: s and '#ff0000' in s.lower()):
                            question["answer"] = opt_text
                
                data["questions"].append(question)

        filename = url.split("/")[-1].replace(".html", ".json")
        with open(os.path.join(folder, filename), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        print(f"JSON Sauvegardé : {filename}")
    else:
        print(f"Erreur HTTP {response.status_code} pour {url}")

for url in urls:
    download_exam_json(url)