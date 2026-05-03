import os
import json

def check_json_files(root_dir, report_name="audit_report.txt"):
    # Liste des dossiers à scanner
    target_dirs = ['Sources/ccna_data', 'Sources/ccnp_encor_v8', 'Sources/cyber_ops']
    
    empty_count = 0
    total_files = 0
    total_questions = 0 # Nouveau compteur
    
    # Ouverture du fichier de rapport en mode écriture
    with open(report_name, "w", encoding="utf-8") as report:
        header = f"{'FILE PATH':<70} | {'Q#':<5} | {'STATUS'}"
        report.write(header + "\n")
        report.write("-" * 85 + "\n")
        
        # Affichage terminal pour suivi
        print(f"Début de l'audit... Le rapport sera généré dans : {report_name}")

        for target in target_dirs:
            full_target_path = os.path.join(root_dir, target)
            if not os.path.exists(full_target_path):
                continue

            for root, dirs, files in os.walk(full_target_path):
                for file in files:
                    if file.endswith('.json'):
                        total_files += 1
                        file_path = os.path.join(root, file)
                        
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                data = json.load(f)
                                
                                if isinstance(data, dict) and "questions" in data:
                                    # On ajoute le nombre de questions de ce fichier au total
                                    total_questions += len(data["questions"])
                                    
                                    for i, q in enumerate(data["questions"], 1):
                                        answer = q.get("answer", "")
                                        if not answer or str(answer).strip() == "":
                                            rel_path = os.path.relpath(file_path, root_dir)
                                            report.write(f"{rel_path:<70} | Q{i:<4} |  Vide\n")
                                            empty_count += 1
                        except Exception as e:
                            report.write(f"Erreur de lecture {file}: {e}\n")

        # Section résumé à la fin du fichier
        report.write("\n" + "="*30 + " RÉSUMÉ DE L'AUDIT " + "="*30 + "\n")
        report.write(f" Nombre de fichiers JSON scannés : {total_files}\n")
        report.write(f" Nombre total de questions analysées : {total_questions}\n")
        report.write(f" Nombre de réponses manquantes (vides) : {empty_count}\n")
        
        # Calcul du pourcentage de complétion (optionnel mais utile)
        if total_questions > 0:
            percent = ((total_questions - empty_count) / total_questions) * 100
            report.write(f" Taux de complétion des données : {percent:.2f}%\n")
        
        report.write("=" * 79 + "\n")

    print(f" Audit terminé.")
    print(f"   - Fichiers : {total_files}")
    print(f"   - Questions : {total_questions}")
    print(f"   - Erreurs : {empty_count}")
    print(f"Rapport complet disponible ici : {report_name}")

if __name__ == "__main__":
    current_directory = os.getcwd()
    check_json_files(current_directory)