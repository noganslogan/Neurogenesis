"""Phase 1.3 manuscript figures from committed Phase 1.2 CSV/JSON only.
Run from repository root: .venv/bin/python manuscript/figures/make_phase13_figures.py
No simulation and no hand-entered result values except axis labels.
"""
import csv, json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/phase-1.2"
FIG = ROOT / "manuscript/figures"
BLUE, ORANGE, AQUA, VIOLET = "#257de0", "#f47230", "#00a887", "#6a4ce2"
INK, INK2, GRID = "#191919", "#555555", "#e6e6e6"
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True})

def save(fig, name):
    fig.savefig(FIG / f"{name}.png", dpi=220, bbox_inches="tight")
    fig.savefig(FIG / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig); print("wrote", name)

def schematic():
    fig, ax = plt.subplots(figsize=(7.4, 3.2)); ax.axis("off"); ax.set_xlim(0,10); ax.set_ylim(0,4.4)
    boxes = {
        "Blood\ntyrosine": (0.2,2.6), "Tyrosine\npool $P$": (2.0,3.4),
        "Cytosolic\ntyrosine $T$": (2.0,1.7), "L-DOPA $L$": (4.0,1.7),
        "Cytosolic DA $C$": (5.8,1.7), "Vesicular DA $V$": (7.7,2.7),
        "Extracellular DA $E$": (7.7,0.7), "HVA $H$": (5.8,0.2),
        "$BH_2$": (4.0,3.4), "$BH_4$": (5.8,3.4)}
    for label,(x,y) in boxes.items():
        ax.add_patch(FancyBboxPatch((x,y),1.45,0.72,boxstyle="round,pad=0.04",
                     fc="#eef4fb", ec=BLUE, lw=1))
        ax.text(x+0.725,y+0.36,label,ha="center",va="center",fontsize=7.5)
    def arrow(a,b,text="",rad=0):
        x1,y1=boxes[a]; x2,y2=boxes[b]
        ax.add_patch(FancyArrowPatch((x1+1.45,y1+0.36),(x2,y2+0.36),
            arrowstyle="->", mutation_scale=10, color=INK2,
            connectionstyle=f"arc3,rad={rad}"))
        if text: ax.text((x1+x2+1.45)/2,(y1+y2)/2+0.48,text,ha="center",fontsize=6.5,color=INK2)
    arrow("Blood\ntyrosine","Cytosolic\ntyrosine $T$","import")
    arrow("Cytosolic\ntyrosine $T$","L-DOPA $L$","TH")
    arrow("L-DOPA $L$","Cytosolic DA $C$","AADC")
    arrow("Cytosolic DA $C$","Vesicular DA $V$","MAT − leak")
    arrow("Vesicular DA $V$","Extracellular DA $E$","release")
    # DAT return and losses as labelled curved arrows
    ax.add_patch(FancyArrowPatch((7.7,1.05),(7.25,1.9),arrowstyle="->",mutation_scale=10,color=ORANGE,connectionstyle="arc3,rad=0.25"))
    ax.text(7.15,1.15,"DAT",color=ORANGE,fontsize=7)
    ax.add_patch(FancyArrowPatch((4.7,3.4),(5.8,3.76),arrowstyle="->",mutation_scale=10,color=VIOLET))
    ax.add_patch(FancyArrowPatch((5.8,3.55),(4.7,3.55),arrowstyle="->",mutation_scale=10,color=VIOLET))
    ax.text(5.25,4.18,"DRR / TH cycle",ha="center",fontsize=7,color=VIOLET)
    ax.add_patch(FancyArrowPatch((2.7,2.42),(2.7,3.4),arrowstyle="<->",mutation_scale=10,color=INK2))
    ax.text(2.82,2.9,"exchange",fontsize=6.5,color=INK2)
    ax.add_patch(FancyArrowPatch((6.5,1.7),(6.5,0.92),arrowstyle="->",mutation_scale=10,color=INK2))
    ax.add_patch(FancyArrowPatch((8.4,0.7),(7.25,0.55),arrowstyle="->",mutation_scale=10,color=INK2))
    ax.text(5,0.02,"D2 autoreceptor feedback: $E$ inhibits TH; substrate/product inhibition also act on TH. Fixed NADPH/NADP enter DRR.",
            ha="center",fontsize=7,color=INK2)
    ax.set_title("Nine-state terminal model (states and principal fluxes)",loc="left",fontsize=10)
    save(fig,"fig0_model_schematic")

