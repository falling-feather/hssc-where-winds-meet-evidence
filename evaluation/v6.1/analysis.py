"""Recompute the v6.1 within-source changes, empirical Pareto sets and textual evidence."""
import argparse
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
import re
import numpy as np

SEED=20261129
B=10000
SEATS=[f"M{i}" for i in range(1,7)]
OPTIONS=[(p,m) for p in ("P4","P5") for m in SEATS]

def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))

def write(path,rows):
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def interval(v):
    return np.quantile(v,[.025,.975],axis=0)

def block_weights(families):
    unique,index=np.unique(families,return_inverse=True)
    draws=np.random.default_rng(SEED).multinomial(len(unique),np.full(len(unique),1/len(unique)),size=B)
    return draws[:,index]

def nondominated(values):
    """One or many sets of alternatives. Larger is preferred on every axis; exact ties remain."""
    left=values[:,:,None,:];right=values[:,None,:,:]
    better=(left>=right).all(axis=-1)&(left>right).any(axis=-1)
    return ~better.any(axis=1)

def fixed_slope(x,y,weights):
    """For a complete source by deployment matrix, refit both sets of intercepts in every draw."""
    dx=x-x.mean(axis=1,keepdims=True);dy=y-y.mean(axis=1,keepdims=True)
    n=weights.sum(axis=1)
    sx=weights@dx;sy=weights@dy
    cross=weights@(dx*dy).sum(axis=1)-(sx*sy).sum(axis=1)/n
    squares=weights@(dx*dx).sum(axis=1)-(sx*sx).sum(axis=1)/n
    if np.any(squares<=0):raise ValueError("Unidentified within-source slope")
    return cross/squares

def adjusted_slopes(x,y,weights):
    """Multiple slopes with the same source/seat effects; weighted double demeaning by draw."""
    dx=x-x.mean(axis=1,keepdims=True);dy=y-y.mean(axis=1,keepdims=True)
    n=weights.sum(axis=1)
    sx=np.einsum("bs,smp->bmp",weights,dx,optimize=True);sy=weights@dy
    cross=np.einsum("bs,sp->bp",weights,np.einsum("smp,sm->sp",dx,dy),optimize=True)
    cross-=np.einsum("bmp,bm->bp",sx,sy)/n[:,None]
    product=np.einsum("bs,spq->bpq",weights,np.einsum("smp,smq->spq",dx,dx),optimize=True)
    product-=np.einsum("bmp,bmq->bpq",sx,sx)/n[:,None,None]
    return np.linalg.solve(product,cross[...,None])[...,0]

def court_as_examiner(text):
    court=r"\b(?:court|imperial government)\b"
    verb=r"(?:verify|test|inspect|determine|examine|authenticate|check)"
    active=re.search(court+r"\s+(?:must\s+|to\s+)(?:first\s+)?"+verb,text,re.I)
    passive=re.search(r"\b(?:verified|examined|inspected|tested|authenticated)\s+(?:first\s+)?by\s+the\s+(?:imperial\s+)?(?:court|government)\b",text,re.I)
    return (active or passive).group() if active or passive else ""

