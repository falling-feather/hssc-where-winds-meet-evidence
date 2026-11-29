"""Assemble print-resolution figure atlases and browser previews from the released vector files."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

import fitz
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.textpath import TextToPath

from figures import cjk_face

PAGES = ("1","2","3","4","5","S1","S2","S3")
W,H = 595,510
MARGIN = 31
INK="#182F37"
TEAL="#08796C"
GRAY="#52686D"


def break_lines(text,font,size,width,english):
    metric=TextToPath()
    prop=FontProperties(family=font,size=size)
    def measure(s):
        return metric.get_text_width_height_descent(s,prop,ismath=False)[0]
    tokens=text.split() if english else re.findall(r"[A-Za-z0-9]+(?:[’'./–≥≤%+-][A-Za-z0-9]+)*|.",text)
    lines=[]
    current=""
    for token in tokens:
        join=" " if english and current else ""
        candidate=current+join+token
        punctuation=not english and token in "，。！？；：、）》”%）"
        if current and measure(candidate)>width and not punctuation:
            lines.append(current.rstrip())
            current=token.lstrip()
        else:
            current=candidate
    if current:lines.append(current.rstrip())
    return lines


def primary_english_captions(figures):
    doc=(figures/"Figure_legends_EN.txt").read_text(encoding="utf8")
    captions={}
    for line in doc.splitlines():
        m=re.match(r"Figure ([1-5])\. (.+?\.) (.+)",line)
        if m:captions[m[1]]=(m[2].rstrip("."),m[3])
    if set(captions)!=set(PAGES[:5]):raise ValueError("Missing captions for one or more original figures.")
    return captions


def english_originals(figures,tmp):
    command=os.environ.get("GHOSTSCRIPT") or next((p for key in ("gs","gswin64c","rungs") if (p:=shutil.which(key))),None)
    if not command:raise RuntimeError("Install Ghostscript, or set GHOSTSCRIPT to its executable.")
    pdfs={}
    for n in PAGES[:5]:
        source=figures/f"Fig{n}_EN.eps"
        output=tmp/f"Fig{n}_EN.pdf"
        subprocess.run([command,"-dSAFER","-dBATCH","-dNOPAUSE","-dEPSCrop","-sDEVICE=pdfwrite",
                        "-sOutputFile="+str(output),str(source)],check=True,capture_output=True,timeout=60)
        pdfs[n]=output
    return pdfs


def add_page(atlas,source,number,title,caption,language,font,tmp):
    en=language=="EN"
    with fitz.open(source) as art:
        if len(art)!=1:raise ValueError(f"{source.name} must contain a single vector page.")
        shape=art[0].rect
        title_size=12.0
        body_size=9.2
        title_lines=break_lines(title,font,title_size,W-2*MARGIN,en)
        lines=break_lines(caption,font,body_size,W-2*MARGIN-3,en)
        note_h=16*len(title_lines)+12.6*len(lines)+5
        max_art_h=H-49-20-25-note_h
        art_w=min(W-2*MARGIN,max_art_h*shape.width/shape.height)
        art_h=art_w*shape.height/shape.width
        y0=47
        x0=(W-art_w)/2
        block_y=y0+art_h+14
        fig=plt.figure(figsize=(W/72,H/72),facecolor="white")
        def place(x,y,text,**kwargs):
            fig.text(x/W,1-y/H,text,va="top",fontfamily=font,**kwargs)
        place(MARGIN,17,"Where Winds Meet   /   Translation evidence v6.1" if en else "《燕云十六声》英译研究   /   v6.1 图册",fontsize=8.3,color=GRAY)
        label=("Figure " if en else "图 ")+number
        place(W-MARGIN,17,label,fontsize=8.3,ha="right",color=TEAL,weight="bold")
        fig.add_artist(Line2D([MARGIN/W,1-MARGIN/W],[1-33/H]*2,transform=fig.transFigure,color="#C9D8D4",lw=.7))
        for s in title_lines:
            place(MARGIN,block_y,s,fontsize=title_size,color=INK,weight="bold")
            block_y+=16
        block_y+=4
        for s in lines:
            place(MARGIN,block_y,s,fontsize=body_size,color=INK)
            block_y+=12.6
        if block_y>H-17:raise ValueError(f"Caption overflow on {label} {language}.")
        background=tmp/f"page-{language}-{number}.pdf"
        fig.savefig(background,metadata={"Author":"","Title":label})
        plt.close(fig)
        page=atlas.new_page(width=W,height=H)
        with fitz.open(background) as template:
            page.show_pdf_page(page.rect,template,0)
        page.show_pdf_page(fitz.Rect(x0,y0,x0+art_w,y0+art_h),art,0)


def render(figures,dest,previews):
    figures=figures.resolve();dest.mkdir(parents=True,exist_ok=True);previews.mkdir(parents=True,exist_ok=True)
    labels=json.loads((figures/"atlas_text.json").read_text(encoding="utf8"))
    originals=primary_english_captions(figures)
    plt.rcParams.update({"pdf.fonttype":42,"axes.unicode_minus":False})
    with TemporaryDirectory(prefix="atlas-",dir=dest) as td:
        tmp=Path(td);en_files=english_originals(figures,tmp)
        for language,font in (("EN","DejaVu Sans"),("CN",cjk_face())):
            en=language=="EN"
            with fitz.open() as atlas:
                outline=[]
                for i,number in enumerate(PAGES,1):
                    data=labels[number]
                    if en and number in originals:title,caption=originals[number]
                    else:
                        title,caption=(data["en_title"],data["en"]) if en else (data["zh_title"],data["zh"])
                    if number.startswith("S"):
                        source=figures/"supplementary"/f"Fig{number}_{language}.pdf"
                    else:
                        source=en_files[number] if en else figures/f"Fig{number}_CN.pdf"
                        with fitz.open(source) as visual:
                            pix=visual[0].get_pixmap(matrix=fitz.Matrix(175/72,175/72),alpha=False)
                            pix.save(previews/f"Fig{number}_{language}.png")
                    add_page(atlas,source,number,title,caption,language,font,tmp)
                    outline.append([1,("Fig. " if en else "图 ")+number+"  "+title,i])
                atlas.set_toc(outline)
                atlas.set_metadata({"title":"Where Winds Meet v6.1 | Figure atlas" if en else "《燕云十六声》英译研究 v6.1 科研图册","author":""})
                atlas.save(dest/f"figure-atlas-{language}.pdf",garbage=4,deflate=True)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("figures",type=Path)
    cli.add_argument("output",type=Path)
    cli.add_argument("previews",type=Path)
    opts=cli.parse_args();render(opts.figures,opts.output,opts.previews)
