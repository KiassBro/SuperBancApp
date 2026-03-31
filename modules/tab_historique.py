"""
modules/tab_historique.py — Historique de toutes les operations
"""
import tkinter as tk
from modules.styles import *
from modules.widgets import (Btn, BtnDanger, BtnOrange, BtnGhost, make_tree,
                              MsgSuccess, MsgError, MsgWarning, MsgConfirm, MsgInput)
import modules.virement as vm
import modules.session  as sess

class TabHistorique(tk.Frame):
    def __init__(self, parent, app, **kw):
        super().__init__(parent, bg=BG_ROOT, **kw); self.app=app; self._build()

    def _build(self):
        hdr=tk.Frame(self, bg=BG_ROOT); hdr.pack(fill="x", padx=PX, pady=(PY,0))
        tk.Label(hdr, text="Historique des Operations", bg=BG_ROOT, fg=FG_PRIMARY, font=F_SECTION).pack(side="left")

        tb=tk.Frame(self, bg=BG_SIDEBAR); tb.pack(fill="x", padx=PX, pady=(PY,0))
        tk.Label(tb,text="  Filtrer :",bg=BG_SIDEBAR,fg=FG_SECONDARY,font=F_LABEL).pack(side="left",pady=10)
        self.v_f=tk.StringVar()
        import tkinter.ttk as ttk
        ttk.Entry(tb,textvariable=self.v_f,width=16).pack(side="left",padx=6,pady=10,ipady=3)
        Btn(tb,text="Filtrer",command=self.refresh,padx=8,pady=3).pack(side="left",pady=10)
        BtnGhost(tb,text="Tout",command=lambda:[self.v_f.set(""),self.refresh()]).pack(side="left",padx=6,pady=10)
        if sess.is_admin():
            tk.Frame(tb,bg=BORDER,width=1).pack(side="left",fill="y",padx=8,pady=6)
            BtnOrange(tb,text="Modifier montant",command=self._modifier).pack(side="left",pady=10)
            BtnDanger(tb,text="Supprimer",command=self._supprimer).pack(side="left",padx=8,pady=10)
        BtnGhost(tb,text="Actualiser",command=self.refresh).pack(side="right",padx=10,pady=10)

        leg=tk.Frame(self, bg=BG_ROOT); leg.pack(fill="x", padx=PX, pady=4)
        for txt,bg,fg in [(" Virement ",INS_BG,INS_FG),(" Depot ",DEP_BG,DEP_FG),
                           (" Retrait ",RET_BG,RET_FG),(" Modification ",UPD_BG,UPD_FG),(" Suppression ",DEL_BG,DEL_FG)]:
            tk.Label(leg,text=txt,bg=bg,fg=fg,font=("Segoe UI",8,"bold"),padx=8,pady=3).pack(side="left",padx=3)

        cols=("n_virement","type_action","date_virement","n_compte","nomclient","n_compte_dest","montant_ancien","montant_nouv")
        hdrs={"n_virement":"N Op","type_action":"Type","date_virement":"Date/Heure",
              "n_compte":"Cpte","nomclient":"Client","n_compte_dest":"Cpte Dest",
              "montant_ancien":"Anc. Solde (Ar)","montant_nouv":"Montant (Ar)"}
        wids={"n_virement":65,"type_action":100,"date_virement":155,"n_compte":80,
              "nomclient":140,"n_compte_dest":80,"montant_ancien":130,"montant_nouv":130}
        self.tv,tvf=make_tree(self,cols,hdrs,wids,height=18)
        tvf.pack(fill="both",expand=True,padx=PX,pady=(4,PY))

    def _get_sel(self):
        sel=self.tv.selection()
        return self.tv.item(sel[0])["values"] if sel else None

    TAG={"virement":"virement","depot":"depot","retrait":"retrait","modification":"upd","suppression":"del"}

    def _supprimer(self):
        vals=self._get_sel()
        if not vals: MsgWarning(self,"Selectionnez une operation.","Aucune selection"); return
        nv=vals[0]
        if MsgConfirm(self,f"Supprimer l'operation n{nv} ?\nLe trigger trg_audit_delete sera declenche.","Confirmer").ask():
            try:
                vm.supprimer_operation(int(nv))
                MsgSuccess(self,f"Operation n{nv} supprimee. Audit mis a jour par le trigger.","Supprimee")
                self.app.set_status(f"Operation n{nv} supprimee.")
                self.refresh(); self.app.refresh_all()
            except (ValueError,RuntimeError) as e: MsgError(self,str(e),"Erreur")

    def _modifier(self):
        vals=self._get_sel()
        if not vals: MsgWarning(self,"Selectionnez une operation.","Aucune selection"); return
        nv=vals[0]; val_act=str(vals[7]).replace(",","")
        new_val=MsgInput(self,f"Modifier le montant de l'operation n{nv}\nLe trigger trg_audit_update sera declenche.",
                         title=f"Modifier n{nv}",default=val_act).get_value()
        if new_val is None: return
        try:
            nm=float(new_val); vm.modifier_operation(int(nv),nm)
            MsgSuccess(self,f"Operation n{nv} modifiee.\nNouveau montant : {nm:,.2f} Ar","Modifiee")
            self.app.set_status(f"Operation n{nv} modifiee.")
            self.refresh(); self.app.refresh_all()
        except (ValueError,RuntimeError) as e: MsgError(self,str(e),"Erreur")

    def refresh(self):
        for r in self.tv.get_children(): self.tv.delete(r)
        filtre=self.v_f.get() if hasattr(self,"v_f") else ""
        if sess.is_client() and not filtre: filtre=sess.get_n_compte() or ""
        TAG={"virement":"virement","depot":"depot","retrait":"retrait","modification":"upd","suppression":"del"}
        for v in vm.get_all_operations(filtre):
            self.tv.insert("","end",tags=(TAG.get(v["type_action"],""),),
                values=(v["n_virement"],v["type_action"],v["date_virement"],
                        v["n_compte"],v["nomclient"],v["n_compte_dest"],
                        f"{v['montant_ancien']:,.2f}",f"{v['montant_nouv']:,.2f}"))