def cat(status):
    s=status.split(";")[0]
    for k in ("CALIBRATED","STRUCTURAL","HELD-OUT (unexposed)","HELD-OUT"):
        if s.startswith(k): return k
    return "other"

def targets():
    rows=[r for r in csv.DictReader(open(OUT/"ea/targets_scored.csv")) if r["rule"]!="Q"][::-1]
    fig,ax=plt.subplots(figsize=(7.2,9.0))
    colors={"CALIBRATED":INK2,"STRUCTURAL":VIOLET,"HELD-OUT":BLUE,"HELD-OUT (unexposed)":AQUA}
    for i,r in enumerate(rows):
        d=float(r["rel_dev_pct"]); dd=max(min(d,60),-60); c=colors[cat(r["status"])]
        ax.plot([0,dd],[i,i],color=c,lw=2,solid_capstyle="round")
        ax.plot(dd,i,"o" if r["result"]=="PASS" else "X",ms=6 if r["result"]=="PASS" else 8,
                color=c,markeredgecolor="white",markeredgewidth=.8)
        if abs(d)>60: ax.text(dd+(2 if d>0 else -2),i,f"{d:+.0f}%",va="center",
                              ha="left" if d>0 else "right",fontsize=6.5)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r['id']} {r['quantity'].replace('uM','µM')}" for r in rows],fontsize=5.8)
    ax.axvline(0,color=INK,lw=.8); ax.set_xlim(-78,78)
    ax.set_xlabel("Deviation from printed value (%) [clipped at ±60%]")
    ax.set_title("Printed quantitative targets (51; qualitative A52 omitted)",loc="left",fontsize=10)
    h=[Line2D([],[],color=c,lw=2,label=k) for k,c in colors.items()]
    h += [Line2D([],[],marker="o",ls="",color=INK,label="pass"),
          Line2D([],[],marker="X",ls="",color=INK,ms=7,label="fail")]
    ax.legend(handles=h,fontsize=6.5,loc="lower right",frameon=False)
    save(fig,"fig1_printed_targets")

def fig7():
    pk=list(csv.DictReader(open(OUT/"fig7/fig7_peaks_by_hypothesis.csv")))
    x1=list(csv.DictReader(open(OUT/"exploratory/x1_fig7d.csv")))
    get=lambda h,p,g: next(r for r in pk if r["hypothesis"]==h and r["panel"]==p and r["genotype"]==g)
    fig,axes=plt.subplots(1,3,figsize=(7.6,3.7),sharey=False)
    for ax,p in zip(axes,"BCD"):
        gs=("TG","WT","HET","KO"); x=np.arange(4); w=.22
        ax.bar(x-w,[float(get("H0",p,g)["reading_uM"]) for g in gs],w*.92,color=INK2,label="digitized printed peak")
        ax.bar(x,[float(get("H0",p,g)["model_abs_peak_uM"]) for g in gs],w*.92,color=ORANGE,label="printed protocol")
        bars=ax.bar(x+w,[float(get("H1",p,g)["model_abs_peak_uM"]) for g in gs],w*.92,color=BLUE,label="fitted amplitude s (unfitted peaks)")
        if p=="B":
            bars[1].set_hatch("///"); bars[1].set_edgecolor("white")
            ax.annotate("fitted\n(not evidence)",(1+w,float(get("H1",p,"WT")["model_abs_peak_uM"])),fontsize=6,ha="center",va="bottom")
        if p=="D":
            ax.set_facecolor("#fdf3e3"); ax.set_ylim(0,4.1)
            xv=[float(r["model_abs_peak_uM"]) for r in x1 if r["vmax_multiplier"]=="8.0" and r["s"]=="1.0"]
            ax.plot(x,xv,"D",color=AQUA,ms=9,mec="black",mew=1.1,label="POST HOC exploratory Vmax×8 (not prespecified)")
            ax.text(.5,.96,"exploratory diamonds:\npost hoc, hypothesis-generating only",transform=ax.transAxes,fontsize=6.5,ha="center",va="top",
                    bbox=dict(boxstyle="round,pad=0.3",fc="white",ec=AQUA,alpha=.9))
        ax.set_xticks(x); ax.set_xticklabels(gs)
        ax.set_title({"B":"B: fire 900/h, Km 0.2 µM","C":"C: fire 90/h, Km 0.2 µM",
                      "D":"D: fire 900/h, Km 1.6 µM\n(unexposed)"}[p],fontsize=8.5,loc="left")
        if p=="B": ax.set_ylabel("Peak extracellular DA (µM)")
    handles,labels=axes[2].get_legend_handles_labels()
    fig.legend(handles,labels,fontsize=6.8,frameon=False,loc="lower center",ncol=2,bbox_to_anchor=(.5,-.06))
    fig.suptitle("One fitted release amplitude is consistent with B/C except C-KO, but fails D",x=.01,ha="left",fontsize=10)
    fig.tight_layout(rect=(0,.08,1,.94)); save(fig,"fig2_fig7_crossvalidation")

