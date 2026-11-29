"""Render three supplementary figures from the frozen v6.1 tables, without model calls."""
import argparse
from collections import Counter
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import numpy as np

from analysis import read, write, fixed_slope
from figures import cjk_face

INK = "#182F37"
MUTED = "#4A6269"
GRID = "#D7E2E0"
TEAL = "#08796C"
COPPER = "#A94E2D"
SLATE = "#426785"
PALE = "#F4E5D7"
SEATS = ["M1", "M2", "M3", "M4", "M5", "M6"]
NAMES = ["GPT-6.2 Sol", "GPT-6.2 Astra", "DeepSeek Flash", "Gemini 4 Neon", "Qwen3-4B", "Gemma 4 E4B"]
WIDTH = 7.35


def choose(en, english, chinese):
    return english if en else chinese


def header(fig, number, title, subtitle, en):
    # The same print width and baseline are used across the three plates.
    fig.text(.034, .965, number, ha="left", va="top", fontsize=11, color=TEAL, weight="bold")
    fig.text(.102, .969, title, va="top", fontsize=15.2 if en else 15.0,
             fontfamily="DejaVu Serif" if en else plt.rcParams["font.family"][0],
             color=INK, weight="bold")
    fig.text(.034, .875, subtitle, va="center", fontsize=8.5, color=MUTED)
    fig.add_artist(Line2D([.034,.968],[.833,.833], transform=fig.transFigure, color=GRID, lw=.85))


def polish(ax):
    ax.spines[["top","right"]].set_visible(False)
    for key in ("bottom","left"):
        ax.spines[key].set_color("#99ABA9")
        ax.spines[key].set_linewidth(.65)
    ax.tick_params(length=2.7, width=.65, labelsize=7.8, color=MUTED, pad=3)
    ax.set_axisbelow(True)


def parse_diagnostic(results):
    rows=read(results/"paired_first_draws.csv")
    sources=sorted({r["source"] for r in rows})
    index={(r["source"],r["seat"]):r for r in rows}
    if len(index)!=len(rows) or len(rows)!=len(sources)*len(SEATS):
        raise ValueError("The residualisation requires a complete source-by-deployment matrix.")
    order=[index[s,m] for s in sources for m in SEATS]
    def matrix(k):
        return np.asarray([float(r[k]) for r in order]).reshape(len(sources),len(SEATS))
    def demean(a):
        return a-a.mean(axis=0,keepdims=True)-a.mean(axis=1,keepdims=True)+a.mean()
    saved=matrix("l4")-matrix("l5")
    grade_difference=matrix("a5")-matrix("a4")
    x=demean(saved).ravel()
    y=demean(grade_difference).ravel()
    beta=float(x@y/(x@x)*10)
    model={(r["sample"],r["scale"]):r for r in read(results/"paired_length_fidelity_model.csv")}
    primary=model["all","10_char_shorter"]
    oracle=fixed_slope(saved/10,grade_difference,np.ones((1,len(sources))))[0]
    if not np.allclose([beta,oracle],float(primary["slope"]),atol=1e-12,rtol=0):
        raise ValueError("Partial regression disagrees with the frozen coefficient.")
    r_squared=float((x@y)**2/(x@x)/(y@y))
    return order,x,y,model,r_squared


