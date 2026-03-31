"""
modules/virement.py — Virements, dépôts et retraits
Les triggers PostgreSQL gèrent l'audit et la mise à jour des soldes.
"""
import datetime
from db.config import get_connection

def get_all_operations(filtre=""):
    conn = get_connection(); cur = conn.cursor()
    base = """SELECT v.n_virement,v.type_action,v.date_virement,
                     v.n_compte,v.n_compte_dest,v.montant_ancien,v.montant_nouv,c.nomclient
              FROM virement v LEFT JOIN client c ON c.n_compte=v.n_compte"""
    if filtre.strip():
        p=f"%{filtre.strip()}%"
        cur.execute(base+" WHERE v.n_compte ILIKE %s OR v.n_compte_dest ILIKE %s ORDER BY v.n_virement DESC",(p,p))
    else:
        cur.execute(base+" ORDER BY v.n_virement DESC")
    rows=cur.fetchall(); cur.close(); conn.close()
    return [{"n_virement":r[0],"type_action":r[1],"date_virement":str(r[2]),
             "n_compte":r[3],"n_compte_dest":r[4] or "—",
             "montant_ancien":float(r[5] or 0),"montant_nouv":float(r[6] or 0),
             "nomclient":r[7] or ""} for r in rows]

def _inserer_operation(type_action, n_compte, montant, solde_actuel, n_compte_dest=None):
    """Insère une ligne dans virement — les triggers font le reste."""
    conn = get_connection(); cur = conn.cursor()
    try:
        cur.execute("""INSERT INTO virement(type_action,date_virement,n_compte,n_compte_dest,montant_ancien,montant_nouv)
                       VALUES(%s,%s,%s,%s,%s,%s) RETURNING n_virement""",
                    (type_action, datetime.datetime.now(), n_compte, n_compte_dest, solde_actuel, montant))
        nv = cur.fetchone()[0]; conn.commit(); return nv
    except Exception: conn.rollback(); raise
    finally: cur.close(); conn.close()

def effectuer_virement(src, dest, montant):
    if montant<=0: raise ValueError("Montant doit etre superieur a zero.")
    if src==dest:  raise ValueError("Comptes source et destination doivent etre differents.")
    conn = get_connection(); cur = conn.cursor()
    try:
        cur.execute("SELECT solde FROM client WHERE n_compte=%s FOR UPDATE",(src,))
        row=cur.fetchone()
        if not row: raise ValueError(f"Compte source '{src}' introuvable.")
        solde=float(row[0])
        if solde<montant: raise ValueError(f"Solde insuffisant : {solde:,.2f} Ar disponibles, {montant:,.2f} Ar demandes.")
        cur.execute("SELECT n_compte FROM client WHERE n_compte=%s",(dest,))
        if not cur.fetchone(): raise ValueError(f"Compte destination '{dest}' introuvable.")
        conn.commit()
    except Exception: conn.rollback(); raise
    finally: cur.close(); conn.close()
    return _inserer_operation("virement", src, montant, solde, dest)

def effectuer_depot(n_compte, montant):
    if montant<=0: raise ValueError("Montant doit etre superieur a zero.")
    c = __import__("modules.client", fromlist=["get_client"]).get_client(n_compte)
    if not c: raise ValueError(f"Compte '{n_compte}' introuvable.")
    return _inserer_operation("depot", n_compte, montant, c["solde"])

def effectuer_retrait(n_compte, montant):
    if montant<=0: raise ValueError("Montant doit etre superieur a zero.")
    c = __import__("modules.client", fromlist=["get_client"]).get_client(n_compte)
    if not c: raise ValueError(f"Compte '{n_compte}' introuvable.")
    if c["solde"]<montant: raise ValueError(f"Solde insuffisant : {c['solde']:,.2f} Ar disponibles.")
    return _inserer_operation("retrait", n_compte, montant, c["solde"])

def modifier_operation(n_virement, nouveau_montant):
    if nouveau_montant<=0: raise ValueError("Montant doit etre superieur a zero.")
    conn = get_connection(); cur = conn.cursor()
    try:
        cur.execute("UPDATE virement SET montant_nouv=%s WHERE n_virement=%s",(nouveau_montant,n_virement))
        if cur.rowcount==0: raise ValueError(f"Operation n{n_virement} introuvable.")
        conn.commit()
    except Exception: conn.rollback(); raise
    finally: cur.close(); conn.close()

def supprimer_operation(n_virement):
    conn = get_connection(); cur = conn.cursor()
    try:
        cur.execute("DELETE FROM virement WHERE n_virement=%s",(n_virement,))
        if cur.rowcount==0: raise ValueError(f"Operation n{n_virement} introuvable.")
        conn.commit()
    except Exception: conn.rollback(); raise
    finally: cur.close(); conn.close()

def get_stats():
    conn = get_connection(); cur = conn.cursor()
    cur.execute("""SELECT COUNT(*),
        COUNT(*) FILTER(WHERE type_action='virement'),
        COUNT(*) FILTER(WHERE type_action='depot'),
        COUNT(*) FILTER(WHERE type_action='retrait'),
        COALESCE(SUM(montant_nouv) FILTER(WHERE type_action='virement'),0)
        FROM virement""")
    r=cur.fetchone(); cur.close(); conn.close()
    return {"total":int(r[0]),"virements":int(r[1]),"depots":int(r[2]),"retraits":int(r[3]),"montant_total":float(r[4])}
