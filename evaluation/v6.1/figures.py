"""Draw five bilingual scientific figures from the distributed inputs and computed tables."""
import argparse
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.offsetbox import TextArea, HPacker, AnnotationBbox
from matplotlib.patches import Rectangle,PathPatch
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D
import numpy as np
from analysis import read

INK="#20313b";TEAL="#11776d";NAVY="#355d83";RUST="#a34e26";MUTED="#52646a";GRID="#d6dfdd";PALE="#e6f1ed"
TINT="#f4e9df";GRAY="#829398";PAPER="#ffffff"
SHORT={"M1":"Sol","M2":"Astra","M3":"DeepSeek","M4":"Gemini","M5":"Qwen","M6":"Gemma"}

def cjk_face():
    faces={f.name for f in font_manager.fontManager.ttflist}
    for f in ("Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC","SimHei","SimSun"):
        if f in faces:return f
    raise RuntimeError("A Chinese TrueType font is required to render the original source quotation.")

def grid(ax):
    ax.spines[["top","right"]].set_visible(False)
    for name in ("bottom","left"):ax.spines[name].set_color("#acb8b8")
    ax.tick_params(length=3,width=.55,labelsize=7.6,color=MUTED)
    ax.set_axisbelow(True)

def text_line(ax,y,spans):
    pieces=[TextArea(s,textprops=dict(color=c,fontsize=9.1,fontfamily="DejaVu Sans",
            fontweight="bold" if c!=INK else "normal")) for s,c in spans]
    box=HPacker(children=pieces,align="baseline",pad=0,sep=0)
    ax.add_artist(AnnotationBbox(box,(.025,y),xycoords="axes fraction",frameon=False,box_alignment=(0,.5),pad=0))

def fig1(inp,res,en,cn):
    tr=lambda a,b:a if en else b
    cases=json.loads((inp/"case_evidence.json").read_text(encoding="utf8"))
    rows=read(res/"textual_evidence_144.csv")
    alternative=next(r for r in rows if (r["source"],r["seat"],r["prompt"],r["rep"])==("BM-030","M1","P5","2"))
    f=plt.figure(figsize=(6.45,3.66));ax=f.add_axes([.025,.035,.95,.94]);ax.axis("off")
    ax.text(.025,.96,tr("Chinese source · Yingying’s judgement","中文源句 · 盈盈对两方政权的判断"),fontweight="bold",fontsize=9.2,color=TEAL,transform=ax.transAxes)
    if en:
        # Outline only the Chinese quotation for portable PostScript rendering of TTC fonts.
        path=TextPath((0,0),cases["X12660"]["ch"],size=11.2,prop=font_manager.FontProperties(family=cn))
        x,y=f.transFigure.inverted().transform(ax.transAxes.transform((.025,.885)))
        placement=Affine2D().scale(1/(72*f.get_figwidth()),1/(72*f.get_figheight())).translate(x,y)
        f.add_artist(PathPatch(path,transform=placement+f.transFigure,facecolor=INK,edgecolor="none"))
    else:
        ax.text(.025,.885,cases["X12660"]["ch"],fontfamily=cn,fontsize=11.2,color=INK,transform=ax.transAxes)
    items=[
      (cases["X12660"]["en"],tr("Astra  /  P4  /  draw 1","Astra  /  P4  /  首轮"),tr("100 characters   ·   A = 5","100 字符   ·   整句 5 分"),
       [[("All I know is that neither ",INK),("the rulers of Jiangnan",TEAL),(" nor ",INK),("the Song court",TEAL)],[("wanted those people to survive.",INK)]]),
      (cases["X10014"]["en"],tr("Astra  /  P5  /  draw 1","Astra  /  P5  /  首轮"),tr("78 of 84 characters   ·   A = 4","78 / 84 字符   ·   整句 4 分"),
       [[("All I know is that neither ",INK),("Jiangnan",NAVY),(" nor ",INK),("the Great Song",NAVY)],[("wanted them to survive.",INK)]]),
      (alternative["english"],tr("Sol  /  P5  /  draw 2","Sol  /  P5  /  第二轮"),tr("83 of 84 characters   ·   no first-draw rating","83 / 84 字符   ·   不属首轮评分"),
       [[("All I know is neither ",INK),("the Jiangnan state",TEAL),(" nor ",INK),("the Song court",TEAL)],[("wanted them to survive.",INK)]])]
    for i,(original,head,metric,words) in enumerate(items):
        assert " ".join("".join(s for s,c in line) for line in words)==original
        top=.80-i*.255
        ax.plot([.025,.975],[top+.018]*2,transform=ax.transAxes,c=GRID,lw=.8)
        ax.text(.025,top-.047,head,transform=ax.transAxes,color=MUTED,fontweight="bold",fontsize=8.3)
        ax.text(.975,top-.047,metric,transform=ax.transAxes,color=MUTED,ha="right",fontsize=8.1)
        text_line(ax,top-.123,words[0]);text_line(ax,top-.197,words[1])
    return f

