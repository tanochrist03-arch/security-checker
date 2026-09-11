import hashlib
import requests
import re

class BreachChecker:
    @staticmethod
    def check_email(email: str) -> dict:
        email = email.strip().lower()
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return {"error": "Format d'adresse e-mail invalide."}
            
        # Pour les besoins de votre projet / présentation locale sans clé payante :
        # Vous pouvez soit connecter une base de test, soit simuler un retour pour valider l'interface.
        # Exemple de simulation pour vos tests locaux :
        
        if "test@example.com" in email:
            return {
                "compromised": True, 
                "platforms": ["Adobe (Simulation)", "LinkedIn (Simulation)"]
            }
        else:
            return {
                "compromised": False, 
                "platforms": []
            }