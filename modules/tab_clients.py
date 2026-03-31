"""
modules/tab_clients.py — Onglet Gestion des Clients (admin)
"""
import tkinter as tk
from tkinter import ttk
from modules.styles import *
from modules.widgets import (Btn, BtnDanger, BtnGhost, BtnOrange, StatCard,
                              make_tree, form_field, MsgSuccess, MsgError, MsgWarning, MsgConfirm)
import modules.client as cm

class TabClients(tk.Frame):
    def __init__(self, parent, app, **kw):
        super().__init__(parent, bg=BG_ROOT, **kw); self.app=app; self._build()

    def _build(self):
        hdr=tk.Frame(self, bg=BG_ROOT); hdr.pack(fill="x", padx=PX, pady=(PY,0))
        tk.Label(hdr, text="Gestion des Clients", bg=BG_ROOT, fg=FG_PRIMARY, font=F_SECTION).pack(side="left")
        BtnGhost(hdr, text="Actualiser", command=self.refresh).pack(side="right")

        sr=tk.Frame(self, bg=BG_ROOT); sr.pack(fill="x", padx=PX, pady=PY)
        self.sc_n=StatCard(sr,"Clients",icon="N",color=GREEN_DARK)
        self.sc_t=StatCard(sr,"Solde total (Ar)",icon="$",color=TEAL)
        self.sc_m=StatCard(sr,"Solde moyen (Ar)",icon="~",color=BLUE)
        for sc in (self.sc_n,self.sc_t,self.sc_m): sc.pack(side="left",expand=True,fill="both",padx=4,ipadx=4)

        body=tk.Frame(self, bg=BG_ROOT); body.pack(fill="both", expand=True, padx=PX, pady=PY)
        self.tv,tvf=make_tree(body,("n_compte","nomclient","solde"),
            {"n_compte":"N Compte","nomclient":"Nom Client","solde":"Solde (Ar)"},
            {"n_compte":130,"nomclient":310,"solde":180},height=15)
        tvf.pack(side="left", fill="both", expand=True)

        pnl=tk.Frame(body, bg=BG_CARD, width=295); pnl.pack(side="right", fill="y", padx=(12,0)); pnl.pack_propagate(False)
        tk.Frame(pnl, bg=GREEN_DARK, height=42).pack(fill="x")
        tk.Label(pnl.winfo_children()[0], text="  Nouveau Client", bg=GREEN_DARK, fg=FG_HEAD, font=F_LABEL_B).pack(side="left", pady=10)

        form=tk.Frame(pnl, bg=BG_CARD); form.pack(fill="both", expand=True, padx=16, pady=10)
        self.v_nc=tk.StringVar(); self.v_nom=tk.StringVar(); self.v_sol=tk.StringVar(value="0")

        tk.Label(form, text="N Compte (auto) :", bg=BG_CARD, fg=FG_SECONDARY, font=F_LABEL).pack(anchor="w")
        nr=tk.Frame(form, bg=BG_CARD); nr.pack(fill="x", pady=(2,10))
        ttk.Entry(nr, textvariable=self.v_nc, width=14, state="readonly", font=F_INPUT).pack(side="left", ipady=5)
        BtnGhost(nr, text="R", command=self._refresh_num).pack(side="left", padx=(8,0))

        form_field(form, "Nom complet :", self.v_nom, bg=BG_CARD)
        form_field(form, "Solde initial (Ar) :", self.v_sol, bg=BG_CARD)
        Btn(form, text="Enregistrer", command=self._ajouter).pack(fill="x", pady=(4,2))

        tk.Frame(pnl, bg=BORDER, height=1).pack(fill="x", padx=16, pady=8)
        act=tk.Frame(pnl, bg=BG_CARD); act.pack(fill="x", padx=16)
        tk.Label(act, text="Client selectionne :", bg=BG_CARD, fg=FG_MUTED, font=F_STAT_L).pack(anchor="w", pady=(0,6))
        BtnOrange(act, text="Modifier", command=self._ouvrir_modif).pack(fill="x", pady=2)
        BtnDanger(act, text="Supprimer", command=self._supprimer).pack(fill="x", pady=2)
        self._refresh_num()

    def _refresh_num(self):
        try: self.v_nc.set(cm.get_next_numero())
        except: self.v_nc.set("C001")

    def _get_sel(self):
        sel=self.tv.selection()
        return self.tv.item(sel[0])["values"] if sel else None

    def _ajouter(self):
        nc=self.v_nc.get().strip(); nom=self.v_nom.get().strip()
        try: sol=float(self.v_sol.get().strip() or "0")
        except: MsgError(self,"Solde invalide.","Erreur"); return
        try:
            cm.ajouter_client(nc,nom,sol)
            MsgSuccess(self,f"Client '{nom}' ajoute.\nN Compte : {nc}","Client ajoute")
            self.app.set_status(f"Client '{nom}' ({nc}) ajoute.")
            self.v_nom.set(""); self.v_sol.set("0"); self._refresh_num(); self.refresh()
        except (ValueError,RuntimeError) as e: MsgError(self,str(e),"Erreur")

    def _ouvrir_modif(self):
        vals=self._get_sel()
        if not vals: MsgWarning(self,"Selectionnez un client.","Aucune selection"); return
        FenetreModifClient(self, self.app, vals[0], vals[1], float(str(vals[2]).replace(",","")))

    def _supprimer(self):
        vals=self._get_sel()
        if not vals: MsgWarning(self,"Selectionnez un client.","Aucune selection"); return
        if MsgConfirm(self,f"Supprimer le client '{vals[1]}' ({vals[0]}) ?","Confirmer").ask():
            try:
                cm.supprimer_client(vals[0])
                self.app.set_status(f"Client '{vals[0]}' supprime."); self.refresh()
            except (ValueError,RuntimeError) as e: MsgError(self,str(e),"Erreur")

    def refresh(self):
        for r in self.tv.get_children(): self.tv.delete(r)
        for i,c in enumerate(cm.get_all_clients()):
            tag=("neg",) if c["solde"]<0 else (("alt",) if i%2 else ())
            self.tv.insert("","end",values=(c["n_compte"],c["nomclient"],f"{c['solde']:,.2f}"),tags=tag)
        s=cm.get_stats_clients(); self.sc_n.set(s["nb"]); self.sc_t.set(f"{s['total']:,.0f}"); self.sc_m.set(f"{s['moyen']:,.0f}")


