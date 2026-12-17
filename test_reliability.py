import unittest
from reliability import integrate, run


class ReliabilityTests(unittest.TestCase):
    def test_exact_overlap(self):
        r=integrate(10,1.,[[(2,5)],[]],[[(4,6)]],[0,0],.5)
        self.assertAlmostEqual(r.unserved_mwh,3)
        self.assertAlmostEqual(r.shortfall_hours,4)
        self.assertAlmostEqual(r.available_fraction,.7)

    def test_split_feeder_survives_one_feeder_outage(self):
        r=integrate(10,.5,[[],[]],[[(1,4)],[]],[0,1],.5)
        self.assertEqual(r.unserved_mwh,0)
        self.assertAlmostEqual(r.available_fraction,.85)

    def test_touching_boundaries_are_not_double_counted(self):
        r=integrate(5,.5,[[(1,2),(2,3)]],[[]],[0],.5)
        self.assertAlmostEqual(r.unserved_mwh,1)

    def test_seed_repeats_and_outputs_stay_bounded(self):
        rows=list(run(1,8,480))
        self.assertEqual(rows,list(run(1,8,480)))
        self.assertTrue(all(0<=r["shared_available"]<=1 for r in rows))