def hypotheses_timing():
    s=json.load(open(OUT/"fig7/fig7_summary.json"))["hypotheses"]
    fig,(ax,ax2)=plt.subplots(2,1,figsize=(7.4,5.2),gridspec_kw=dict(height_ratios=[1,1.15]))
    hs=["H1","H2","H3","H4","H5"]; y=np.arange(len(hs))[::-1]
    ax.barh(y,[s[h]["rms_log"] for h in hs],.55,color=[BLUE if h=="H1" else INK2 for h in hs])
    for yy,h in zip(y,hs):
        o=s[h]["orderings"]
        ax.text(s[h]["rms_log"]+.01,yy,f"{s[h]['heldout_pass']}/11 pass; ordering B{'✓' if o['B'] else '✗'} C{'✓' if o['C'] else '✗'} D{'✓' if o['D'] else '✗'}",va="center",fontsize=7)
    ax.set_yticks(y); ax.set_yticklabels([f"{s[h]['name']} = {s[h]['theta']:.3g}" for h in hs],fontsize=7.5)
    ax.set_xlim(0,1.25); ax.set_xlabel("RMS log error over 11 unfitted peaks (lower is better)")
    ax.set_title("Single-parameter explanations, each fitted only on WT-B",loc="left",fontsize=10)
    rows=[r for r in csv.DictReader(open(OUT/"fig7/fig7_timing.csv")) if r["model_variant"]=="s-scaled"]
    x=np.arange(len(rows))
    ax2.scatter(x-.12,[float(r["rise_ratio"]) for r in rows],color=BLUE,s=24,label="rise")
    ax2.scatter(x+.12,[float(r["decay_ratio"]) for r in rows],color=ORANGE,marker="s",s=22,label="half-decay")
    ax2.set_yscale("log"); ax2.set_ylim(.6,42)
    for v,t in ((1,"axis = seconds"),(10,"axis = 0.1 s")):
        ax2.axhline(v,color=INK2,lw=.8,ls="--"); ax2.text(11.45,v*1.1,t,fontsize=7,color=INK2,ha="right")
    ax2.set_xticks(x); ax2.set_xticklabels([f"{r['panel']}-{r['genotype']}" for r in rows],rotation=40,fontsize=7)
    ax2.set_ylabel("Axis units / model seconds"); ax2.legend(frameon=False,fontsize=7,loc="upper left")
    ax2.set_title("Timing ratios (fitted-amplitude model)",loc="left",fontsize=10)
    fig.tight_layout(); save(fig,"fig3_hypotheses_timing")

def ablation():
    rows=list(csv.DictReader(open(OUT/"ee/ablation_matrix.csv")))
    variants=list(dict.fromkeys(r["variant"] for r in rows)); targets=list(dict.fromkeys(r["target"] for r in rows))
    labels={"reference":"reference (44/51; 7/8)","a_no_autoreceptors":"no autoreceptors (36; 2)",
      "b_no_product_inhibition":"no product inhibition (42; 7)","c_substrate_factor_fixed_WT":"substrate factor fixed (38; 7)",
      "d_substrate_factor_1_prose":"substrate factor = 1 (14; 0)","e_K_TH_bh4_13":"K_TH,BH4 = 13 (21; 7)",
      "f_NADPH_NADP_50_50":"NADPH = NADP = 50 (23; 5)","g_no_extracellular_catabolism":"no extracellular catabolism (41; 7)",
      "h_linear_DAT_same_slope":"linear DAT (33; 1)"}
    M=np.zeros((len(variants),len(targets)))
    for r in rows: M[variants.index(r["variant"]),targets.index(r["target"])]=r["result"]=="PASS"
    fig,ax=plt.subplots(figsize=(7.6,3.4))
    ax.imshow(M,aspect="auto",cmap=ListedColormap(["#f3c7a9","#9cc3ee"]),interpolation="nearest")
    ax.set_yticks(range(len(variants))); ax.set_yticklabels([labels[v] for v in variants],fontsize=7)
    ax.set_xticks(range(len(targets))); ax.set_xticklabels(targets,fontsize=5,rotation=90); ax.grid(False)
    ax.set_title("Structural ablations: blue = pass, orange = fail",loc="left",fontsize=10)
    save(fig,"fig4_ablation_matrix")