class FenetreModifClient(tk.Toplevel):
    def __init__(self, parent, app, n_compte, nomclient, solde):
        super().__init__(parent); self.app=app; self.parent=parent; self.n_compte=n_compte
        self.title(f"Modifier — {n_compte}"); self.geometry("460x360"); self.configure(bg=BG_CARD)
        self.resizable(False,False); self.grab_set(); self.transient(parent)
        self.update_idletasks()
        px=parent.winfo_rootx()+(parent.winfo_width()-460)//2
        py=parent.winfo_rooty()+(parent.winfo_height()-360)//2
        self.geometry(f"+{max(px,0)}+{max(py,0)}")
        self._build(n_compte,nomclient,solde)

    def _build(self, nc, nom, solde):
        hdr=tk.Frame(self, bg=ORANGE, height=50); hdr.pack(fill="x"); hdr.pack_propagate(False)
        tk.Label(hdr, text="  Modifier le Client", bg=ORANGE, fg="#fff", font=F_SECTION).pack(side="left", padx=16, pady=12)
        tk.Label(hdr, text=nc, bg=ORANGE, fg="#fff4e0", font=("Consolas",11,"bold")).pack(side="right", padx=16)
        body=tk.Frame(self, bg=BG_CARD); body.pack(fill="both", expand=True, padx=28, pady=18)
        info=tk.Frame(body, bg=BG_SIDEBAR, pady=8); info.pack(fill="x", pady=(0,16))
        tk.Label(info, text=f"  N Compte : {nc}", bg=BG_SIDEBAR, fg=GREEN_DARK, font=F_LABEL_B).pack(side="left", padx=10)
        tk.Label(info, text="(non modifiable)", bg=BG_SIDEBAR, fg=FG_MUTED, font=("Segoe UI",8,"italic")).pack(side="left")
        self.v_nom=tk.StringVar(value=nom); self.v_sol=tk.StringVar(value=str(solde))
        form_field(body,"Nom complet :",self.v_nom,bg=BG_CARD,width=36)
        form_field(body,"Solde (Ar) :",self.v_sol,bg=BG_CARD,width=36)
        tk.Frame(body, bg=BORDER, height=1).pack(fill="x", pady=(8,14))
        row=tk.Frame(body, bg=BG_CARD); row.pack(anchor="e")
        BtnGhost(row, text="  Annuler  ", command=self.destroy).pack(side="left", padx=(0,10))
        BtnOrange(row, text="Enregistrer", command=self._save).pack(side="left")

    def _save(self):
        nom=self.v_nom.get().strip()
        try: sol=float(self.v_sol.get().strip())
        except: MsgError(self,"Solde invalide.","Erreur"); return
        try:
            cm.modifier_client(self.n_compte,nom,sol)
            MsgSuccess(self,f"Client '{nom}' mis a jour.","Modification enregistree")
            self.app.set_status(f"Client '{self.n_compte}' modifie.")
            self.parent.refresh(); self.destroy()
        except (ValueError,RuntimeError) as e: MsgError(self,str(e),"Erreur")
