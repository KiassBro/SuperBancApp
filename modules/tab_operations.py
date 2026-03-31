"""
modules/tab_operations.py
Onglet principal des opérations bancaires :
  - Virement (admin et client)
  - Depot    (admin et client sur son compte)
  - Retrait  (admin et client sur son compte)
"""
import tkinter as tk
from tkinter import ttk
from modules.styles import *
from modules.widgets import (Btn, BtnBlue, BtnPurple, BtnGhost, form_combo,
                              MsgSuccess, MsgError, MsgWarning, MsgConfirm)
import modules.client   as cm
import modules.virement as vm
import modules.session  as sess


class TabOperations(tk.Frame):
    def __init__(self, parent, app, **kw):
        super().__init__(parent, bg=BG_ROOT, **kw)
        self.app=app; self._clients=[]; self._build()

    def _build(self):
        # Titre + sous-onglets (Virement / Depot / Retrait)
        hdr=tk.Frame(self, bg=BG_ROOT); hdr.pack(fill="x", padx=PX, pady=(PY,0))
        tk.Label(hdr, text="Operations Bancaires", bg=BG_ROOT, fg=FG_PRIMARY, font=F_SECTION).pack(side="left")

        # 3 cartes côte à côte
        cards_frame=tk.Frame(self, bg=BG_ROOT)
        cards_frame.pack(fill="both", expand=True, padx=PX, pady=PY)

        # ── Carte VIREMENT ────────────────────────────────
        self._build_card_virement(cards_frame)
        # ── Carte DEPOT ───────────────────────────────────
        self._build_card_depot(cards_frame)
        # ── Carte RETRAIT ──────────────────────────────────
        self._build_card_retrait(cards_frame)

    # ════════════════════════
    #  VIREMENT
    # ════════════════════════
    def _build_card_virement(self, parent):
        outer=tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        outer.pack(side="left", fill="both", expand=True, padx=(0,6))
        card=tk.Frame(outer, bg=BG_CARD); card.pack(fill="both", expand=True)

        tk.Frame(card, bg=GREEN_DARK, height=6).pack(fill="x")
        tk.Label(card, text="Virement", bg=BG_CARD, fg=GREEN_DARK, font=F_SECTION).pack(pady=(12,4))
        tk.Label(card, text="Transferer de l'argent vers un autre compte",
                 bg=BG_CARD, fg=FG_MUTED, font=("Segoe UI",8)).pack()

        body=tk.Frame(card, bg=BG_CARD); body.pack(fill="both", expand=True, padx=20, pady=12)

        # Formule
        fi=tk.Frame(body, bg="#E8F5EE", pady=5); fi.pack(fill="x", pady=(0,12))
        tk.Label(fi, text="  Nouveau solde = Ancien solde - Montant",
                 bg="#E8F5EE", fg=GREEN_DARK, font=("Segoe UI",8,"italic")).pack(side="left", padx=8)

        self.v_vsrc=tk.StringVar(); self.v_vdest=tk.StringVar(); self.v_vmont=tk.StringVar()
        self._cb_vsrc=form_combo(body,"Compte Source :",self.v_vsrc,[],bg=BG_CARD,width=36,callback=self._on_vsrc)
        self.lbl_vsrc=tk.Label(body,text="",bg=BG_CARD,fg=GREEN_MED,font=("Consolas",9,"italic")); self.lbl_vsrc.pack(anchor="w",pady=(0,8))
        self._cb_vdest=form_combo(body,"Compte Destination :",self.v_vdest,[],bg=BG_CARD,width=36,callback=self._on_vdest)
        self.lbl_vdest=tk.Label(body,text="",bg=BG_CARD,fg=TEAL,font=("Consolas",9,"italic")); self.lbl_vdest.pack(anchor="w",pady=(0,8))
        tk.Label(body,text="Montant (Ar) :",bg=BG_CARD,fg=FG_SECONDARY,font=F_LABEL).pack(anchor="w")
        ttk.Entry(body,textvariable=self.v_vmont,width=24,font=F_MONO).pack(anchor="w",pady=(2,10),ipady=5)
        self.v_vmont.trace("w",lambda *_: self._apercu_virement())
        self.lbl_vapercu=tk.Label(body,text="",bg="#F0FAF4",fg=GREEN_DARK,font=("Segoe UI",8),wraplength=280,justify="left",pady=4,padx=8)
        self.lbl_vapercu.pack(fill="x",pady=(0,10))
        tk.Frame(body,bg=BORDER,height=1).pack(fill="x",pady=(0,10))
        br=tk.Frame(body,bg=BG_CARD); br.pack(fill="x")
        BtnGhost(br,text="Reset",command=self._reset_virement).pack(side="left")
        Btn(br,text="Valider Virement",command=self._valider_virement).pack(side="right",ipadx=6,ipady=3)

    # ════════════════════════
    #  DÉPÔT
    # ════════════════════════
    def _build_card_depot(self, parent):
        outer=tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        outer.pack(side="left", fill="both", expand=True, padx=6)
        card=tk.Frame(outer, bg=BG_CARD); card.pack(fill="both", expand=True)

        tk.Frame(card, bg=BLUE, height=6).pack(fill="x")
        tk.Label(card, text="Depot", bg=BG_CARD, fg=BLUE, font=F_SECTION).pack(pady=(12,4))
        tk.Label(card, text="Ajouter de l'argent sur un compte",
                 bg=BG_CARD, fg=FG_MUTED, font=("Segoe UI",8)).pack()

        body=tk.Frame(card, bg=BG_CARD); body.pack(fill="both", expand=True, padx=20, pady=12)

        fi=tk.Frame(body, bg="#DDEEFF", pady=5); fi.pack(fill="x", pady=(0,12))
        tk.Label(fi, text="  Nouveau solde = Ancien solde + Montant",
                 bg="#DDEEFF", fg=BLUE, font=("Segoe UI",8,"italic")).pack(side="left", padx=8)

        self.v_dcpte=tk.StringVar(); self.v_dmont=tk.StringVar()
        self._cb_dcpte=form_combo(body,"Compte :",self.v_dcpte,[],bg=BG_CARD,width=36,callback=self._on_dcpte)
        self.lbl_dcpte=tk.Label(body,text="",bg=BG_CARD,fg=BLUE,font=("Consolas",9,"italic")); self.lbl_dcpte.pack(anchor="w",pady=(0,8))
        tk.Label(body,text="Montant a deposer (Ar) :",bg=BG_CARD,fg=FG_SECONDARY,font=F_LABEL).pack(anchor="w")
        ttk.Entry(body,textvariable=self.v_dmont,width=24,font=F_MONO).pack(anchor="w",pady=(2,10),ipady=5)
        self.v_dmont.trace("w",lambda *_: self._apercu_depot())
        self.lbl_dapercu=tk.Label(body,text="",bg="#DDEEFF",fg=BLUE_DARK,font=("Segoe UI",8),wraplength=280,justify="left",pady=4,padx=8)
        self.lbl_dapercu.pack(fill="x",pady=(0,10))
        tk.Frame(body,bg=BORDER,height=1).pack(fill="x",pady=(0,10))
        br=tk.Frame(body,bg=BG_CARD); br.pack(fill="x")
        BtnGhost(br,text="Reset",command=self._reset_depot).pack(side="left")
        BtnBlue(br,text="Valider Depot",command=self._valider_depot).pack(side="right",ipadx=6,ipady=3)

    # ════════════════════════
    #  RETRAIT
    # ════════════════════════
    def _build_card_retrait(self, parent):
        outer=tk.Frame(parent, bg=BORDER, padx=1, pady=1)
        outer.pack(side="left", fill="both", expand=True, padx=(6,0))
        card=tk.Frame(outer, bg=BG_CARD); card.pack(fill="both", expand=True)

        tk.Frame(card, bg=PURPLE, height=6).pack(fill="x")
        tk.Label(card, text="Retrait", bg=BG_CARD, fg=PURPLE, font=F_SECTION).pack(pady=(12,4))
        tk.Label(card, text="Retirer de l'argent d'un compte",
                 bg=BG_CARD, fg=FG_MUTED, font=("Segoe UI",8)).pack()

        body=tk.Frame(card, bg=BG_CARD); body.pack(fill="both", expand=True, padx=20, pady=12)

        fi=tk.Frame(body, bg="#F5E6FF", pady=5); fi.pack(fill="x", pady=(0,12))
        tk.Label(fi, text="  Nouveau solde = Ancien solde - Montant",
                 bg="#F5E6FF", fg=PURPLE, font=("Segoe UI",8,"italic")).pack(side="left", padx=8)

        self.v_rcpte=tk.StringVar(); self.v_rmont=tk.StringVar()
        self._cb_rcpte=form_combo(body,"Compte :",self.v_rcpte,[],bg=BG_CARD,width=36,callback=self._on_rcpte)
        self.lbl_rcpte=tk.Label(body,text="",bg=BG_CARD,fg=PURPLE,font=("Consolas",9,"italic")); self.lbl_rcpte.pack(anchor="w",pady=(0,8))
        tk.Label(body,text="Montant a retirer (Ar) :",bg=BG_CARD,fg=FG_SECONDARY,font=F_LABEL).pack(anchor="w")
        ttk.Entry(body,textvariable=self.v_rmont,width=24,font=F_MONO).pack(anchor="w",pady=(2,10),ipady=5)
        self.v_rmont.trace("w",lambda *_: self._apercu_retrait())
        self.lbl_rapercu=tk.Label(body,text="",bg="#F5E6FF",fg=PURPLE_DARK,font=("Segoe UI",8),wraplength=280,justify="left",pady=4,padx=8)
        self.lbl_rapercu.pack(fill="x",pady=(0,10))
        tk.Frame(body,bg=BORDER,height=1).pack(fill="x",pady=(0,10))
        br=tk.Frame(body,bg=BG_CARD); br.pack(fill="x")
        BtnGhost(br,text="Reset",command=self._reset_retrait).pack(side="left")
        BtnPurple(br,text="Valider Retrait",command=self._valider_retrait).pack(side="right",ipadx=6,ipady=3)

    # ── helpers ──────────────────────────────────────────

    def _get_client(self, display):
        if not display: return None
        nc=display.split("—")[0].strip()
        return next((c for c in self._clients if c["n_compte"]==nc), None)

    # ── Virement callbacks ───────────────────────────────

    def _on_vsrc(self):
        c=self._get_client(self.v_vsrc.get())
        self.lbl_vsrc.config(text=f"  Solde : {c['solde']:,.2f} Ar" if c else "", fg=GREEN_DARK)
        self._apercu_virement()

    def _on_vdest(self):
        c=self._get_client(self.v_vdest.get())
        self.lbl_vdest.config(text=f"  Solde : {c['solde']:,.2f} Ar" if c else "", fg=TEAL)
        self._apercu_virement()

    def _apercu_virement(self):
        src=self._get_client(self.v_vsrc.get()); dest=self._get_client(self.v_vdest.get())
        try: m=float(self.v_vmont.get())
        except: self.lbl_vapercu.config(text=""); return
        if src and dest and m>0:
            ns=src["solde"]-m; nd=dest["solde"]+m
            col=RED if ns<0 else GREEN_DARK
            self.lbl_vapercu.config(text=f"  {src['nomclient']} : {src['solde']:,.2f} -> {ns:,.2f}\n  {dest['nomclient']} : {dest['solde']:,.2f} -> {nd:,.2f}",fg=col,bg="#F0FAF4")
        else: self.lbl_vapercu.config(text="")

    def _valider_virement(self):
        src=self._get_client(self.v_vsrc.get()); dest=self._get_client(self.v_vdest.get())
        if not src: MsgWarning(self,"Selectionnez le compte source.","Manquant"); return
        if not dest: MsgWarning(self,"Selectionnez le compte destination.","Manquant"); return
        if src["n_compte"]==dest["n_compte"]: MsgWarning(self,"Comptes doivent etre differents.","Invalide"); return
        try: m=float(self.v_vmont.get())
        except: MsgError(self,"Montant invalide.","Erreur"); return
        if not MsgConfirm(self,f"Virement de {m:,.2f} Ar\nDe : {src['nomclient']}\nVers : {dest['nomclient']}","Confirmer").ask(): return
        try:
            nv=vm.effectuer_virement(src["n_compte"],dest["n_compte"],m)
            MsgSuccess(self,f"Virement n{nv} effectue !\n{m:,.2f} Ar\n{src['nomclient']} -> {dest['nomclient']}","Succes")
            self.app.set_status(f"Virement n{nv} : {m:,.2f} Ar | {src['n_compte']} -> {dest['n_compte']}")
            self._reset_virement(); self.refresh(); self.app.refresh_all()
        except (ValueError,RuntimeError) as e: MsgError(self,str(e),"Refuse")

    def _reset_virement(self):
        if not sess.is_client(): self.v_vsrc.set(""); self.lbl_vsrc.config(text="")
        self.v_vdest.set(""); self.v_vmont.set(""); self.lbl_vdest.config(text=""); self.lbl_vapercu.config(text="")

    # ── Depot callbacks ──────────────────────────────────

    def _on_dcpte(self):
        c=self._get_client(self.v_dcpte.get())
        self.lbl_dcpte.config(text=f"  Solde actuel : {c['solde']:,.2f} Ar" if c else "", fg=BLUE)
        self._apercu_depot()

    def _apercu_depot(self):
        c=self._get_client(self.v_dcpte.get())
        try: m=float(self.v_dmont.get())
        except: self.lbl_dapercu.config(text=""); return
        if c and m>0:
            self.lbl_dapercu.config(text=f"  {c['nomclient']} : {c['solde']:,.2f} -> {c['solde']+m:,.2f} Ar",fg=BLUE_DARK,bg="#DDEEFF")
        else: self.lbl_dapercu.config(text="")

    def _valider_depot(self):
        c=self._get_client(self.v_dcpte.get())
        if not c: MsgWarning(self,"Selectionnez un compte.","Manquant"); return
        try: m=float(self.v_dmont.get())
        except: MsgError(self,"Montant invalide.","Erreur"); return
        if not MsgConfirm(self,f"Deposer {m:,.2f} Ar sur le compte\n{c['n_compte']} ({c['nomclient']}) ?","Confirmer depot").ask(): return
        try:
            nv=vm.effectuer_depot(c["n_compte"],m)
            MsgSuccess(self,f"Depot n{nv} effectue !\n{m:,.2f} Ar deposes sur {c['nomclient']}","Depot reussi")
            self.app.set_status(f"Depot n{nv} : +{m:,.2f} Ar sur {c['n_compte']}")
            self._reset_depot(); self.refresh(); self.app.refresh_all()
        except (ValueError,RuntimeError) as e: MsgError(self,str(e),"Refuse")

    def _reset_depot(self):
        if not sess.is_client(): self.v_dcpte.set(""); self.lbl_dcpte.config(text="")
        self.v_dmont.set(""); self.lbl_dapercu.config(text="")

    # ── Retrait callbacks ────────────────────────────────

    def _on_rcpte(self):
        c=self._get_client(self.v_rcpte.get())
        self.lbl_rcpte.config(text=f"  Solde actuel : {c['solde']:,.2f} Ar" if c else "", fg=PURPLE)
        self._apercu_retrait()

    def _apercu_retrait(self):
        c=self._get_client(self.v_rcpte.get())
        try: m=float(self.v_rmont.get())
        except: self.lbl_rapercu.config(text=""); return
        if c and m>0:
            ns=c["solde"]-m
            col=RED if ns<0 else PURPLE_DARK
            self.lbl_rapercu.config(text=f"  {c['nomclient']} : {c['solde']:,.2f} -> {ns:,.2f} Ar",fg=col,bg="#F5E6FF")
        else: self.lbl_rapercu.config(text="")

    def _valider_retrait(self):
        c=self._get_client(self.v_rcpte.get())
        if not c: MsgWarning(self,"Selectionnez un compte.","Manquant"); return
        try: m=float(self.v_rmont.get())
        except: MsgError(self,"Montant invalide.","Erreur"); return
        if not MsgConfirm(self,f"Retirer {m:,.2f} Ar du compte\n{c['n_compte']} ({c['nomclient']}) ?","Confirmer retrait").ask(): return
        try:
            nv=vm.effectuer_retrait(c["n_compte"],m)
            MsgSuccess(self,f"Retrait n{nv} effectue !\n{m:,.2f} Ar retires de {c['nomclient']}","Retrait reussi")
            self.app.set_status(f"Retrait n{nv} : -{m:,.2f} Ar sur {c['n_compte']}")
            self._reset_retrait(); self.refresh(); self.app.refresh_all()
        except (ValueError,RuntimeError) as e: MsgError(self,str(e),"Refuse")

    def _reset_retrait(self):
        if not sess.is_client(): self.v_rcpte.set(""); self.lbl_rcpte.config(text="")
        self.v_rmont.set(""); self.lbl_rapercu.config(text="")

    # ── Refresh global ───────────────────────────────────

    def refresh(self):
        self._clients=cm.get_all_clients()
        all_opts=[f"{c['n_compte']}  —  {c['nomclient']}  ({c['solde']:,.2f} Ar)" for c in self._clients]

        if sess.is_client():
            nc=sess.get_n_compte()
            own=[o for o in all_opts if o.startswith(nc)]
            others=[o for o in all_opts if not o.startswith(nc)]
            # Virement : source=own, dest=others
            self._cb_vsrc["values"]=own; self._cb_vdest["values"]=others
            if own and not self.v_vsrc.get(): self.v_vsrc.set(own[0]); self._on_vsrc()
            # Depot et Retrait : seulement son propre compte
            self._cb_dcpte["values"]=own; self._cb_rcpte["values"]=own
            if own and not self.v_dcpte.get(): self.v_dcpte.set(own[0]); self._on_dcpte()
            if own and not self.v_rcpte.get(): self.v_rcpte.set(own[0]); self._on_rcpte()
        else:
            for cb in (self._cb_vsrc,self._cb_vdest,self._cb_dcpte,self._cb_rcpte):
                cb["values"]=all_opts