def supplement_one(diagnostic,en):
    _,x,y,models,r_squared=diagnostic
    t=lambda a,b:choose(en,a,b)
    fig=plt.figure(figsize=(WIDTH,4.58))
    header(fig,"S1",t("Shortening and holistic fidelity","译文缩短时，整句功能分怎样变化"),
           t("474 first-draw pairs   /   79 passages   /   6 deployments",
             "474 对首轮译文   /   79 条源文   /   6 种部署"),en)
    fig.text(.077,.758,t("a   Observed pairs","a   逐对译文的观测"),fontsize=10,weight="bold")
    fig.text(.540,.758,t("b   Slope under four specifications","b   四种模型口径下的斜率"),fontsize=10,weight="bold")
    a=fig.add_axes([.091,.268,.355,.421])
    p=models["all","10_char_shorter"]
    slope,lo,hi=[float(p[k])/10 for k in ("slope","lower","upper")]
    line=np.linspace(float(x.min()),float(x.max()),200)
    a.fill_between(line,np.minimum(lo*line,hi*line),np.maximum(lo*line,hi*line),color=PALE,zorder=1)
    a.axhline(0,lw=.65,c=GRID,zorder=1);a.axvline(0,lw=.65,c=GRID,zorder=1)
    # Draw every distinct pair position. Coincident observations receive proportionate area.
    points=Counter(zip(np.round(x,10),np.round(y,10)))
    px,py=zip(*points.keys())
    a.scatter(px,py,s=[8*v for v in points.values()],c="#8EAFB5",edgecolors="#658A92",linewidths=.18,zorder=2)
    a.plot(line,line*slope,color=COPPER,lw=1.8,zorder=3)
    a.set_xlim(-170,210);a.set_ylim(-3.0,2.13)
    a.set_xticks([-150,-75,0,75,150]);a.set_yticks([-2,-1,0,1,2])
    a.set_xlabel(t("Additional characters saved, adjusted","额外缩短的字符数（已校正）"),fontsize=8.2)
    a.set_ylabel(t("Holistic score change, adjusted","整句分变化（已校正）"),fontsize=8.2)
    polish(a)
    b=fig.add_axes([.545,.268,.408,.421])
    items=[("all","10_char_shorter",t("All passages","全部源文")),
           ("all","10_char_shorter_adjusted_P4_length_and_grade",t("All + P4 baselines","全部，另控 P4 基线")),
           ("screen","10_char_shorter",t("Screen evidence","仅直接画面")),
           ("screen","10_char_shorter_adjusted_P4_length_and_grade",t("Screen + P4 baselines","直接画面，另控 P4 基线"))]
    b.set_xlim(-.085,.012);b.set_ylim(-.42,4.23);b.axvline(0,color="#8B9697",lw=.8,ls=(0,(3,3)))
    for i,(group,metric,label) in enumerate(items):
        r=models[group,metric];yy=3.27-i
        est,low,high=[float(r[k]) for k in ("slope","lower","upper")]
        colour=TEAL if i<2 else SLATE
        b.text(-.084,yy+.22,label,fontsize=8.25,va="bottom",color=INK)
        b.text(.011,yy+.22,f"{est:.3f}".replace("-","−"),ha="right",va="bottom",fontsize=8.15,color=colour,weight="bold",
               zorder=5,bbox=dict(facecolor="white",edgecolor="none",pad=1.5))
        b.plot([low,high],[yy,yy],lw=1.65,color=colour)
        b.plot([low,high],[yy,yy],ls="none",marker="|",ms=5.3,mew=.9,color=colour)
        b.plot(est,yy,"o",ms=5.0,mec=colour,mfc=colour)
    b.set_yticks([]);b.set_xticks([-.08,-.04,0])
    b.set_xlabel(t("Score points per 10 characters saved","每缩短 10 字符的整句分差"),fontsize=8.15)
    polish(b);b.spines["left"].set_visible(False)
    fig.add_artist(Line2D([.034,.967],[.157,.157],transform=fig.transFigure,color=GRID,lw=.7))
    fig.text(.036,.100,t(f"Shortening accounts for {100*r_squared:.1f}% of the residual score variation.",
                           f"剔除源文和部署效应后，缩短程度可线性解释剩余评分波动的 {100*r_squared:.1f}%。"),
             color=TEAL,fontsize=9.0,weight="bold")
    fig.text(.036,.046,t("Band and bars give 95% family-bootstrap intervals (44 families overall, 34 in the screen-evidenced set).",
                           "色带和线段给出题族重抽的 95% 区间，全部样本 44 族，直接画面组 34 族。"),color=MUTED,fontsize=8.0)
    return fig


