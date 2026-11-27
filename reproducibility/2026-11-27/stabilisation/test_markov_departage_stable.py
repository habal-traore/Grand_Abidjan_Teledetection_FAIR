"""Tests de contrat du departage, avec un oracle scalaire independant."""
import unittest
import numpy as np
from markov_departage_stable import stable_selection


def priority(index,seed):
    mask=(1<<64)-1
    x=((index^seed)+0x9E3779B97F4A7C15)&mask
    x=((x^(x>>30))*0xBF58476D1CE4E5B9)&mask
    x=((x^(x>>27))*0x94D049BB133111EB)&mask
    return x^(x>>31)


class StableSelectionTests(unittest.TestCase):
    def test_score_priority_and_permutation_invariance(self):
        ids=np.array([91,8,44,0,7,33,102],dtype=np.int64)
        scores=np.array([.9,.8,.8,.8,.7,.8,.95],dtype=np.float32)
        for seed in (0,42,2026,(1<<64)-1):
            for n in range(len(ids)+1):
                expected=sorted(zip(ids.tolist(),scores.tolist()),key=lambda x:(-x[1],priority(x[0],seed),x[0]))[:n]
                expected=sorted(x[0] for x in expected)
                for order in (np.arange(len(ids)),np.arange(len(ids))[::-1],np.array([2,0,6,1,5,3,4])):
                    self.assertEqual(sorted(stable_selection(ids[order],scores[order],n,seed).tolist()),expected)

    def test_removing_unselected_candidates_preserves_selection(self):
        ids=np.arange(100,dtype=np.int64);scores=np.ones(100,dtype=np.float32)
        chosen=stable_selection(ids,scores,12,42)
        keep=np.isin(ids,chosen)|(ids%3==0)
        self.assertEqual(set(chosen),set(stable_selection(ids[keep],scores[keep],12,42)))

    def test_invalid_quantity_rejected(self):
        for n in (-1,4):
            with self.assertRaises(ValueError):stable_selection(np.array([0,1,2]),np.ones(3),n,42)


if __name__=='__main__':unittest.main()
