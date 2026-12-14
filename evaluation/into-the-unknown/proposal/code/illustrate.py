"""Build paper tables and vector figures from the unrounded solver trajectories."""
from argparse import ArgumentParser
from functools import lru_cache
from math import log10, floor, fsum
import os
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
from audit import need,read,DEFAULT
from limits import CASES

LABELS=("Sherman–Morrison","Conjugate gradients","Consensus","Projected gradient")
DIR="channel-directed"
PRIMARY=(
    ("ISM","Gray","one, exact","gray-345-500","ism"),
    ("CG","Gray","one, CG","gray-345-500","cg"),
    ("Consensus","Gray","singletons","gray-345-500","cns"),
    ("FISTA","Gray","explicit","gray-345-500","pgm"),
    ("FISTA","RGB vector","explicit","color-vector-mir-500","pgm"),
    ("FISTA","RGB scalar","explicit","color-scalar-mir-500","pgm"),
    ("FISTA","RGB joint","explicit","joint-250","pgm"),
    ("Two copies","RGB vector","unmixed","collapse-mir-250","zero"),
    ("Two copies","RGB vector","equal","collapse-mir-250","half"),
    ("Pair","RGB vector","symmetric","mix-vector-mir-250","capped"),
    ("Pair","RGB scalar","symmetric","mix-scalar-mir-250","capped"),
    ("Pair","RGB vector","free","pairs/vector-3209","minimal"),
    ("Pair","RG scalar","free","pairs/scalar-3209","minimal"),
    ("Triple","RGB scalar","common","fit/color-345","channel-matrix"),
    ("Triple","RGB scalar","envelope","fit/color-345","channel-envelope"),
    ("Triple","RGB scalar","directed","fit/color-345",DIR),
)
DRAWS=(345,2217,6102,4703,9281)


@lru_cache(None)
def get(folder,filename="records"):
    return read(DEFAULT/folder/(filename+".json.gz"))


def line(*fields):
    return " & ".join(str(s) for s in fields)+r" \\"


def sci(v):
    if v==0:
        return "0"
    power=floor(log10(abs(v)))
    return "$"+format(v/10**power,".1f")+r"\,10^{"+str(power)+"}$"


def shares(folder):
    record=get(folder)["records"]
    common=record["cns"]
    directed=record[DIR]
    points=directed["group_stats"]
    need(len(points)==250,"Missing allocation observations")
    a,b=[fsum(step[k] for step in points)/len(points) for k in ("share","same_codes_common")]
    cm,dr=(entry["summary"] for entry in (common,directed))
    test=get(folder,"holdout")["runs"]
    t,u=(test[key]["last"] for key in ("cns",DIR))
    return (a,b,cm["last"],dr["last"],t,u,cm["cpu_s"],dr["cpu_s"])


def tables(out):
    def table(name,rows):
        raw="\n".join(rows)+"\n"
        (out/(name+".tex")).write_text(raw,encoding="utf8")
    main=[]
    for i,(method,model,setting,folder,key) in enumerate(PRIMARY):
        case=get(folder)
        row=case["records"][key]
        metric=row["summary"]
        errors=case["comparisons"].get(key)
        j,d=[sci(errors[k]) for k in ("relative_path","relative_dictionary")] if errors else ("--","--")
        if i in (4,7,11,13):
            main.append(r"\midrule")
        main.append(line(method,model,setting,row["spec"]["iterations"],j,d,
                         f'{metric["last"]:.5f}',f'{100*metric["ratio"]:.1f}'))
    table("main",main)
    rows=[]
    for seed in DRAWS:
        if seed==4703:
            rows.append(r"\midrule")
        a,b,c,d,t,u,ct,dt=shares("fit/color-"+str(seed))
        rows.append(line(seed,f"{100*a:.4f}",f"{100*b:.4f}",f"{c:.5f}",f"{d:.5f}",
                         f"{t:.5f}",f"{u:.5f}",f"{ct:.2f}",f"{dt:.2f}"))
    table("training",rows)
    scale=[]
    for name,k,n,it in (("many",40,32,250),("wide",4,64,500),("single",1,256,250)):
        for kind in ("vector","scalar"):
            d=get(f"size-{name}-{kind}-{it}")
            m,q=[d["records"][key]["summary"] for key in ("pgm","reference_pgm")]
            need(d["data"]["size"]==n and d["data"]["k"]==k,"Size mismatch")
            scale.append(line(k,n,kind,it,f'{m["last"]:.4f}',f'{100*m["ratio"]:.2f}',
                              f'{100*m["span"]:.3f}',f'{q["cpu_s"]:.2f}',f'{m["cpu_s"]:.2f}'))
    table("scale",scale)


def curve(row):
    initial=row["summary"]["initial"]
    return [v[0]/initial for v in row["trajectory"]]


NAVY="#18395a"
SEA="#00756c"
AMBER="#b0490d"
GRAY="#506176"


def style(ax,title,*,xmax=500):
    ax.grid(axis="y",color="#d2dee7",lw=.5,zorder=0)
    ax.set_axisbelow(True)
    ax.set_xscale("log")
    ax.set_xlim(.90,xmax*1.13)
    ax.set_ylim(.10,1.065)
    ax.set_xticks([1,10,100,xmax],["1","10","100",str(xmax)])
    ax.set_yticks([.2,.6,1.])
    ax.tick_params(length=0,pad=2,colors=GRAY)
    ax.minorticks_off()
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title(title,loc="left",color=NAVY,pad=3)


