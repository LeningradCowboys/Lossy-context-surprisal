"""Rebuild report charts from the stored tables. Run from the project root."""
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

mpl.rcParams.update({"font.size":10,"axes.spines.right":False,"axes.spines.top":False,
                     "axes.edgecolor":"#9faab5","axes.labelcolor":"#20374b","pdf.fonttype":42,
                     "text.color":"#19354a","xtick.color":"#334856","ytick.color":"#334856"})
out=Path("report/figures")
out.mkdir(parents=True,exist_ok=True)
navy,teal,orange,blue,grey="#1D3954","#087F76","#BE521D","#446AB0","#667481"
palette=[grey,orange,blue,teal]
lams=[1,2,4,8]
def save(fig,name):
    for ax in fig.axes:
        ax.grid(axis="y",color="#dce4e9",lw=.6)
        ax.set_axisbelow(True)
    fig.savefig(out/(name+".pdf"),bbox_inches="tight",pad_inches=.05,metadata={"CreationDate":None})
    plt.close(fig)
ns=pd.read_csv("results/ns_verbs.csv").drop_duplicates(["story","zone"])
sc=pd.read_csv("results/sc_verbs.csv").drop_duplicates("sentence")
fig,axes=plt.subplots(1,2,figsize=(6.65,2.1),sharey=True)
for ax,d,t,c in zip(axes,[ns,sc],["Natural Stories","StructuralCost"],[navy,teal]):
    counts=d.distance.value_counts(normalize=True)*100
    ax.bar(counts.index,counts.values,width=.82,color=c)
    ax.axvline(3.5,ls=":",color=orange)
    ax.set(xlim=(-.75,20.8),ylim=(0,61),xticks=[0,4,9,15,20],xlabel="Intervening words",title=f"{t}   /   {len(d)} sites")
axes[0].set_ylabel("Share of sites (%)")
save(fig,"distances")
v=pd.read_csv("results/sc_surprisal.csv").merge(sc[["sentence","position","condition","distance"]],on=["sentence","position"],validate="one_to_one")
control=v[v.condition.isin(["PP0","PP4","PP9"])].groupby("distance").mean(numeric_only=True)
fig,ax=plt.subplots(figsize=(6.5,2.28))
for k,c,m in zip(lams,palette,"osD^"):
    ax.plot(control.index,control[f"surp_lam{k}"],color=c,marker=m,label=f"λ = {k}")
ax.plot(control.index,control.surp_full,ls="--",marker="o",color=navy,label="Full")
ax.set(xticks=[0,4,9],xlabel="Intervening words",ylabel="Mean surprisal (bits)")
ax.legend(loc="center left",bbox_to_anchor=(1,0.5),frameon=False)
save(fig,"predictions")
extra=pd.read_csv("results/noise_loglik.csv")
fig,axes=plt.subplots(1,2,figsize=(9.3,2.85))
fig.subplots_adjust(wspace=.2)
for ax,k,title,series,top in zip(axes,["ns","sc"],["Natural Stories","StructuralCost"],
                                 ["ns window 200","sc exact"],[1.55,3.0]):
    f=pd.read_csv(f"results/{k}_loglik.csv",index_col="model")
    g=(f.loglik-f.loglik["base"])*1000/f.n
    ax.set_xscale("log",base=2)
    def draw(row,**style):
        x=row.model.str.slice(3).astype(int).to_numpy()
        order=np.argsort(x)
        ax.plot(x[order],1000*row.dloglik.to_numpy()[order],**style)
    for _,row in extra[extra.set.str.startswith(k+" run ")].groupby("set"):
        draw(row,color="#b7c3cc",lw=1,alpha=.83)
    ax.axhline(g["full"],ls="--",color=navy,lw=1.6)
    ax.plot(lams,g[[f"lam{l}" for l in lams]],color=blue,marker="o",lw=2.2)
    draw(extra[extra.set==series],color=orange,lw=2,marker="D",ms=4)
    ticks=[1,2,4,8,16,32,64]+([128] if k=="ns" else [])
    ax.set(xticks=ticks,xticklabels=ticks,xlabel="λ",ylim=(0,top),title=title)
    ax.minorticks_off()
axes[0].set_ylabel("Gain per trial (×10⁻³)")
save(fig,"loglik")
