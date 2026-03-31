"""
modules/tab_users.py — Gestion des utilisateurs (admin uniquement)
"""
import tkinter as tk
from tkinter import ttk
from modules.styles import *
from modules.widgets import (Btn, BtnDanger, BtnGhost, BtnOrange,
                              make_tree, form_field, form_combo,
                              MsgSuccess, MsgError, MsgWarning, MsgConfirm)
import modules.auth   as auth_mod
import modules.client as cli_mod

class TabUsers(tk.Frame):
    def __init__(self, parent, app, **kw):
        super().__init__(parent, bg=BG_ROOT, **kw); self.app=app; self._build()

    def _build(self):
        hdr=tk.Frame(self,bg=BG_ROOT); hdr.pack(fill="x",padx=PX,pady=(PY,0))
        tk.Label(hdr,text="Gestion des Utilisateurs",bg=BG_ROOT,fg=FG_PRIMARY,font=F_SECTION).pack(side="left")
        tk.Label(hdr,text="(Acces reserve a l'administrateur)",bg=BG_ROOT,fg=FG_MUTED,font=("Segoe UI",8,"italic")).pack(side="left",padx=10)
        BtnGhost(hdr,text="Actualiser",command=self.refresh).pack(side="right")

        body=tk.Frame(self,bg=BG_ROOT); body.pack(fill="both",expand=True,padx=PX,pady=PY)

        cols=("id_user","login","role","n_compte","nom_affiche")
        hdrs={"id_user":"ID","login":"Login","role":"Role","n_compte":"N Compte lie","nom_affiche":"Nom affiche"}
        wids={"id_user":50,"login":140,"role":110,"n_compte":130,"nom_affiche":230}
        self.tv,tvf=make_tree(body,cols,hdrs,wids,height=11)
        tvf.pack(side="left",fill="both",expand=True)

        pnl=tk.Frame(body,bg=BG_CARD,width=300); pnl.pack(side="right",fill="y",padx=(12,0)); pnl.pack_propagate(False)
        ph=tk.Frame(pnl,bg=GREEN_DARK); ph.pack(fill="x")
        tk.Label(ph,text="  Nouvel Utilisateur",bg=GREEN_DARK,fg=FG_HEAD,font=F_LABEL_B).pack(side="left",padx=14,pady=10)

        form=tk.Frame(pnl,bg=BG_CARD); form.pack(fill="both",expand=True,padx=16,pady=10)
        self.v_login=tk.StringVar(); self.v_pwd=tk.StringVar(); self.v_pwd2=tk.StringVar()
        self.v_nom=tk.StringVar(); self.v_role=tk.StringVar(value="client"); self.v_compte=tk.StringVar()

        form_field(form,"Login :",self.v_login,bg=BG_CARD)

        tk.Label(form,text="Mot de passe :",bg=BG_CARD,fg=FG_SECONDARY,font=F_LABEL).pack(anchor="w")
        ttk.Entry(form,textvariable=self.v_pwd,show="*",width=28).pack(fill="x",pady=(2,10),ipady=5)
        tk.Label(form,text="Confirmer mot de passe :",bg=BG_CARD,fg=FG_SECONDARY,font=F_LABEL).pack(anchor="w")
        ttk.Entry(form,textvariable=self.v_pwd2,show="*",width=28).pack(fill="x",pady=(2,10),ipady=5)

        form_field(form,"Nom affiche :",self.v_nom,bg=BG_CARD)
        form_combo(form,"Role :",self.v_role,values=["admin","client"],bg=BG_CARD,callback=self._on_role)

        self.lbl_cpte=tk.Label(form,text="N Compte lie :",bg=BG_CARD,fg=FG_SECONDARY,font=F_LABEL)
        self.lbl_cpte.pack(anchor="w")
        self.cb_cpte=ttk.Combobox(form,textvariable=self.v_compte,width=28,state="readonly",font=F_INPUT)
        self.cb_cpte.pack(fill="x",pady=(2,10),ipady=5)

        Btn(form,text="Creer l'utilisateur",command=self._ajouter).pack(fill="x",pady=(4,2))
        tk.Frame(pnl,bg=BORDER,height=1).pack(fill="x",padx=16,pady=8)

        act=tk.Frame(pnl,bg=BG_CARD); act.pack(fill="x",padx=16)
        tk.Label(act,text="Utilisateur selectionne :",bg=BG_CARD,fg=FG_MUTED,font=F_STAT_L).pack(anchor="w",pady=(0,6))
        BtnOrange(act,text="Changer mot de passe",command=self._changer_pwd).pack(fill="x",pady=2)
        BtnDanger(act,text="Supprimer",command=self._supprimer).pack(fill="x",pady=2)

    def _on_role(self):
        if self.v_role.get()=="client":
            self.lbl_cpte.pack(anchor="w"); self.cb_cpte.pack(fill="x",pady=(2,10),ipady=5)
        else:
            self.v_compte.set(""); self.lbl_cpte.pack_forget(); self.cb_cpte.pack_forget()

    def _ajouter(self):
        login=self.v_login.get().strip(); pwd=self.v_pwd.get(); pwd2=self.v_pwd2.get()
        nom=self.v_nom.get().strip(); role=self.v_role.get()
        compte_raw=self.v_compte.get()
        compte=compte_raw.split("—")[0].strip() if compte_raw else None
        if not login or not pwd or not nom:
            MsgWarning(self,"Login, mot de passe et nom sont obligatoires.","Champs manquants"); return
        if pwd!=pwd2:
            MsgError(self,"Les mots de passe ne correspondent pas.","Erreur"); return
        if len(pwd)<4:
            MsgWarning(self,"Minimum 4 caracteres.","Mot de passe trop court"); return
        if role=="client" and not compte:
            MsgWarning(self,"Un client doit etre lie a un compte bancaire.","Compte manquant"); return
        try:
            auth_mod.ajouter_user(login,pwd,role,compte or None,nom)
            MsgSuccess(self,f"Utilisateur '{login}' cree avec succes.\nRole : {role}","Cree")
            self.v_login.set(""); self.v_pwd.set(""); self.v_pwd2.set(""); self.v_nom.set(""); self.v_compte.set("")
            self.refresh()
        except (ValueError,RuntimeError) as e: MsgError(self,str(e),"Erreur")

    def _changer_pwd(self):
        sel=self.tv.selection()
        if not sel: MsgWarning(self,"Selectionnez un utilisateur.","Aucune selection"); return
        vals=self.tv.item(sel[0])["values"]; id_user,login_sel=vals[0],vals[1]
        win=tk.Toplevel(self); win.title(f"Mot de passe — {login_sel}")
        win.geometry("400x255"); win.configure(bg=BG_CARD); win.resizable(False,False)
        win.grab_set(); win.transient(self)
        tk.Frame(win,bg=ORANGE,height=5).pack(fill="x")
        body=tk.Frame(win,bg=BG_CARD); body.pack(fill="both",expand=True,padx=28,pady=18)
        tk.Label(body,text=f"Nouveau mot de passe pour '{login_sel}'",bg=BG_CARD,fg=FG_PRIMARY,font=F_LABEL_B).pack(anchor="w",pady=(0,12))
        v_p1=tk.StringVar(); v_p2=tk.StringVar()
        tk.Label(body,text="Nouveau mot de passe :",bg=BG_CARD,fg=FG_SECONDARY,font=F_LABEL).pack(anchor="w")
        ttk.Entry(body,textvariable=v_p1,show="*",width=30).pack(fill="x",pady=(2,10),ipady=5)
        tk.Label(body,text="Confirmer :",bg=BG_CARD,fg=FG_SECONDARY,font=F_LABEL).pack(anchor="w")
        ttk.Entry(body,textvariable=v_p2,show="*",width=30).pack(fill="x",pady=(2,14),ipady=5)
        def save():
            p1,p2=v_p1.get(),v_p2.get()
            if p1!=p2: MsgError(win,"Mots de passe differents.","Erreur"); return
            if len(p1)<4: MsgWarning(win,"Minimum 4 caracteres.","Trop court"); return
            try:
                auth_mod.modifier_password(id_user,p1)
                MsgSuccess(win,f"Mot de passe de '{login_sel}' modifie.","Succes"); win.destroy()
            except RuntimeError as e: MsgError(win,str(e),"Erreur")
        row=tk.Frame(body,bg=BG_CARD); row.pack(anchor="e")
        BtnGhost(row,text="  Annuler  ",command=win.destroy).pack(side="left",padx=(0,8))
        BtnOrange(row,text="Enregistrer",command=save).pack(side="left")

    def _supprimer(self):
        sel=self.tv.selection()
        if not sel: MsgWarning(self,"Selectionnez un utilisateur.","Aucune selection"); return
        vals=self.tv.item(sel[0])["values"]; id_user,login_sel=vals[0],vals[1]
        if login_sel=="admin":
            MsgError(self,"Impossible de supprimer le compte admin principal.","Refuse"); return
        if MsgConfirm(self,f"Supprimer l'utilisateur '{login_sel}' ?","Confirmer").ask():
            try:
                auth_mod.supprimer_user(id_user)
                self.app.set_status(f"Utilisateur '{login_sel}' supprime."); self.refresh()
            except RuntimeError as e: MsgError(self,str(e),"Erreur")

    def refresh(self):
        clients=cli_mod.get_all_clients()
        self.cb_cpte["values"]=[f"{c['n_compte']} — {c['nomclient']}" for c in clients]
        for r in self.tv.get_children(): self.tv.delete(r)
        for u in auth_mod.get_all_users():
            icon="[A]" if u["role"]=="admin" else "[C]"
            self.tv.insert("","end",values=(u["id_user"],u["login"],f"{icon} {u['role']}",u["n_compte"],u["nom_affiche"]),tags=(u["role"],))