def fig2(inp,res,en,cn):
    tr=lambda a,b:a if en else b
    pairs=read(inp/"form_pairs.csv");d=np.sort([int(r["P5_length"])-int(r["P4_length"]) for r in pairs])
    r=read(res/"cap_transitions.csv");counts={(int(v["p4"]),int(v["p5"])):int(v["n"]) for v in r}
    new=next(v for v in r if v["p4"]=="0" and v["p5"]=="1")
    f,(a,b)=plt.subplots(1,2,figsize=(6.45,2.95),gridspec_kw={"width_ratios":[1,1.03]})
    f.subplots_adjust(left=.106,right=.985,bottom=.23,top=.84,wspace=.37)
    a.set_title(tr("a   All three draws","a   三轮长度配对"),loc="left",fontweight="bold")
    a.step(d,100*np.arange(1,len(d)+1)/len(d),where="post",c=TEAL,lw=1.8)
    a.axvline(0,c=GRAY,lw=.8,ls="--");a.axhline(50,c=GRID,lw=.7);a.scatter(np.median(d),50,s=23,c=RUST,zorder=4)
    a.annotate(tr("Median −16","中位数 −16"),(np.median(d),50),xytext=(-11,16),textcoords="offset points",ha="right",fontsize=8,color=RUST)
    a.set(xlim=(-500,90),ylim=(-1,102),xticks=[-400,-200,0],yticks=[0,25,50,75,100])
    a.set_xlabel(tr("Character difference (P5 − P4)","英文字符差（P5 减 P4）"),fontsize=8.2);a.set_ylabel(tr("Cumulative share (%)","累计比例（%）"),fontsize=8.2)
    a.text(.04,.91,"n = 1,422",transform=a.transAxes,color=MUTED,fontsize=8)
    grid(a)
    b.set_title(tr("b   First-draw cap transitions","b   首轮译文的合规转移"),loc="left",fontweight="bold");b.axis("off")
    h=tr("P5 over","P5 超限"),tr("P5 fits","P5 合规")
    for c,t in enumerate(h):b.text(.47+.33*c,.88,t,ha="center",color=MUTED,fontsize=8.3,transform=b.transAxes)
    for rr in (0,1):
        yc=.66-.26*rr;b.text(.24,yc,tr("P4 over","P4 超限") if rr==0 else tr("P4 fits","P4 合规"),ha="right",va="center",transform=b.transAxes,fontsize=8.3)
        for cc in (0,1):
            x=.47+.33*cc;selected=rr==0 and cc==1
            b.add_patch(Rectangle((x-.145,yc-.102),.29,.203,transform=b.transAxes,facecolor=TEAL if selected else "#edf1ef",edgecolor="none"))
            b.text(x,yc,str(counts[rr,cc]),transform=b.transAxes,ha="center",va="center",fontsize=13,fontweight="bold",color=PAPER if selected else INK)
    b.text(.015,.15,tr("Of 110 newly compliant pairs","新增合规的 110 对中，整句分"),color=TEAL,transform=b.transAxes,fontsize=8.1,fontweight="bold")
    b.text(.015,.00,tr(f"A fell in {new['decline']}, tied in {new['same']}, rose in {new['rise']}.",f"下降 {new['decline']} 对，持平 {new['same']} 对，上升 {new['rise']} 对。"),transform=b.transAxes,fontsize=8.1)
    f.text(.575,.055,tr("P4 is assessed against the P5 cap.","P4 使用同一上限作事后回测。"),fontsize=7.4,color=MUTED)
    return f