def supplement_two(results,en):
    t=lambda a,b:choose(en,a,b)
    rows=read(results/"pareto_all.csv")
    by={(r["seat"],r["prompt"]):r for r in rows}
    if len(by)!=12:raise ValueError("Expected twelve candidate options.")
    fig=plt.figure(figsize=(WIDTH,4.52))
    header(fig,"S2",t("Which choices remain on the frontier?","质量目标一换，哪些方案仍在前沿"),
           t("79 shared passages   /   12 options   /   10,000 passage-family resamples",
             "同一组 79 条源文   /   12 个方案   /   10,000 次题族重抽"),en)
    a=fig.add_axes([0,0,1,1]);a.set_xlim(0,1);a.set_ylim(0,1);a.axis("off")
    cols=[(.251,.402),(.429,.58),(.633,.784),(.811,.962)]
    for left,right,title in [(cols[0][0],cols[1][1],t("P4   Brief, terms and scene","P4   简报、匹配术语与场景")),
                             (cols[2][0],cols[3][1],t("P5   With delivery requirements","P5   再加交付要求"))]:
        a.text(left,.762,title,fontsize=9.5,weight="bold",color=INK)
        a.plot([left,right],[.736,.736],lw=.8,c="#9EB6B1")
    for j,(left,right) in enumerate(cols):
        a.text(left,.688,[t("Grade ≥ 4","整句达标率"),t("Mean grade","整句均分")][j%2],fontsize=8.15,color=TEAL if j%2==0 else COPPER)
    for i,seat in enumerate(SEATS):
        yy=.624-i*.0735
        a.text(.035,yy,NAMES[i],fontsize=8.7,va="center",color=INK)
        for j,(left,right) in enumerate(cols):
            rec=by[seat,"P4" if j<2 else "P5"]
            freq=float(rec["bootstrap_front" if j%2==0 else "mean_bootstrap_front"])
            on=rec["frontier" if j%2==0 else "mean_frontier"]=="1"
            colour=TEAL if j%2==0 else COPPER
            a.add_patch(Rectangle((left,yy-.025),right-left,.010,facecolor="#E4EBE9",edgecolor="none"))
            if freq>0:a.add_patch(Rectangle((left,yy-.025),(right-left)*freq,.010,facecolor=colour,edgecolor="none"))
            if on:a.plot(left+.008,yy+.008,marker="D",ls="none",ms=4.2,mfc=colour,mec=colour)
            a.text(right,yy+.004,f"{freq*100:.2f}" if freq else "0",fontsize=8.1,weight="bold" if on else "normal",
                   va="center",ha="right",color=INK if freq else "#637778")
    a.plot([.034,.968],[.197,.197],lw=.7,c=GRID)
    a.plot(.046,.142,marker="D",ms=4.4,ls="none",mfc=INK,mec=INK)
    a.text(.065,.141,t("On the frontier in the full sample","在未经重抽的全样本上位于前沿"),fontsize=8.05,va="center")
    a.text(.035,.062,t("Bar length and number give frontier membership frequency (%).",
                       "色条与数字表示进入前沿的重抽频率（%）。"),fontsize=8.6,color=MUTED)
    return fig


def parse_marker_pairs(results):
    rows=[r for r in read(results/"textual_evidence_144.csv") if r["source"]=="BM-030"]
    indexed={(r["seat"],int(r["rep"]),r["prompt"]):r for r in rows}
    if len(rows)!=36 or len(indexed)!=36:raise ValueError("Expected 36 Yingying outputs.")
    pairs={}
    for seat in SEATS:
        for draw in (1,2,3):
            left=indexed[seat,draw,"P4"];right=indexed[seat,draw,"P5"]
            if left["secondary_feature"]!=right["secondary_feature"] or "ruler_court_government" not in left["secondary_feature"]:
                raise ValueError("Unexpected institutional-marker definition.")
            pairs[seat,draw]=(left,right)
    return pairs


