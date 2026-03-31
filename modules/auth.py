"""
modules/auth.py — Authentification et gestion des utilisateurs
Mots de passe hashés SHA-256
"""
import hashlib
from db.config import get_connection

def _hash(p): return hashlib.sha256(p.encode()).hexdigest()

def login(login_str, password):
    conn = get_connection(); cur = conn.cursor()
    cur.execute(
        "SELECT id_user,login,role,n_compte,nom_affiche FROM utilisateur WHERE login=%s AND password=%s",
        (login_str.strip(), _hash(password)))
    row = cur.fetchone(); cur.close(); conn.close()
    return {"id_user":row[0],"login":row[1],"role":row[2],"n_compte":row[3],"nom_affiche":row[4]} if row else None

def get_all_users():
    conn = get_connection(); cur = conn.cursor()
    cur.execute("SELECT id_user,login,role,n_compte,nom_affiche FROM utilisateur ORDER BY id_user")
    rows = cur.fetchall(); cur.close(); conn.close()
    return [{"id_user":r[0],"login":r[1],"role":r[2],"n_compte":r[3] or "—","nom_affiche":r[4]} for r in rows]

def ajouter_user(login_str, password, role, n_compte, nom_affiche):
    if not login_str.strip() or not password: raise ValueError("Login et mot de passe obligatoires.")
    if role not in ("admin","client"): raise ValueError("Role invalide.")
    conn = get_connection(); cur = conn.cursor()
    try:
        cur.execute("INSERT INTO utilisateur(login,password,role,n_compte,nom_affiche) VALUES(%s,%s,%s,%s,%s)",
                    (login_str.strip(),_hash(password),role,n_compte or None,nom_affiche.strip()))
        conn.commit()
    except Exception as e:
        conn.rollback()
        if "unique" in str(e).lower(): raise ValueError(f"Login '{login_str}' existe deja.")
        raise RuntimeError(str(e))
    finally: cur.close(); conn.close()

def modifier_password(id_user, new_password):
    if not new_password or len(new_password)<4: raise ValueError("Minimum 4 caracteres.")
    conn = get_connection(); cur = conn.cursor()
    try:
        cur.execute("UPDATE utilisateur SET password=%s WHERE id_user=%s",(_hash(new_password),id_user))
        conn.commit()
    except Exception as e: conn.rollback(); raise RuntimeError(str(e))
    finally: cur.close(); conn.close()

def supprimer_user(id_user):
    conn = get_connection(); cur = conn.cursor()
    try:
        cur.execute("DELETE FROM utilisateur WHERE id_user=%s",(id_user,)); conn.commit()
    except Exception as e: conn.rollback(); raise RuntimeError(str(e))
    finally: cur.close(); conn.close()
