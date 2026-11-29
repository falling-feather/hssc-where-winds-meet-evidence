import unittest
import numpy as np
from analysis import nondominated, court_as_examiner, fixed_slope

class StudyTests(unittest.TestCase):
    def test_frontier_respects_equal_and_crossed_objectives(self):
        v=np.array([[[4,3],[4,3],[4,2],[3,4],[2,2]]])
        self.assertEqual(nondominated(v).tolist(),[[True,True,False,True,False]])

    def test_court_as_recipient_and_as_examiner(self):
        self.assertFalse(court_as_examiner("a gift to the Song Court—it must be verified first."))
        for s in ("it must be verified by the imperial government.", "The court must first verify its authenticity.",
                  "it requires the court to verify its authenticity first."):
            self.assertTrue(court_as_examiner(s),s)

    def test_fixed_slope_removes_source_and_seat_shifts(self):
        x=np.array([[1.,5.,7.],[2.,-1.,6.],[0.,2.,6.],[5.,1.,0.]])
        y=.27*x+np.array([4.,2.,3.,-2.])[:,None]+np.array([1.,-3.,7.])[None,:]
        w=np.array([[1,1,1,1],[2,0,2,1]])
        np.testing.assert_allclose(fixed_slope(x,y,w),.27)

if __name__=="__main__":unittest.main()
