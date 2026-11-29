"""Check the supplementary source data against direct least squares and the rated text."""
from collections import Counter
import json
from pathlib import Path
import unittest

import numpy as np

from analysis import read
from supplementary_figures import parse_diagnostic, parse_marker_pairs


ROOT=Path(__file__).resolve().parent
RESULTS=ROOT/"results"
PLOTDATA=ROOT/"figures/supplementary/source-data"


class SupplementaryEvidence(unittest.TestCase):
    def test_residual_plot_and_incremental_variance(self):
        order,x,y,models,r_squared=parse_diagnostic(RESULTS)
        sources=sorted({r["source"] for r in order})
        seats=sorted({r["seat"] for r in order})
        nuisance=np.asarray([[1]+[r["source"]==s for s in sources[1:]]+
                             [r["seat"]==m for m in seats[1:]] for r in order],dtype=float)
        shortening=np.asarray([float(r["l4"])-float(r["l5"]) for r in order])
        grades=np.asarray([float(r["a5"])-float(r["a4"]) for r in order])
        design=np.column_stack([nuisance,shortening])
        residuals=lambda d,z:z-d@np.linalg.lstsq(d,z,rcond=None)[0]
        nx=residuals(nuisance,shortening);ny=residuals(nuisance,grades);full=residuals(design,grades)
        np.testing.assert_allclose(x,nx,atol=2e-10,rtol=0)
        np.testing.assert_allclose(y,ny,atol=2e-10,rtol=0)
        self.assertAlmostEqual(r_squared,1-(full@full)/(ny@ny),places=12)
        saved=json.loads((PLOTDATA/"S1_fit.json").read_text(encoding="utf8"))
        self.assertAlmostEqual(saved["partial_r_squared_after_source_and_deployment_effects"],r_squared,places=12)
        self.assertAlmostEqual(saved["slope_per_10_characters"],float(models["all","10_char_shorter"]["slope"]),places=12)
        points=read(PLOTDATA/"S1_partial_regression.csv")
        self.assertEqual([(r["source"],r["seat"]) for r in points],[(r["source"],r["seat"]) for r in order])
        np.testing.assert_allclose([float(r["residual_characters_saved"]) for r in points],nx,atol=2e-10)
        np.testing.assert_allclose([float(r["residual_change_in_grade"]) for r in points],ny,atol=2e-10)

    def test_every_marker_pair_and_raw_wording(self):
        pairs=parse_marker_pairs(RESULTS)
        records=read(PLOTDATA/"S3_institution_pairs.csv")
        self.assertEqual(len(records),18)
        seen=set()
        for row in records:
            k=(row["seat"],int(row["draw"]))
            self.assertNotIn(k,seen);seen.add(k)
            for ph,source in zip(("p4","p5"),pairs[k],strict=True):
                self.assertEqual(row[ph+"_task"],source["task"])
                self.assertEqual(row[ph+"_marker"],source["secondary_flag"])
                self.assertEqual(row[ph+"_word"],source["secondary_anchor"])
                self.assertIn(row[ph+"_word"].lower(),source["english"].lower())
        counts=Counter((r["p4_marker"],r["p5_marker"]) for r in records)
        self.assertEqual(counts,{("0","0"):9,("1","0"):5,("0","1"):2,("1","1"):2})


if __name__=="__main__":
    unittest.main()
