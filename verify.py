"""在本仓库根目录运行 python verify.py，仅需 Python 标准库。"""
import csv
import gzip
import json
from collections import Counter,defaultdict
from io import BytesIO,StringIO
from pathlib import Path
from statistics import correlation,mean
from zipfile import ZipFile

root=Path(__file__).resolve().parent
batch=root/"human-ratings/WWM-HUMAN-B01-20261125"
def csvrows(path,sep=","):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f,delimiter=sep))
def lines(path):
    with gzip.open(path,mode="rt",encoding="utf8") as f:return [json.loads(x) for x in f]


def verify_panel(index, translations):
    package = root / "evaluation/WWM-PANEL474-20261126-v1.zip"
    with ZipFile(package) as archive:
        assert archive.testzip() is None

        def sheet(name):
            return list(csv.DictReader(StringIO(archive.read(name).decode("utf-8-sig"), newline="")))

        plan = json.loads(archive.read("冻结方案.json"))
        report = json.loads(archive.read("验收摘要.json"))
        cases = {c["blind_id"]: c for c in map(json.loads, archive.read("匿名候选.jsonl").splitlines())}
        sample = {r["blind_id"]: r for r in sheet("内部对照.csv")}
        assert report["批次"] == plan["run"] == package.stem
        assert cases.keys() == sample.keys() and len(sample) == plan["candidates"] == 474
        assert set(plan["models"]) == set(report["裁判"]) == {"Kimi", "GLM"}
        expected = {(bid, track) for bid in sample for track in ("A", "B")}
        for bid, row in sample.items():
            origin = index[row["candidate"]]
            assert all(row[k] == origin[k] for k in ("seat", "task", "source", "condition"))
            assert cases[bid]["candidate_en"] == translations[row["seat"], row["task"]]["english"]
        for who, summary in report["裁判"].items():
            scores = sheet(who + "/已验收盲评分.csv")
            assert len(scores) == len(expected) and {(r["盲号"], r["轨道"]) for r in scores} == expected
            assert summary["双轨齐全的译文"] == len(sample)
            assert Counter(r["轨道"] for r in scores) == summary["各轨验收数"]
            assert Counter(r["调用方式"] for r in scores) == summary["验收记录的调用方式"]
            for row in scores:
                bid = row["盲号"]
                assert row["候选编号"] == sample[bid]["candidate"]
                assert (row["待译中文"], row["候选英文"]) == (cases[bid]["source_zh"], cases[bid]["candidate_en"])
                if row["轨道"] == "B":
                    assert all(row[k] in ("Pass", "Partial", "Fail", "NA") for k in ("B1", "B2", "B3"))
                elif row["状态"] == "scored":
                    assert all(row[k] in ("1", "2", "3", "4", "5") for k in ("A自然度", "A功能分"))
            flagged = {(r["盲号"], item) for r in scores for item in r["逐字引文待核项"].split()}
            review = sheet(who + "/逐字引文待核.csv")
            assert len(review) == len(flagged) == summary["待核引文处数"]
            assert {(r["盲号"], r["核验项"]) for r in review} == flagged
            assert all(r["候选英文"] == cases[r["盲号"]]["candidate_en"] and r["裁判引文"].strip() not in r["候选英文"] for r in review)
        return len(expected) * len(report["裁判"])


