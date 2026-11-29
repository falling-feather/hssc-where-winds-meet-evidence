"""Independent checks of the numerical and linguistic results in this release."""
from collections import Counter,defaultdict
import csv
import json
from pathlib import Path
from statistics import mean
from math import comb
import sys
import numpy as np

def read(path):
    with path.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))

def ordinal(units):
    counts=np.zeros((5,5),float)
    for values in units:
        if len(values)<2:continue
        h=np.bincount(np.asarray(values,dtype=int)-1,minlength=5)
        counts+=(np.outer(h,h)-np.diag(h))/(len(values)-1)
    margins=counts.sum(axis=1);mid=margins.cumsum()-margins/2
    dist=(mid[:,None]-mid[None,:])**2
    return 1-(counts*dist).sum()*(margins.sum()-1)/(np.outer(margins,margins)*dist).sum()

def check(base):
    files=base/"inputs";out=base/"results";r=read(files/"first_draws.csv")
    assert len(r)==len({v["candidate"] for v in r})==2844
    cases=json.loads((files/"case_evidence.json").read_text(encoding="utf8"))
    assert {k:len(cases[k]["en"]) for k in ("X12660","X10014","X10495")}=={"X12660":100,"X10014":78,"X10495":73}
    assert all(x["bm_id"]=="BM-030" and "Required terminology" not in x["prompt"] for x in cases["prompts_BM030"])
    assert (cases["X11916"]["a"],cases["X11916"]["b"])==(2,["Pass"]*3)
    assert cases["X11637"]["b"]==["Pass","Fail","Pass"] and "5 left over" in cases["X11637"]["en"]
    assert all(min(k for k in range(1,106) if (k%3,k%5,k%7)==(1,2,rem))==answer for rem,answer in ((1,22),(5,82)))
    assert "dough" in cases["U02"]["en"] and "noodles" in cases["U24"]["en"]
    near=[x for x in r if x["prompt"] in ("P4","P5")]
    options=sorted({(x["prompt"],x["seat"]) for x in near})
    for is_screen,path in ((False,"pareto_all.csv"),(True,"pareto_screen.csv")):
        cohort=[x for x in near if not is_screen or x["screen_evidence"]=="1"]
        families=sorted({x["family"] for x in cohort});count=np.zeros((len(families),len(options),3),int)
        for x in cohort:
            i=families.index(x["family"]);j=options.index((x["prompt"],x["seat"]))
            count[i,j]+=[int(x["within_cap"]),int(int(x["a"])>=4),int(x["a"])]
        target=read(out/path)
        assert options==[(x["prompt"],x["seat"]) for x in target]
        def scalar(points):
            return [not any(x>=xi and y>=yi and (x,y)!=(xi,yi) for x,y in points) for xi,yi in points]
        orig=count.sum(axis=0)
        for column,which in (("frontier",1),("mean_frontier",2)):
            assert scalar(list(zip(orig[:,0],orig[:,which])))==[bool(int(v[column])) for v in target]
        bootstrap=np.random.default_rng(20261129).multinomial(len(families),[1/len(families)]*len(families),size=10000)
        totals=(bootstrap@count.reshape(len(families),-1)).reshape(-1,len(options),3)
        for column,which in (("bootstrap_front",1),("mean_bootstrap_front",2)):
            frequency=np.sum([scalar(list(zip(m[:,0],m[:,which]))) for m in totals],axis=0)/len(bootstrap)
            np.testing.assert_allclose(frequency,[float(x[column]) for x in target],rtol=0,atol=1.e-12)
    pairs=read(out/"paired_first_draws.csv");coefrows=read(out/"paired_length_fidelity_model.csv")
    for group in ("all","screen"):
        eligible={v["source"] for v in near if group=="all" or v["screen_evidence"]=="1"}
        p=[x for x in pairs if x["source"] in eligible];u=sorted(eligible);s=sorted({x["seat"] for x in p})
        dummy=np.array([[1]+[int(x["source"]==k) for k in u[1:]]+[int(x["seat"]==k) for k in s[1:]] for x in p])
        l4,l5,a4,a5=[np.array([float(x[k]) for x in p]) for k in ("l4","l5","a4","a5")]
        for r0 in (r0 for r0 in coefrows if r0["sample"]==group):
            k=r0["scale"];x=(l4-l5)/10;y=a5-a4
            if k=="10_pct_shorter":x=10*(l4-l5)/l4
            if "binary" in k:y=(a5>=4).astype(int)-(a4>=4).astype(int)
            matrix=np.column_stack((x,dummy,l4,a4)) if "adjusted" in k else np.column_stack((x,dummy))
            answer=np.linalg.lstsq(matrix,y,rcond=None)[0][0]
            assert abs(answer-float(r0["slope"]))<1e-11,(group,k,answer)
    text=read(out/"textual_evidence_144.csv")
    assert len(text)==144 and len({v["source"] for v in text})==4 and len({v["family"] for v in text})==3
    assert len([v for v in text if v['source']=='BM-031' and v['relation_flag']=='0'])==1
    exception=next(v for v in text if v["source"]=="BM-031" and v["relation_flag"]=="0")
    assert (exception["seat"],exception["prompt"],exception["rep"])==("M5","P5","2") and "gift to the Song Court" in exception["english"]
    for v in text:
        plain=" ".join(v["english"].replace("’","'").split()).lower()
        for k in ("name_anchor","relation_anchor","secondary_anchor","alternative_anchor"):
            assert all(t.lower() in plain for t in v[k].split(" / "))
        if v["source"]=="BM-030":
            indifference=v["seat"]=="M6" or (v['seat'],v['prompt'],v['rep']) in (("M5","P4","1"),("M5","P5","2"))
            assert bool(int(v["relation_flag"]))== (not indifference)
    stable=read(out/"BM030_stable_names.csv")
    assert [int(x["pairs"]) for x in stable]==[7,0,5,2] and all(x["denominator"]=="14" for x in stable)
    alt=next(v for v in text if (v["source"],v["seat"],v["prompt"],v["rep"])==("BM-030","M1","P5","2"))
    assert len(alt["english"])==83 and "the Jiangnan state nor the Song court" in alt["english"]
    high=read(files/"author_means.csv");raw=read(files/"author_ratings.csv")
    grouped=defaultdict(list)
    for v in raw:grouped[v["candidate"]].append(int(v["rating"]))
    assert all(abs(mean(grouped[x["candidate"]])-float(x["h"]))<1e-9 for x in high)
    assert len(high)==238 and len(raw)==284
    assert round(ordinal(grouped.values()),3)==.042
    counts=Counter(len(v) for v in grouped.values());assert counts=={1:196,2:38,3:4}
    threshold=read(out/"same_p5_decisions.csv")
    assert [(int(x["passed_low"]),int(x["passed_high"]),int(x["all_pass"])) for x in threshold]==[(1,29,34),(4,47,58),(0,26,29)]
    all_labels=defaultdict(list)
    for x in read(files/"panel.csv"):all_labels[x["candidate"]].append(x)
    tally=Counter(sum(int(y["a"])<=3 for y in m) for m in all_labels.values() if all(all(y[b]=="Pass" for b in ("b1","b2","b3")) for y in m))
    assert tally=={0:256,1:33,2:13,3:6}
    assert round(ordinal([[int(v["a"]) for v in unit] for unit in all_labels.values()]),3)==.572
    rankings=defaultdict(lambda:defaultdict(list))
    for m in all_labels.values():
        for v in m:rankings[v['judge']][v['seat']].append(int(v['a']))
    rank=[]
    for seats in rankings.values():
        y=[sum(seats[k]) for k in sorted(seats)]
        rank.append([1+sum(w<a for w in y)+(sum(w==a for w in y)-1)/2 for a in y])
    centered=np.array(rank)-3.5
    assert round((centered.sum(axis=0)**2).sum()/(3*(centered**2).sum()),3)==.975
    sums=[sum(int(x[col]) for x in read(files/"numerical_coverage.csv")) for col in ("n","numbers_found","parsed","matched")]
    assert sums==[1296,1290,940,939]
    audit=defaultdict(list)
    for x in read(files/"numerical_author_audit.csv"):audit[x['source']].append(x)
    for r0 in read(files/"numerical_weighted_results.csv"):
        total=low=highb=0
        for group in audit.values():
            n=len(group);N=int(group[0]['population']);x=sum(r['outcome']==r0['outcome'] for r in group);total+=N*x/n
            feasible=[]
            for k in range(x,N-n+x+1):
                vals=[(i,comb(k,i)*comb(N-k,n-i)) for i in range(max(0,n+k-N),min(n,k)+1)]
                if min(sum(v for i,v in vals if i>=x),sum(v for i,v in vals if i<=x))*40*len(audit)>=comb(N,n):feasible.append(k)
            low+=min(feasible);highb+=max(feasible)
        np.testing.assert_allclose(np.array([total,low,highb])/356,[float(r0[k]) for k in ("weighted_share","lower","upper")],rtol=0,atol=1e-12)
    logs=read(files/"gemini_glossary_token_pairs.csv")
    assert len(logs)==11 and round(mean(int(v["full_input"])-int(v["matched_input"]) for v in logs),1)==429.9
    print("PASS: two Pareto definitions, two source cohorts, 10,000 draws, eight fixed-effect slopes, 144 texts, matched thresholds, panel and numerical cases.")

if __name__=="__main__":check(Path(sys.argv[1]))
