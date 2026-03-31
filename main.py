"""
main.py — Point d'entree de l'application
Banque App : Supervision des Operations Bancaires
PostgreSQL + Tkinter | Sujet 11 Admin BD

Flux :
  1. LoginWindow  -> authentification
  2. BankApp      -> application selon le role

Comptes :
  admin   / admin123  -> tous les onglets
  client1 / client1   -> Operations + Historique (son compte)
  client2 / client2   -> Operations + Historique (son compte)

IMPORTANT : Executer setup_db.sql AVANT le premier lancement.
  psql -U postgres -d banque_db -f setup_db.sql
"""
import sys
import tkinter as tk
from tkinter import ttk
import datetime

from db.config  import test_connection
from modules.styles  import *
from modules.widgets import apply_styles, Btn, BtnGhost

import modules.session as sess
import modules.auth    as auth_mod

from modules.tab_clients    import TabClients
from modules.tab_operations import TabOperations
from modules.tab_historique import TabHistorique
from modules.tab_audit      import TabAudit
from modules.tab_users      import TabUsers


# ════════════════════════════════════════════════════════
#  FENETRE DE CONNEXION
# ════════════════════════════════════════════════════════

class LoginWindow(tk.Toplevel):
    """
    Fenetre de login avec :
    - Champ identifiant + mot de passe masque
    - Bouton oeil pour afficher/masquer
    - Tableau des 3 comptes de demo cliquables
    """
    def __init__(self, parent):
        super().__init__(parent)
        self.result = False
        self.title("Connexion — Banque App")
        self.geometry("480x580")
        self.configure(bg=BG_CARD)
        self.resizable(False, False)
        self.grab_set()
        self._build()
        self.update_idletasks()
        sw=self.winfo_screenwidth(); sh=self.winfo_screenheight()
        self.geometry(f"480x580+{(sw-480)//2}+{(sh-580)//2}")

    def _build(self):
        # Bandeau vert
        banner=tk.Frame(self, bg=GREEN_DARK, height=105)
        banner.pack(fill="x"); banner.pack_propagate(False)
        tk.Label(banner, text="B", bg=GREEN_DARK, fg="#fff",
                 font=("Georgia",30,"bold")).pack(side="left", padx=22, pady=20)
        bl=tk.Frame(banner, bg=GREEN_DARK); bl.pack(side="left", pady=22)
        tk.Label(bl, text="BANQUE APP", bg=GREEN_DARK, fg="#fff",
                 font=("Georgia",16,"bold")).pack(anchor="w")
        tk.Label(bl, text="Supervision des Operations Bancaires",
                 bg=GREEN_DARK, fg=GREEN_PALE, font=("Segoe UI",9)).pack(anchor="w")
        body=tk.Frame(self, bg=BG_CARD)
        body.pack(fill="both", expand=True, padx=40, pady=16)

        tk.Label(body, text="Connexion a votre compte",
                 bg=BG_CARD, fg=FG_PRIMARY, font=F_SECTION).pack(anchor="w", pady=(0,14))

        # Identifiant
        tk.Label(body, text="Identifiant :", bg=BG_CARD, fg=FG_SECONDARY, font=F_LABEL).pack(anchor="w")
        self.v_login=tk.StringVar()
        self.e_login=ttk.Entry(body, textvariable=self.v_login, width=34, font=F_MONO)
        self.e_login.pack(fill="x", pady=(2,12), ipady=6)

        # Mot de passe
        tk.Label(body, text="Mot de passe :", bg=BG_CARD, fg=FG_SECONDARY, font=F_LABEL).pack(anchor="w")
        pr=tk.Frame(body, bg=BG_CARD); pr.pack(fill="x", pady=(2,4))
        self.v_pwd=tk.StringVar()
        self.e_pwd=ttk.Entry(pr, textvariable=self.v_pwd, show="*", width=28, font=F_MONO)
        self.e_pwd.pack(side="left", ipady=6, fill="x", expand=True)
        self._eye=False
        tk.Button(pr, text="o", bg=BG_CARD, fg=FG_SECONDARY, font=("Segoe UI",10),
                  relief="flat", cursor="hand2",
                  command=self._toggle_eye).pack(side="left", padx=(8,0))

        # Message erreur
        self.lbl_err=tk.Label(body, text="", bg=BG_CARD, fg=RED,
                               font=("Segoe UI",9,"italic"))
        self.lbl_err.pack(anchor="w", pady=(2,8))

        Btn(body, text="  Se connecter  ",
            command=self._login).pack(fill="x", pady=(4,0), ipady=5)

        self.v_login.trace("w", lambda *_: self.lbl_err.config(text=""))
        self.v_pwd.trace("w",   lambda *_: self.lbl_err.config(text=""))
        self.e_pwd.bind("<Return>", lambda _: self._login())
        self.e_login.focus_set()

        # Separateur
        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=14)

        # Comptes de demo
        tk.Label(body, text="Comptes de demonstration  (cliquez pour remplir) :",
                 bg=BG_CARD, fg=FG_MUTED,
                 font=("Segoe UI",8,"bold")).pack(anchor="w", pady=(0,6))

        for login, pwd, nom, color, role_lbl in [
            ("admin",   "admin123", "Administrateur",    GREEN_DARK, "[ADMIN]"),
            ("client1", "client1",  "Jean Dupont C001",  BLUE,       "[CLIENT]"),
            ("client2", "client2",  "Marie Martin C002", TEAL,       "[CLIENT]"),
        ]:
            row=tk.Frame(body, bg=BG_SIDEBAR); row.pack(fill="x", pady=2)
            tk.Label(row, text=role_lbl, bg=BG_SIDEBAR, fg=color,
                     font=("Segoe UI",8,"bold"), width=8).pack(side="left", padx=(8,4), pady=6)
            tk.Label(row, text=login, bg=BG_SIDEBAR, fg=color,
                     font=("Consolas",10,"bold"), width=9, anchor="w").pack(side="left", pady=6)
            tk.Label(row, text=f"mdp: {pwd}", bg=BG_SIDEBAR, fg=FG_MUTED,
                     font=("Consolas",9)).pack(side="left", pady=6)
            tk.Label(row, text=nom, bg=BG_SIDEBAR, fg=FG_SECONDARY,
                     font=("Segoe UI",8)).pack(side="right", padx=10, pady=6)
            for w in [row]+list(row.winfo_children()):
                w.bind("<Button-1>", lambda e, l=login, p=pwd: self._prefill(l,p))

        tk.Label(self, text="Sujet 11 — Admin BD",
                 bg=BG_CARD, fg=FG_MUTED,
                 font=("Segoe UI",7)).pack(side="bottom", pady=6)

    def _prefill(self, login, pwd):
        self.v_login.set(login); self.v_pwd.set(pwd); self.e_pwd.focus_set()

    def _toggle_eye(self):
        self._eye=not self._eye
        self.e_pwd.config(show="" if self._eye else "*")

    def _login(self):
        login=self.v_login.get().strip(); pwd=self.v_pwd.get()
        if not login or not pwd:
            self.lbl_err.config(text="Veuillez remplir tous les champs."); return
        user=auth_mod.login(login, pwd)
        if user:
            sess.set_user(user); self.result=True; self.destroy()
        else:
            self.lbl_err.config(text="Identifiant ou mot de passe incorrect.")
            self.v_pwd.set(""); self.e_pwd.focus_set()