def verify_closure(entry,index,translations,retained,human):
    with ZipFile(root/entry["package"]) as z:
        assert z.testzip() is None
        def sheet(name):
            return list(csv.DictReader(StringIO(z.read(name).decode("utf-8-sig"),newline="")))
        with ZipFile(BytesIO(z.read("原发匿名题包.zip"))) as issued:
            source={r["blind_id"]:r for r in map(json.loads,issued.read("candidates.jsonl").splitlines())}
        with ZipFile(BytesIO(z.read("Opus原始回包.zip"))) as returned:
            run=json.loads(returned.read("run.json"));events=list(map(json.loads,returned.read("scores.jsonl").splitlines()))
        assert run["package_id"]==entry["id"] and len(events)==948
        raw={(r["blind_id"],r["track"]):r for r in events}
        assert len(raw)==948 and set(raw)=={(bid,t) for bid in source for t in ("A","B")}
        key=json.loads(z.read("盲号到生成任务.json"))
        assert key.keys()==source.keys()
        for bid,k in key.items():
            assert source[bid]["candidate_en"]==translations["M4",k["task"]]["english"]
        full=sheet("图表数据/新版六席首轮主评.csv")
        main={r["候选编号"]:r for r in full}
        assert len(main)==len(full)==entry["primary_first_draws"]==2844 and main.keys()==index.keys()
        old={(r["seat"],r["task"]):r for r in retained}
        for cid,r in main.items():
            i=index[cid];slot=i["seat"],i["task"]
            assert (r["席位"],r["生成任务"],r["源文"],r["提示档"])==(*slot,i["source"],i["condition"])
            assert r["候选英文"]==translations[slot]["english"]
            labels=[r[k] for k in ("B1","B2","B3")]
            if slot[0]=="M4":
                bid=r["Opus盲号"];a=raw[bid,"A"];b=raw[bid,"B"]
                assert key[bid]["task"]==slot[1] and a["status"]==b["status"]=="scored"
                assert [int(r["A自然度"]),int(r["A功能分"])]==[a["naturalness"],a["functional_fidelity"]]
                assert labels==[v["label"] for v in sorted(b["items"],key=lambda v:v["criterion_id"])]
            else:
                o=old[slot];assert labels==[o[k] for k in ("B1","B2","B3")]
                assert float(r["A自然度"])==float(o["naturalness"]) and float(r["A功能分"])==float(o["functional_A"])
        panel=sheet("图表数据/三裁判同文逐候选.csv")
        subjects={r["候选编号"] for r in panel}
        assert len(subjects)==entry["three_judge_candidates"]==474
        assert len(panel)==1422 and {(r["候选编号"],r["裁判"]) for r in panel}=={(c,j) for c in subjects for j in ("Opus","GLM","Kimi")}
        with ZipFile(root/"evaluation/WWM-PANEL474-20261126-v1.zip") as previous:
            judges={}
            for who in ("Kimi","GLM"):
                rows=csv.DictReader(StringIO(previous.read(who+"/已验收盲评分.csv").decode("utf-8-sig"),newline=""))
                judges[who]={(r["候选编号"],r["轨道"]):r for r in rows}
        for r in panel:
            cid=r["候选编号"];j=r["裁判"]
            a=b=main[cid]
            if j!="Opus":a,b=judges[j][cid,"A"],judges[j][cid,"B"]
            assert all(r[k]==a[k] for k in ("A自然度","A功能分")) and all(r[k]==b[k] for k in ("B1","B2","B3"))
        observed=defaultdict(list)
        for r in human:observed[r["candidate"]].append(int(r["holistic_H"]))
        paired=sheet("图表数据/人工整句同文对照.csv")
        assert len(paired)==len(observed)==entry["human_holistic_candidates"]==238
        assert {r["候选编号"] for r in paired}==observed.keys() and len(subjects & observed.keys())==35
        for r in paired:
            cid=r["候选编号"];assert float(r["H"])==mean(observed[cid]) and float(r["A"])==float(main[cid]["A功能分"])
        stats=json.loads(z.read("图表数据/人工校准与敏感性.json"))["保守集"]["全部现有档位"]
        h=[float(r["H"]) for r in paired]
        assert all(abs(correlation([float(r[k]) for r in paired],h)-v)<1e-10 for k,v in zip(("A","B","Q"),stats["Pearson"]))