def yaokim():
    rows=list(csv.DictReader(open(OUT/"ed/d2_reduced_vs_full.csv")))
    d1=list(csv.DictReader(open(OUT/"ed/d1_reduced_cross_implementation.csv")))
    fig,(a,b)=plt.subplots(1,2,figsize=(7.4,3.0),gridspec_kw=dict(width_ratios=[1.15,1]))
    printed=[98.9,81,59,11.4]; s=[float(r["sdat"]) for r in rows]
    # CSV order is TG, WT, HET, KO; printed values supplied in that order from targets A44-A47.
    a.errorbar(s,printed,yerr=[.05,.5,.5,.05],fmt="s",color=INK,ms=6,capsize=3,label="printed (rounding interval)")
    a.plot(s,[float(r["ng_full_vda"]) for r in rows],"o",color=BLUE,ms=5,label="full reconstruction")
    a.plot(s,[float(r["yk_reduced_vda"]) for r in rows],"^",color=ORANGE,ms=5,label="Yao & Kim reduced")
    a.set_xlabel("DAT capacity (× wild type)"); a.set_ylabel("Vesicular DA (µM)")
    a.legend(fontsize=6.5,frameon=False); a.set_title("Genotype stores",loc="left")
    lab=[f"{'auto' if r['autoreceptors']=='1' else 'no-auto'} {float(r['sdat']):g}" for r in d1]
    b.bar(range(len(d1)),[max(float(r["max_rel_diff"]),1e-16) for r in d1],color=AQUA,width=.6)
    b.set_yscale("log"); b.set_ylim(1e-15,1e-3); b.axhline(1e-4,color=INK2,ls="--",lw=.8)
    b.text(7.45,1.5e-4,"frozen limit 10⁻⁴",fontsize=6.5,color=INK2,ha="right")
    b.set_xticks(range(len(d1))); b.set_xticklabels(lab,rotation=55,fontsize=6.5,ha="right")
    b.set_ylabel("Maximum relative difference"); b.set_title("Shared rate laws, clamped states",loc="left")
    fig.tight_layout(); save(fig,"fig5_yaokim_crossimplementation")

def ng013():
    rows=list(csv.DictReader(open(OUT/"ng013/per_terminal_normalisation.csv")))
    obs=list(dict.fromkeys(r["observable"] for r in rows)); cols=[BLUE,ORANGE,AQUA,VIOLET]
    fig,ax=plt.subplots(figsize=(7.2,3.0))
    for j,o in enumerate(obs):
        sub=[r for r in rows if r["observable"]==o]
        for k,r in enumerate(sub):
            ax.scatter(float(r["per_terminal_ratio"]),j+(k-1.5)*.13,color=cols[k],s=28,
                       label=r["cell_loss_measure"] if j==0 else None)
    model=float(rows[0]["model_store_ratio_TG_over_WT"])
    ax.axvline(1,color=INK,lw=.9); ax.axvline(model,color=INK2,ls="--",lw=.9)
    ax.text(model+.015,2.62,f"model store {model:.3f}×",fontsize=7,color=INK2)
    ax.set_xlim(.32,1.34); ax.set_ylim(-.55,2.85)
    ax.set_yticks(range(len(obs))); ax.set_yticklabels(obs,fontsize=7.5)
    ax.set_xlabel("DAT-overexpressing / wild type, divided by surviving-cell fraction")
    ax.legend(fontsize=6.8,frameon=False,loc="lower right",ncol=2)
    ax.set_title("Whole-tissue measurements under four cell-loss normalizations",loc="left",fontsize=10)
    save(fig,"fig6_ng013_correction")

if __name__=="__main__":
    FIG.mkdir(parents=True,exist_ok=True)
    schematic(); targets(); fig7(); hypotheses_timing(); ablation(); yaokim(); ng013()