def fig3(inp,res,en,cn):
    tr=lambda a,b:a if en else b
    data=read(res/"pareto_all.csv");f,axes=plt.subplots(1,2,figsize=(6.45,3.05))
    f.subplots_adjust(left=.095,right=.98,bottom=.26,top=.84,wspace=.33)
    for ai,(a,flag) in enumerate(zip(axes,("frontier","mean_frontier"))):
        a.set_title((tr("a   Grade threshold","a   以功能达标率为目标"),tr("b   Mean grade","b   以功能均分为目标"))[ai],loc="left",fontweight="bold")
        for r in data:
            x=int(r["within_cap"])/int(r["n"])*100;y=float(r["mean_a"]) if ai else int(r["a4"])/int(r["n"])*100
            front=r[flag]=="1";p4=r["prompt"]=="P4";colour=TEAL if front else "#657e87"
            a.scatter(x,y,s=29,marker="o" if p4 else "s",facecolor="white" if p4 else colour,edgecolor=colour,lw=1.1,zorder=3)
            if front:
                a.scatter(x,y,s=92,facecolors="none",edgecolors=RUST,lw=.9,zorder=2)
                pos={("P4","M1"):(54,100),("P4","M4"):(78,100),("P5","M4"):(88,77)} if not ai else {("P4","M4"):(59,4.8),("P5","M1"):(78,4.22),("P5","M4"):(96,3.9)}
                xx,yy=pos[r["prompt"],r["seat"]]
                a.annotate(SHORT[r["seat"]]+" "+r["prompt"],(x,y),(xx,yy),fontsize=7.1,ha="center",color=INK,arrowprops=dict(arrowstyle="-",color=RUST,lw=.65,shrinkA=1,shrinkB=4))
        a.set_xlim(50,104);a.set_xticks([50,60,70,80,90,100]);a.set_xlabel(tr("Within character cap (%)","字符达标率（%）"),fontsize=8.2)
        if ai:a.set_ylim(2.65,5.0);a.set_yticks([3,3.5,4,4.5,5]);a.set_ylabel(tr("Mean holistic score","整句功能均分"),fontsize=8.2)
        else:a.set_ylim(0,106);a.set_yticks([0,20,40,60,80,100]);a.set_ylabel(tr("Holistic score ≥4 (%)","整句功能 ≥4（%）"),fontsize=8.2)
        a.grid(linewidth=.5,color="#e6eceb");grid(a)
    handles=[Line2D([],[],label="P4",marker="o",ls="none",mfc="white",mec=GRAY),Line2D([],[],label="P5",marker="s",ls="none",mfc=GRAY,mec=GRAY),
             Line2D([],[],label=tr("Observed non-dominated option","实测非支配方案"),marker="o",ls="none",mfc="none",mec=RUST,ms=9)]
    f.legend(handles=handles,loc="lower center",bbox_to_anchor=(.5,.005),frameon=False,ncol=3,fontsize=8)
    return f

def fig4(inp,res,en,cn):
    tr=lambda a,b:a if en else b
    table={(r["source"],r["feature"]):r for r in read(res/"textual_transitions.csv")}
    features=[("BM-021","relation_flag","Tang remembers us","唐仍记得我们"),("BM-022","relation_flag","Tang awaits the addressee","唐等候受话人"),
        ("BM-030","relation_flag","Neither wanted them to live¹","两方不愿他人存活¹"),("BM-031","relation_flag","Court as verifying agent","朝廷承担检验"),
        ("BM-030","name_flag","Both polity name anchors²","双侧政权词形²"),("BM-030","secondary_flag","Ruler, court or government","统治者或机构称谓")]
    f,a=plt.subplots(figsize=(6.45,2.95));f.subplots_adjust(left=.475,right=.98,top=.81,bottom=.18)
    a.set_xlim(-.5,3.5);a.set_ylim(5.55,-.55)
    for i,(s,k,eng,zh) in enumerate(features):
        r=table[s,k]
        for j,field in enumerate(("both","lost","gained","neither")):
            n=int(r[field]);hue=plt.get_cmap("GnBu")(.08+.72*n/18)
            a.add_patch(Rectangle((j-.49,i-.46),.98,.92,facecolor=hue,edgecolor="none"))
            a.text(j,i,str(n),ha="center",va="center",color="white" if n>=13 else INK,fontsize=10,fontweight="bold")
    a.axhline(3.5,c=INK,lw=.8);a.set_yticks(range(6),[s+"  "+tr(ee,zz) for s,k,ee,zz in features],fontsize=8)
    a.set_xticks(range(4),tr(["Both","P4 only","P5 only","Neither"],["两档均有","仅 P4","仅 P5","两档均无"]),fontsize=8)
    a.xaxis.tick_top();a.tick_params(length=0,pad=4);a.spines[:].set_visible(False)
    f.text(.025,.945,tr("Expression-level evidence in matched translations","同一源句配对译文中可定位的表达"),fontsize=10.5,fontweight="bold",color=INK)
    f.text(.035,.062,tr("¹ Negative desire directed at others’ survival.   ² Jiangnan or Southern Tang, plus Song.","¹ 核对否定意愿、受事与存活。   ² 江南一侧为 Jiangnan 或 Southern Tang，宋一侧为 Song。"),fontsize=7.55,color=MUTED)
    return f

