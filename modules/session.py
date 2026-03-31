"""
modules/session.py — Singleton de session utilisateur
"""
_u = None

def set_user(u): global _u; _u = u
def get_user(): return _u
def get_role(): return _u["role"] if _u else ""
def get_n_compte(): return _u.get("n_compte") if _u else None
def get_nom(): return _u["nom_affiche"] if _u else "Inconnu"
def is_admin(): return get_role() == "admin"
def is_client(): return get_role() == "client"
def clear(): global _u; _u = None