def linguistic_evidence(row):
    text=" ".join(row["english"].replace("’","'").split())
    def hit(pattern):
        found=re.search(pattern,text,re.I)
        return found.group() if found else ""
    source=row["source"]
    if source=="BM-021":
        name=hit(r"\bTang\b");rel=hit(r"\b(?:has(?: not|n't) forgotten us|remembers us)\b")
        if not name:rel=""
        extra=hit(r"\b(?:after all|I knew it)\b");feature="expectation_after_all_or_I_knew_it"
    elif source=="BM-022":
        name=hit(r"\bTang\b");rel=hit(r"\b(?:awaits you|is waiting for you)\b")
        if not name:rel=""
        extra=hit(r"\bTang (?:Dynasty|Empire)\b");feature="explicit_dynasty_or_empire"
    elif source=="BM-030":
        predicate=re.search(r"\b(?:wants?|wanted|wish(?:es|ed)?|care|cares|cared)\b",text,re.I)
        if predicate is None:raise ValueError(("Unrecognised predicate",row["task"]))
        subject=text[:predicate.start()]
        def subject_hit(pattern):
            v=re.search(pattern,subject,re.I)
            return v.group() if v else ""
        left=subject_hit(r"\b(?:Jiangnan|Southern Tang)\b");right=subject_hit(r"\bSong\b")
        name=" / ".join([left,right]) if left and right else ""
        rel=hit(r"\b(?:wants?|wanted|wish(?:es|ed)?)\s+(?:them|(?:those|the) people)\s+to\s+(?:survive|live)\b")
        if not (subject_hit(r"\bneither\b") and subject_hit(r"\b(?:nor|or)\b")
                and subject_hit(r"\b(?:Jiangnan|Southern (?:Tang|State|Kingdom))\b") and subject_hit(r"\b(?:Song|Northern Court)\b")):
            raise ValueError(("Unrecognised paired negation",row["task"]))
        extra=subject_hit(r"\b(?:rulers?|court|government)\b");feature="ruler_court_government_in_paired_subject"
        cared=hit(r"\b(?:care|cares|cared)\s+if\s+(?:they|their people)\s+(?:live|lived|survive|survived)\b")
        if bool(rel)==bool(cared):raise ValueError(("Check BM-030 stance",row["task"],text))
    elif source=="BM-031":
        name=hit(r"\bSong\b");rel=court_as_examiner(text)
        extra=hit(r"\b(?:court|imperial government)\b");feature="any_court_or_government"
    else:raise ValueError(source)
    return dict(**row,name_anchor=name,relation_anchor=rel,secondary_feature=feature,secondary_anchor=extra,
                alternative_anchor=(cared if source=="BM-030" else ""),name_flag=int(bool(name)),
                relation_flag=int(bool(rel)),secondary_flag=int(bool(extra)),length=len(row["english"]))

def pareto(rows,sources,weights):
    indexed={(r["source"],r["prompt"],r["seat"]):r for r in rows}
    data=np.array([[[int(indexed[s,p,m]["within_cap"]),int(int(indexed[s,p,m]["a"])>=4),int(indexed[s,p,m]["a"])]
                    for p,m in OPTIONS] for s in sources],dtype=int)
    n=len(sources);counts=data.sum(axis=0);observed=nondominated(counts[None,:,:2])[0]
    mean_front=nondominated(counts[None,:][:,:,[0,2]])[0]
    totals=(weights@data.reshape(n,-1)).reshape(-1,len(OPTIONS),3)
    stability=nondominated(totals[:,:,:2]).mean(axis=0)
    stability_mean=nondominated(totals[:,:,[0,2]]).mean(axis=0)
    bounds=interval(totals/weights.sum(axis=1)[:,None,None])
    answer=[]
    for j,(p,m) in enumerate(OPTIONS):
        answer.append(dict(prompt=p,seat=m,n=n,within_cap=int(counts[j,0]),a4=int(counts[j,1]),mean_a=counts[j,2]/n,
                            cap_lo=bounds[0,j,0],cap_hi=bounds[1,j,0],a4_lo=bounds[0,j,1],a4_hi=bounds[1,j,1],
                            frontier=int(observed[j]),bootstrap_front=stability[j],mean_frontier=int(mean_front[j]),
                            mean_bootstrap_front=stability_mean[j]))
    return answer