def plot(ax,record,mode,label):
    y=curve(record)
    x=range(1,len(y)+1)
    if mode=="reference":
        return ax.plot(x,y,ls="none",marker="o",markerfacecolor="white",markeredgecolor=AMBER,
                       markersize=3.7,markeredgewidth=.88,label=label,markevery=[0,1,3,7,15,31,63,127,len(y)-1])[0]
    if mode=="limit":
        return ax.plot(x,y,lw=1.5,c=SEA,label=label)[0]
    return ax.plot(x,y,lw=1.15,c=NAVY,ls="--",label=label)[0]


def save(fig,out,name):
    fig.savefig(out/(name+".pdf"),metadata={"CreationDate":None,"ModDate":None,
                "Creator":"X Factor research experiments","Title":name})


def figures(out):
    # Use the bundled typefaces to keep the paper independent of the system font list.
    os.environ["MPL_IGNORE_SYSTEM_FONTS"]="1"
    import matplotlib as mpl
    mpl.use("Agg")
    from matplotlib import pyplot as plt
    mpl.rcParams.update({"pdf.fonttype":42,"font.size":8,"axes.titlesize":8.3,"axes.titleweight":"bold",
                         "legend.frameon":False,"legend.fontsize":7.7,"path.simplify":False,
                         "font.family":"DejaVu Sans","text.color":NAVY})
    fig,axes=plt.subplots(2,3,figsize=(5.50,3.02),sharey=True)
    fig.subplots_adjust(left=.069,right=.985,bottom=.143,top=.818,wspace=.18,hspace=.58)
    headings=(*LABELS,"RGB vector filters","RGB scalar filters")
    for axis,(_,_,_,folder,key),title in zip(axes.flat,PRIMARY[:6],headings,strict=True):
        style(axis,title)
        row=get(folder)["records"]
        solid=plot(axis,row[key],"limit","Shared iteration")
        marked=plot(axis,row["reference_"+key],"reference","SPORCO, sampled")
    fig.legend(handles=(solid,marked),loc="upper center",bbox_to_anchor=(.5,1.025),ncol=2)
    fig.text(.075,.027,"Functional / initial",fontsize=7.8,color=GRAY)
    fig.text(.98,.027,"Iteration (log scale)",ha="right",fontsize=7.8,color=GRAY)
    save(fig,out,"paths")
    plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(5.50,1.97),sharey=True)
    fig.subplots_adjust(left=.069,right=.985,bottom=.215,top=.710,wspace=.18)
    for ax,(folder,_,_,_,_),title in zip(axes,CASES,("Pair, scalar RG","Pair, vector RGB","Three rows, RGB"),strict=True):
        style(ax,title,xmax=250)
        rows=get("limits/"+folder)["records"]
        a=plot(ax,rows["loose"],"limit","Loose cap")
        b=plot(ax,rows["tight"],"adaptive","Cap of 1/8")
        c=plot(ax,rows["reference"],"reference","SPORCO consensus")
    fig.legend(handles=(a,b,c),loc="upper center",bbox_to_anchor=(.50,1.03),ncol=3)
    fig.text(.075,.022,"Functional / initial",fontsize=7.8,color=GRAY)
    fig.text(.98,.022,"Iteration (log scale)",ha="right",fontsize=7.8,color=GRAY)
    save(fig,out,"limits")
    plt.close(fig)

    # Exact support counts from the independent contact problem.
    summary=read(BASE.parents[1]/"contacts/result.json")
    need(summary["active"]==sum(summary["minima"][1:])==419,"Unexpected active set")
    fig,(left,right)=plt.subplots(1,2,figsize=(5.50,1.86))
    fig.subplots_adjust(left=.092,right=.968,bottom=.227,top=.82,wspace=.42)
    for axis in (left,right):
        for spine in axis.spines.values():
            spine.set_visible(False)
        axis.tick_params(length=0,pad=2,colors=GRAY)
        axis.grid(axis="y",color="#d2dee7",lw=.5)
        axis.set_axisbelow(True)
    left.set_title("Links needed per active bin",loc="left",pad=5,color=NAVY)
    x=range(1,7)
    y=summary["minima"][1:]
    bars=left.bar(x,y,width=.67,color=SEA)
    left.bar_label(bars,padding=2,fontsize=7.3)
    left.set_ylim(0,345)
    left.set_xticks(list(x))
    left.set_yticks([0,100,200,300])
    left.set_xlabel("Positive off-diagonal entries",labelpad=3)
    right.set_title("Mass per update, %",loc="left",pad=5,color=NAVY)
    x=range(len(DRAWS))
    vals=[shares(f"fit/color-{seed}") for seed in DRAWS]
    for j,(a,b,*_) in enumerate(vals):
        right.plot([j,j],[a*100,b*100],lw=1.25,color="#a9b6c0")
    right.scatter(x,[a*100 for a,b,*_ in vals],s=15,c=SEA,zorder=4,label="Directed")
    right.scatter(x,[b*100 for a,b,*_ in vals],s=18,marker="x",c=AMBER,zorder=4,label="Common")
    right.set_xlim(-.38,4.38)
    right.set_ylim(-.03,.89)
    right.set_yticks([0,.25,.50,.75])
    right.set_xticks(list(x),list(map(str,DRAWS)),fontsize=7.2)
    right.set_xlabel("Training draw",labelpad=3)
    right.legend(loc="center right",bbox_to_anchor=(1.1,.58),fontsize=7,handletextpad=.15)
    save(fig,out,"contacts")
    plt.close(fig)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--tables",action="store_true",help="Rebuild only the numerical tables")
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    tables(args.output)
    if not args.tables:
        figures(args.output)
