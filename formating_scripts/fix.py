import os
import json
import re
import requests
from bs4 import BeautifulSoup

# --- CONFIGURATION ---
# Paths where your JSON files are stored
DIRECTORIES = [
    "../ccna_data/ccna1/exam_json",
    "../ccna_data/ccna2/exam_json",
    "../ccna_data/ccna3/exam_json",
    "../ccnp_encor_v8/checkpoint_exams",
    "../ccnp_encor_v8/module_quizzes",
    "../cyber_ops/cyber_ops_exams"
]

def clean(t):
    return re.sub(r'\s+', ' ', t.replace('\u200b', '').replace('\xa0', ' ')).strip()

def get_correct_answer(li_tags, explanation_text):
    """Deep search for the correct answer using 4 layers of logic."""
    # 1. Check for Red Color or 'correct_answer' class
    for li in li_tags:
        if li.find('span', style=lambda s: s and '#ff0000' in s.lower()) or 'correct_answer' in li.get('class', []):
            return clean(li.get_text())

    # 2. Check for Bold tags (Common in CCNA2/3 Chapter 5)
    for li in li_tags:
        if li.find('strong') or li.find('b'):
            return clean(li.get_text())

    # 3. Search inside the Explanation Box (Common in CyberOps)
    if explanation_text:
        patterns = [
            r"Correct Answer:\s*(.*?)(?:Explanation:|$)",
            r"Answer:\s*(.*?)(?:Explanation:|$)",
            r"Correct is\s*(.*?)(?:\.|$)"
        ]
        for pat in patterns:
            match = re.search(pat, explanation_text, re.IGNORECASE)
            if match:
                return clean(match.group(1))
    
    return ""

def fix_dataset():
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    for folder in DIRECTORIES:
        if not os.path.exists(folder): continue
        
        for filename in os.listdir(folder):
            if not filename.endswith(".json"): continue
            file_path = os.path.join(folder, filename)
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Re-fetch the page to get the missing HTML data
            url = data.get("url") or f"https://itexamanswers.net/{filename.replace('.json', '.html')}"
            print(f"Repairing: {filename}...")
            
            try:
                res = requests.get(url, headers=headers, timeout=10)
                soup = BeautifulSoup(res.content, 'html.parser')
                content = soup.find('div', class_='thecontent')
                if not content: continue

                paragraphs = content.find_all('p')
                q_idx = 0
                
                for p in paragraphs:
                    p_text = clean(p.get_text())
                    # Identify question
                    if p_text and (re.match(r'^\d+\.', p_text) or "Question" in p_text):
                        if q_idx >= len(data["questions"]): break
                        
                        # Only fix if answer is empty
                        if not data["questions"][q_idx]["answer"]:
                            # Get options list
                            options_list = p.find_next_sibling(['ul', 'ol'])
                            li_tags = options_list.find_all('li') if options_list else []
                            
                            # Get potential explanation box
                            exp_box = ""
                            curr = p.next_sibling
                            while curr and not (curr.name == 'p' and re.match(r'^\d+\.', clean(curr.get_text()))):
                                if curr.name == 'div' and 'message_box' in curr.get('class', []):
                                    exp_box = clean(curr.get_text(separator=" "))
                                curr = curr.next_sibling
                            
                            # Apply the 4-layer logic
                            found_ans = get_correct_answer(li_tags, exp_box)
                            data["questions"][q_idx]["answer"] = found_ans
                        
                        q_idx += 1

                # Save the fixed version
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
                    
            except Exception as e:
                print(f"Error on {filename}: {e}")

if __name__ == "__main__":
    fix_dataset()
    print(" All datasets have been deep-repaired!")