def run(indir,out):
    out.mkdir(parents=True,exist_ok=True)
    initial=read(indir/"first_draws.csv");first=[r for r in initial if r["prompt"] in ("P4","P5")]
    src=sorted({r["source"] for r in first});fam={r["source"]:r["family"] for r in first}
    screen={r["source"]:r["screen_evidence"]=="1" for r in first}
    assert len(initial)==2844 and len(src)==79 and len(set(fam.values()))==44 and sum(screen.values())==58
    paired=read(indir/"form_pairs.csv");by={(r["source"],r["seat"],int(r["rep"])):r for r in paired}
    idx={(r["source"],r["seat"],r["prompt"]):r for r in first}
    assert len(by)==len(paired)==1422 and len(idx)==len(first)==948
    weights=block_weights([fam[s] for s in src])
    frontier=pareto(first,src,weights)
    screen_sources=[s for s in src if screen[s]]
    direct=pareto(first,screen_sources,block_weights([fam[s] for s in screen_sources]))
    write(out/"pareto_all.csv",frontier);write(out/"pareto_screen.csv",direct)
    pairs=[];changes=defaultdict(Counter)
    for s in src:
        for m in SEATS:
            a,b=idx[s,m,"P4"],idx[s,m,"P5"];form=by[s,m,1]
            l4,l5=[int(form[k+"_length"]) for k in ("P4","P5")]
            c4,c5=[int(r["within_cap"]) for r in (a,b)];v4,v5=int(a["a"]),int(b["a"])
            assert (c4,c5)==(int(l4<=int(form["cap"])),int(l5<=int(form["cap"])))
            pairs.append(dict(source=s,family=fam[s],seat=m,l4=l4,l5=l5,a4=v4,a5=v5,c4=c4,c5=c5))
            changes[c4,c5][int(np.sign(v5-v4))]+=1
    transition=[dict(p4=i,p5=j,decline=changes[i,j][-1],same=changes[i,j][0],rise=changes[i,j][1],n=sum(changes[i,j].values())) for i in (0,1) for j in (0,1)]
    write(out/"paired_first_draws.csv",pairs);write(out/"cap_transitions.csv",transition)
    def matrix(field):return np.array([r[field] for r in pairs],dtype=float).reshape(len(src),len(SEATS))
    length=matrix("l4")-matrix("l5");y=matrix("a5")-matrix("a4");c=matrix("c5")-matrix("c4")
    coefficients=[]
    for label,mask in (("all",np.ones(len(src),dtype=bool)),("screen",np.array([screen[s] for s in src]))):
        subset_family=np.array([fam[s] for s,keep in zip(src,mask) if keep])
        w=weights if label=="all" else block_weights(subset_family)
        omit=(np.unique(subset_family)[:,None]!=subset_family[None,:]).astype(int)
        for scale,x in (("10_char_shorter",length/10),("10_pct_shorter",10*length/matrix("l4"))):
            xx,yy=x[mask],y[mask];est=fixed_slope(xx,yy,np.ones((1,len(xx))))[0];lo,hi=interval(fixed_slope(xx,yy,w))
            deleted=fixed_slope(xx,yy,omit)
            coefficients.append(dict(sample=label,scale=scale,n=int(xx.size),slope=est,lower=lo,upper=hi,
                                     leave_one_family_min=deleted.min(),leave_one_family_max=deleted.max()))
        x3=np.stack((length/10,matrix("l4")/10,matrix("a4")),axis=2)[mask]
        y3=y[mask]
        baseline=adjusted_slopes(x3,y3,np.ones((1,len(x3))))[0,0]
        sims=adjusted_slopes(x3,y3,w)[:,0];loo=adjusted_slopes(x3,y3,omit)[:,0];lo,hi=interval(sims)
        coefficients.append(dict(sample=label,scale="10_char_shorter_adjusted_P4_length_and_grade",n=int(y3.size),
                                 slope=baseline,lower=lo,upper=hi,leave_one_family_min=loo.min(),leave_one_family_max=loo.max()))
        dy4=(matrix("a5")>=4).astype(float)-(matrix("a4")>=4).astype(float)
        binary=fixed_slope(length[mask]/10,dy4[mask],np.ones((1,len(y3))))[0]
        low,high=interval(fixed_slope(length[mask]/10,dy4[mask],w));dels=fixed_slope(length[mask]/10,dy4[mask],omit)
        coefficients.append(dict(sample=label,scale="10_char_shorter_binary_grade_at_least_4",n=int(y3.size),
                                 slope=binary,lower=low,upper=high,leave_one_family_min=dels.min(),leave_one_family_max=dels.max()))
    write(out/"paired_length_fidelity_model.csv",coefficients)
    def paired_estimate(x):
        means=x.reshape(len(src),-1).mean(axis=1)
        return [float(means.mean()),*map(float,interval((weights@means)/weights.sum(axis=1)))]
    ordered=[by[s,m,k] for s in src for m in SEATS for k in (1,2,3)]
    form={}
    for field in ("length","mdd","entropy"):
        a=np.array([[float(r[ph+"_"+field]) for r in ordered] for ph in ("P4","P5")])
        delta=a[1]-a[0]
        form[field]=dict(p4=a[0].mean(),p5=a[1].mean(),contrast=paired_estimate(delta),quartiles=list(np.quantile(delta,[.25,.5,.75])))
        if field=="length":
            form["length"]["signs"]=[int((delta<0).sum()),int((delta==0).sum()),int((delta>0).sum())]
    form["first_fidelity"]=paired_estimate(y);form["first_cap"]=paired_estimate(c)
    evidence=[linguistic_evidence(r) for r in read(indir/"political_outputs.csv")]
    assert len(evidence)==len({(r['source'],r['seat'],r['rep'],r['prompt']) for r in evidence})==144
    write(out/"textual_evidence_144.csv",evidence)
    summaries=[];groups=defaultdict(dict)
    for r in evidence:groups[r['source'],r['seat'],r['rep']][r['prompt']]=r
    for s in sorted({r["source"] for r in evidence}):
        g=[v for k,v in groups.items() if k[0]==s]
        assert len(g)==18 and all(set(x)=={"P4","P5"} for x in g)
        for field in ("name_flag","relation_flag","secondary_flag"):
            n=Counter((z["P4"][field],z["P5"][field]) for z in g)
            summaries.append(dict(source=s,feature=field,p4=n[1,1]+n[1,0],p5=n[1,1]+n[0,1],both=n[1,1],lost=n[1,0],gained=n[0,1],neither=n[0,0]))
    write(out/"textual_transitions.csv",summaries)
    stable_names=[v for k,v in groups.items() if k[0]=="BM-030" and all(r["name_flag"] for r in v.values())]
    conditional=Counter((g["P4"]["secondary_flag"],g["P5"]["secondary_flag"]) for g in stable_names)
    write(out/"BM030_stable_names.csv",[dict(p4_institution=i,p5_institution=j,pairs=conditional[i,j],denominator=len(stable_names))
                                        for i in (0,1) for j in (0,1)])
    dedup=[]
    for s in sorted({r["source"] for r in evidence}):
        for p in ("P4","P5"):
            texts={r['english']:r for r in evidence if r['source']==s and r['prompt']==p}
            dedup.append(dict(source=s,prompt=p,distinct_strings=len(texts),
                              **{f:sum(r[f] for r in texts.values()) for f in ("name_flag","relation_flag","secondary_flag")}))
    write(out/"unique_wordings_sensitivity.csv",dedup)
    def full(r):return all(r[k]=="Pass" for k in ("b1","b2","b3"))
    perfect=[r for r in initial if full(r)];warnings=[r for r in perfect if int(r["a"])<=3]
    primary={r["candidate"]:r for r in initial};jury=defaultdict(dict)
    for r in read(indir/"panel.csv"):jury[r["candidate"]][r["judge"]]=r
    assert len(jury)==474 and all(set(g)=={"Opus","GLM","Kimi"} for g in jury.values())
    agreed=[g for g in jury.values() if all(full(r) for r in g.values())]
    distribution=Counter(sum(int(r["a"])<=3 for r in g.values()) for g in agreed)
    human=read(indir/"author_means.csv");p5=[(primary[r["candidate"]],float(r["h"])) for r in human if primary[r["candidate"]]["prompt"]=="P5"]
    decisions=[]
    for score in ("A","B","Qgate"):
        def pass_gate(r):
            if score=="A":return int(r["a"])>=4
            if score=="B":return float(r["b"])>=4
            if "NA" in (r["b1"],r["b2"],r["b3"]):return None
            return int(r["a"])>=4 and int(r["within_cap"])==1 and "Fail" not in (r["b1"],r["b2"],r["b3"])
        records=[(pass_gate(r),v) for r,v in p5];assert all(d is not None for d,v in records)
        decisions.append(dict(score=score,total=len(records),low=sum(v<=2.5 for d,v in records),passed_low=sum(d and v<=2.5 for d,v in records),
                  high=sum(v>=4 for d,v in records),passed_high=sum(d and v>=4 for d,v in records),
                  middle=sum(2.5<v<4 for d,v in records),all_pass=sum(d for d,v in records)))
    write(out/"same_p5_decisions.csv",decisions)
    report=dict(seed=SEED,replicates=B,form=form,frontier=[r for r in frontier if r['frontier']],
                mean_frontier=[r['seat']+'/'+r['prompt'] for r in frontier if r['mean_frontier']],
                screen_frontier=[r['seat']+'/'+r['prompt'] for r in direct if r['frontier']],slopes=coefficients,
                full_pass=len(perfect),warning=len(warnings),full_pass_sources=len({r['source'] for r in warnings}),
                jury_unanimous=len(agreed),jury_low_counts=[distribution[k] for k in range(4)],
                human_full=sum(full(primary[r["candidate"]]) for r in human),
                human_full_low=sum(full(primary[r["candidate"]]) and float(r['h'])<=3 for r in human))
    (out/"results.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return report

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input",type=Path);cli.add_argument("output",type=Path)
    args=cli.parse_args();run(args.input,args.output)