def main():
    inv=json.loads((root/"inventory.json").read_text(encoding="utf8"))
    src=csvrows(root/"corpus/sources.csv");assert len(src)==100 and len({r["source"] for r in src})==100
    j=lines(root/"protocol/translation_prompts.jsonl.gz");assert len(j)==len({r["task_id"] for r in j})==1433
    trs=lines(root/"generation/translations.jsonl.gz")
    cells={(r["seat"],r["task"]):r for r in trs}
    assert len(trs)==len(cells)==8598 and sum(r["prompt"]!="P2-full" for r in trs)==8532
    idx={r["candidate"]:r for r in csvrows(root/"generation/first_draw_index.csv")};assert len(idx)==2844
    assert all(cells[r["seat"],r["task"]]["replicate"]==1 and cells[r["seat"],r["task"]]["source"]==r["source"] for r in idx.values())
    panel_count=verify_panel(idx,cells)
    judge=lines(root/"evaluation/opus_historical.jsonl.gz");retained=[r for r in judge if r["applicable_to_current_text"]]
    assert len(judge)==2843 and len(retained)==2370
    assert all(cells[r["seat"],r["task"]]["english"]==r["rated_english"] for r in retained)
    rules=csvrows(root/"protocol/criteria.csv");assert set(Counter(r["source"] for r in rules).values())=={3} and len(rules)==237
    h=csvrows(batch/"all_observations.csv");strict=csvrows(batch/"conservative_numeric.csv");s=json.loads((batch/"summary.json").read_text(encoding="utf8"))
    assert len(h)==len({r["observation"] for r in h})==s["received_observations"]
    assert all(idx[r["candidate"]]["task"]==r["task"] and idx[r["candidate"]]["seat"]==r["seat"] for r in h)
    assert Counter(r["origin"] for r in h)=={"offline":s["offline_progress"],"web":s["online_saved"]}
    assert len({r["candidate"] for r in h})==s["unique_candidates_received"]
    assert all(r["holistic_H"] in ("1","2","3","4","5","NA") for r in h)
    assert len({(r["candidate"],r["reviewer"]) for r in h})==len(h)
    assert strict==[r for r in h if r["holistic_H"]!="NA" and not r["hard_exclusion"] and r["rapid_block"]=="0"]
    verify_closure(inv["evaluation_closure"],idx,cells,retained,strict)
    assert len(strict)==s["conservative_numeric"]["n"] and abs(mean(int(r["holistic_H"]) for r in strict)-s["conservative_numeric"]["mean_H"])<0.000001
    assert sum(int(r["B_observed"]) for r in h)==s["B_observed"] and sum(r["holistic_H"]=="NA" for r in h)==s["NA"]
    assert sum(int(r["rapid_block"]) for r in h)==s["rapid_screen_count"]
    groups=defaultdict(list)
    for r in h:
        if r["origin"]=="web" and r["H_seal_group"] and not r["hard_exclusion"]:groups[r["H_seal_group"]].append(r)
    rapid=set()
    for rr in groups.values():
        rr.sort(key=lambda r:(int(r["seconds_since_first_save"]),r["observation"]))
        for n in range(len(rr)-9):
            window=rr[n:n+10]
            if (len({r["source"] for r in window})==10 and all(r["has_reason"]=="0" for r in window)
                    and int(window[-1]["seconds_since_first_save"])-int(window[0]["seconds_since_first_save"])<=20):
                rapid.update(r["observation"] for r in window)
    assert rapid=={r["observation"] for r in h if r["rapid_block"]=="1"}
    assert len({r["candidate"] for r in strict})==s["conservative_numeric"]["candidate_count"]
    cat=csvrows(root/"literature/catalog.csv");assert len(cat)==len({r["key"] for r in cat})==inv["literature"]["canonical_records"]
    assert sum(r["current_HSSC"]=="1" for r in cat)==inv["literature"]["current_manuscript_library"]
    for r in cat:
        if r["local_fulltext"]:
            with (root/"literature"/r["local_fulltext"]).open("rb") as f:assert f.read(5)==b"%PDF-"
    with ZipFile(root/"corpus/N100-source-package.zip") as z:assert z.testzip() is None
    print("已复核",len(cat),"条文献、",len(cells),"份译文、",len(h),"条人工观察。保守数字分析集",len(strict),"条。")
    print("Kimi 与智谱的同文双轨判断",panel_count,"份。新版 Opus 主评、三裁判交叉样本及人工同文比较均已对账。")


if __name__=="__main__":main()