def fig5(inp,res,en,cn):
    tr=lambda a,b:a if en else b
    report=json.loads((res/"results.json").read_text(encoding="utf8"))
    ns=report["jury_low_counts"]
    f,(a,b)=plt.subplots(1,2,figsize=(6.45,3.15),gridspec_kw={"width_ratios":[.94,1.22]})
    f.subplots_adjust(left=.09,right=.975,bottom=.225,top=.84,wspace=.27)
    a.set_title(tr("a   Three-judge full passes","a   三席一致判清单全过"),loc="left",fontweight="bold")
    a.bar(range(4),ns,color=[GRAY,TEAL,TEAL,TEAL],width=.56)
    for i,v in enumerate(ns):a.text(i,v+5,str(v),ha="center",va="bottom",fontsize=9)
    a.set(ylim=(0,295),yticks=[0,100,200],xticks=range(4));a.set_ylabel(tr("Translations (n = 308)","译文数（n = 308）"),fontsize=8.1)
    a.set_xlabel(tr("Judges giving holistic score ≤3","整句评分 ≤3 的裁判数"),fontsize=8.2)
    grid(a);b.axis("off");b.set_title(tr("b   What settles a judgement?","b   判读的依据如何核查"),loc="left",fontweight="bold")
    def block(y,head,one,two):
        b.plot([.01,.995],[y+.06]*2,c=GRID,lw=.8,transform=b.transAxes)
        b.text(.02,y,head,fontweight="bold",fontsize=8.7,color=TEAL,va="top",transform=b.transAxes)
        b.text(.02,y-.15,one,fontsize=8.0,va="top",transform=b.transAxes)
        b.text(.02,y-.30,two,fontsize=8.0,va="top",transform=b.transAxes)
    block(.94,tr("Jewels  ·  BM-084","珠宝题  ·  BM-084"),tr("Remainder mod 7: 1 → 5","除以 7 的余数由 1 变为 5"),tr("Smallest solution: 22 → 82","最小解由 22 变为 82"))
    block(.46,tr("Garrison oath  ·  BM-024","军中誓词  ·  BM-024"),"“does not die, does not retreat”",tr("Checklist: 3 passes    Holistic: 2/5","清单三项全过     整句 2/5"))
    return f

def render(inp,res,dest,preview):
    cn=cjk_face()
    dest.mkdir(parents=True,exist_ok=True);preview.mkdir(parents=True,exist_ok=True)
    for en in (False,True):
        plt.rcParams.update({"font.family":"DejaVu Sans" if en else cn,"font.size":8.8,"axes.titlesize":9.2,
             "text.color":INK,"axes.labelcolor":INK,"xtick.color":MUTED,"ytick.color":MUTED,
             "pdf.fonttype":42,"ps.fonttype":42,"axes.unicode_minus":False,"figure.facecolor":"white"})
        for n,draw in enumerate((fig1,fig2,fig3,fig4,fig5),1):
            fig=draw(inp,res,en,cn)
            if en:fig.savefig(dest/f"Fig{n}_EN.eps",format="eps",facecolor="white")
            else:
                fig.savefig(dest/f"Fig{n}_CN.pdf",metadata={"Title":f"Figure {n}","Author":""})
                fig.savefig(preview/f"Fig{n}.png",dpi=330,facecolor="white")
            plt.close(fig)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("inputs","results","vectors","screen"):p.add_argument(arg,type=Path)
    o=p.parse_args();render(o.inputs,o.results,o.vectors,o.screen)