# ════════════════════════════════════════════════════════
#  APPLICATION PRINCIPALE
# ════════════════════════════════════════════════════════

class BankApp(tk.Tk):
    """
    Onglets selon le role :
      admin   -> Operations | Clients | Historique | Audit | Utilisateurs
      client  -> Operations | Mon Historique
    """
    def __init__(self):
        super().__init__()
        nom=sess.get_nom(); role=sess.get_role()
        self.title(f"Banque App — {nom}  ({role.upper()})")
        self.geometry(f"{WIN_W}x{WIN_H}")
        self.configure(bg=BG_ROOT)
        self.minsize(1000, 650)
        apply_styles(self)
        self._build_header()
        self._build_notebook()
        self._build_statusbar()
        self.refresh_all()

    # ── Header ──────────────────────────────────────────

    def _build_header(self):
        hdr=tk.Frame(self, bg=GREEN_DARK, height=66)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Frame(hdr, bg=GREEN_LIGHT, width=5).pack(side="left", fill="y")

        left=tk.Frame(hdr, bg=GREEN_DARK); left.pack(side="left", padx=16, pady=10)
        tk.Label(left, text="B", bg=GREEN_DARK, fg="#fff",
                 font=("Georgia",22,"bold")).pack(side="left", padx=(0,12))
        inf=tk.Frame(left, bg=GREEN_DARK); inf.pack(side="left")
        tk.Label(inf, text="SUPERVISION DES OPERATIONS BANCAIRES",
                 bg=GREEN_DARK, fg=FG_HEAD, font=F_TITLE).pack(anchor="w")

        right=tk.Frame(hdr, bg=GREEN_DARK); right.pack(side="right", padx=16, pady=8)
        role=sess.get_role(); nom=sess.get_nom()
        badge_bg=GREEN_MED if role=="admin" else TEAL
        badge=tk.Frame(right, bg=badge_bg, padx=10, pady=4); badge.pack(anchor="e")
        lbl_role="[ADMIN]" if role=="admin" else "[CLIENT]"
        tk.Label(badge, text=f"{lbl_role}  {nom}",
                 bg=badge_bg, fg="#fff", font=F_LABEL_B).pack(side="left")

        tk.Button(right, text="Deconnexion",
                  bg=GREEN_DARK, fg=GREEN_PALE, font=("Segoe UI",8),
                  relief="flat", cursor="hand2", activebackground=GREEN_MED,
                  command=self._deconnexion).pack(anchor="e", pady=(4,0))

        self.lbl_clock=tk.Label(right, text="", bg=GREEN_DARK, fg=GREEN_PALE, font=F_CLOCK)
        self.lbl_clock.pack(anchor="e")
        self._tick()

    def _tick(self):
        self.lbl_clock.config(text=datetime.datetime.now().strftime("%d/%m/%Y   %H:%M:%S"))
        self.after(1000, self._tick)

    def _deconnexion(self):
        sess.clear(); self.destroy(); _show_login()

    # ── Notebook ────────────────────────────────────────

    def _build_notebook(self):
        self.nb=ttk.Notebook(self)
        self.nb.pack(fill="both", expand=True, padx=10, pady=(8,0))

        # Operations (virement + depot + retrait) -> tous
        self.tab_ops=TabOperations(self.nb, self)
        self.nb.add(self.tab_ops, text="   Operations   ")

        if sess.is_admin():
            self.tab_cli=TabClients(self.nb, self)
            self.tab_hist=TabHistorique(self.nb, self)
            self.tab_aud=TabAudit(self.nb, self)
            self.tab_usr=TabUsers(self.nb, self)
            self.nb.add(self.tab_cli,  text="   Clients   ")
            self.nb.add(self.tab_hist, text="   Historique   ")
            self.nb.add(self.tab_aud,  text="   Audit Triggers   ")
            self.nb.add(self.tab_usr,  text="   Utilisateurs   ")
        else:
            self.tab_hist=TabHistorique(self.nb, self)
            self.nb.add(self.tab_hist, text="   Mon Historique   ")

    # ── Status bar ──────────────────────────────────────

    def _build_statusbar(self):
        sb=tk.Frame(self, bg=GREEN_DARK, height=30)
        sb.pack(fill="x", side="bottom"); sb.pack_propagate(False)
        self.v_status=tk.StringVar(
            value=f"Connecte : {sess.get_nom()}  ({sess.get_role()})  |  4 triggers PostgreSQL actifs")
        tk.Label(sb, textvariable=self.v_status,
                 bg=GREEN_DARK, fg=GREEN_PALE, font=F_STATUS).pack(side="left", padx=14, pady=5)
        tk.Label(sb, text="PostgreSQL  |  Sujet 11",
                 bg=GREEN_DARK, fg=GREEN_PALE, font=F_STATUS).pack(side="right", padx=14)

    def set_status(self, msg): self.v_status.set(msg)

    def refresh_all(self):
        self.tab_ops.refresh()
        self.tab_hist.refresh()
        if sess.is_admin():
            self.tab_cli.refresh()
            self.tab_aud.refresh()
            self.tab_usr.refresh()


# ════════════════════════════════════════════════════════
#  FLUX DE DEMARRAGE
# ════════════════════════════════════════════════════════

def _show_login():
    root=tk.Tk(); root.withdraw()
    apply_styles(root)

    # Verifier la connexion PostgreSQL
    try:
        if not test_connection():
            raise ConnectionError("Echec de la connexion.")
    except Exception as e:
        from tkinter import messagebox
        messagebox.showerror("Connexion PostgreSQL impossible",
            f"{e}\n\n"
            "1. Verifiez que PostgreSQL est demarre\n"
            "2. Verifiez db/config.py (host, user, password)\n"
            "3. Creez la base si necessaire :\n"
            "   psql -U postgres -c \"CREATE DATABASE banque_db;\"\n"
            "4. Executez le script SQL :\n"
            "   psql -U postgres -d banque_db -f setup_db.sql\n"
            "5. Relancez l'application",
            parent=root)
        root.destroy(); return

    lw=LoginWindow(root)
    root.wait_window(lw)
    root.destroy()
    if lw.result:
        BankApp().mainloop()

def main():
    _show_login()

if __name__=="__main__":
    main()