def supplement_three(pairs,en):
    t=lambda a,b:choose(en,a,b)
    fig=plt.figure(figsize=(WIDTH,4.83))
    header(fig,"S3",t("Where an institution stays visible","同一句政治对白，机构称谓何时留在句面"),
           t("Yingying’s line (BM-030)   /   6 deployments × 3 independent draw pairs",
             "盈盈对白 BM-030   /   6 种部署，每种 3 对独立生成"),en)
    a=fig.add_axes([.027,.19,.465,.55]);a.axis("off");a.set(xlim=(0,1),ylim=(0,1))
    a.text(.015,1.07,t("a   Explicit institutional wording","a   是否明写统治者或机构"),fontsize=9.5,weight="bold")
    xpos=[.53,.72,.91]
    for j,x in enumerate(xpos,1):a.text(x,.970,t(f"Draw {j}",f"第 {j} 轮"),fontsize=7.8,ha="center",color=MUTED)
    for i,seat in enumerate(SEATS):
        y=.85-i*.139
        a.text(.018,y,NAMES[i],va="center",fontsize=8.3)
        for j,center in enumerate(xpos,1):
            l,r=pairs[seat,j]
            a.plot([center-.047,center+.047],[y,y],c="#BFCFCA",lw=1,zorder=1)
            for x,v,c in ((center-.047,l,SLATE),(center+.047,r,TEAL)):
                present=v["secondary_flag"]=="1"
                a.plot(x,y,"o",ms=5.2,mfc=c if present else "white",mec=c if present else "#9AAEAB",mew=.85,zorder=2)
    a.text(.018,-.015,t("Left: P4   Right: P5","左点 P4，右点 P5"),fontsize=8.05,color=MUTED)
    a.text(.018,-.105,t("A solid point marks ruler(s), court or government.","实心点标出 ruler(s)、court 或 government。"),fontsize=7.75,color=MUTED)
    b=fig.add_axes([.527,.185,.444,.55]);b.axis("off");b.set(xlim=(0,1),ylim=(0,1))
    b.text(.015,1.07,t("b   What the words denote","b   同一词形在句中指向什么"),fontsize=9.5,weight="bold")
    cases=[
      ("M2","the Song court","the Great Song",t("The court is left implicit.","“朝廷”转为政权名。")),
      ("M5","the Great Song","the Northern Court",t("Court appears. The word Song disappears.","出现 Court，字面上的 Song 消失。")),
      ("M6","the Song court","the Song court",t("Both use “cared if they lived”.","两版都用了 cared if they lived。"))]
    for k,(seat,p4,p5,note) in enumerate(cases):
        before,after=pairs[seat,1]
        assert p4 in before["english"] and p5 in after["english"]
        if seat=="M6":assert all("cared if they lived" in v["english"] for v in (before,after))
        y=.94-k*.35
        b.plot([.015,.985],[y+.041]*2,c=GRID,lw=.75)
        b.text(.018,y,NAMES[SEATS.index(seat)]+t("  ·  draw 1","  ·  首轮"),va="top",fontsize=8.1,weight="bold",color=INK)
        b.text(.018,y-.118,p4+"   →   "+p5,va="top",fontsize=8.05,fontfamily="DejaVu Sans",color=TEAL)
        b.text(.018,y-.227,note,va="top",fontsize=7.8,color=MUTED)
    counts=Counter((a["secondary_flag"],b["secondary_flag"]) for a,b in pairs.values())
    assert [counts[i,j] for i,j in (("1","1"),("1","0"),("0","1"),("0","0"))]==[2,5,2,9]
    fig.add_artist(Line2D([.034,.968],[.105,.105],transform=fig.transFigure,color=GRID,lw=.75))
    fig.text(.036,.052,t("18 pairs   ·   Both 2   /   P4 only 5   /   P5 only 2   /   Neither 9",
                          "18 对译文   ·   两档均有 2 对   /   仅 P4 有 5 对   /   仅 P5 有 2 对   /   两档均无 9 对"),
             fontsize=8.7,color=TEAL,weight="bold")
    return fig


def render(results,dest,previews):
    dest.mkdir(parents=True,exist_ok=True);previews.mkdir(parents=True,exist_ok=True)
    source_data=dest/"source-data";source_data.mkdir(exist_ok=True)
    diagnostic=parse_diagnostic(results)
    rows,x,y,models,r_squared=diagnostic
    write(source_data/"S1_partial_regression.csv",[
        dict(source=r["source"],family=r["family"],seat=r["seat"],residual_characters_saved=xx,residual_change_in_grade=yy)
        for r,xx,yy in zip(rows,x,y,strict=True)])
    (source_data/"S1_fit.json").write_text(json.dumps({
        "n":len(rows),"slope_per_10_characters":float(models["all","10_char_shorter"]["slope"]),
        "partial_r_squared_after_source_and_deployment_effects":r_squared},indent=2)+"\n",encoding="utf8")
    pairs=parse_marker_pairs(results)
    write(source_data/"S3_institution_pairs.csv",[
        dict(seat=seat,draw=draw,p4_task=before["task"],p5_task=after["task"],p4_word=before["secondary_anchor"],
             p5_word=after["secondary_anchor"],p4_marker=before["secondary_flag"],p5_marker=after["secondary_flag"])
        for (seat,draw),(before,after) in pairs.items()])
    for en in (True,False):
        lang="EN" if en else "CN"
        plt.rcParams.update({"font.family":"DejaVu Sans" if en else cjk_face(),"font.size":8.6,"text.color":INK,
                             "axes.labelcolor":INK,"xtick.color":MUTED,"ytick.color":MUTED,"pdf.fonttype":42,
                             "ps.fonttype":42,"axes.unicode_minus":False,"figure.facecolor":"white","axes.facecolor":"white"})
        figures=[supplement_one(diagnostic,en),supplement_two(results,en),supplement_three(pairs,en)]
        for i,fig in enumerate(figures,1):
            stem=f"FigS{i}_{lang}"
            fig.savefig(dest/(stem+".pdf"),metadata={"Title":f"Where Winds Meet | Supplementary figure S{i}","Author":""})
            if en:fig.savefig(dest/(stem+".eps"),format="eps")
            fig.savefig(previews/(stem+".png"),dpi=190,facecolor="white")
            plt.close(fig)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("results",type=Path);cli.add_argument("vectors",type=Path);cli.add_argument("previews",type=Path)
    args=cli.parse_args();render(args.results,args.vectors,args.previews)
