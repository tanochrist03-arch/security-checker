import re
import math

class PasswordChecker:
    @staticmethod
    def evaluate(password: str) -> dict:
        if not password:
            return {"level": "Invalide", "score": 0, "feedback": ["Le mot de passe est vide."]}
            
        score = 0
        feedback = []
        length = len(password)
        
        charset_size = 0
        if re.search(r"[a-z]", password): charset_size += 26
        if re.search(r"[A-Z]", password): charset_size += 26
        if re.search(r"\d", password): charset_size += 10
        if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password): charset_size += 32
        
        entropy = length * math.log2(charset_size) if charset_size > 0 else 0
        
        if length >= 12:
            score += 2
        elif length >= 8:
            score += 1
            feedback.append("Longueur minimale atteinte, mais 12 caractères ou plus sont recommandés.")
        else:
            feedback.append("Critique : Le mot de passe est trop court (moins de 8 caractères).")
            
        if re.search(r"[A-Z]", password) and re.search(r"[a-z]", password):
            score += 1
        else:
            feedback.append("Combinez des lettres majuscules et minuscules.")
            
        if re.search(r"\d", password):
            score += 1
        else:
            feedback.append("Intégrez au moins un chiffre.")
            
        if re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
            score += 1
        else:
            feedback.append("Ajoutez des caractères spéciaux pour renforcer la complexité.")

        if entropy > 60:
            score += 1

        if score >= 5 and length >= 12:
            level = "Fort"
        elif score >= 3:
            level = "Moyen"
        else:
            level = "Faible"
            
        return {
            "level": level,
            "score": score,
            "feedback": feedback if feedback else ["Le mot de passe présente une excellente robustesse."]
        }