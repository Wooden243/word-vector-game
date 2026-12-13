import math
import unittest
from pathlib import Path
from geometry import normalize, triangle, MAX_AREA
from game import Model

class GeometryTests(unittest.TestCase):
    def test_norm(self):
        self.assertAlmostEqual(math.hypot(*normalize([3,4])),1)
    def test_equilateral(self):
        r=triangle([[1,0],[-.5,math.sqrt(3)/2],[-.5,-math.sqrt(3)/2]])
        self.assertAlmostEqual(r["area"],MAX_AREA)
        self.assertEqual(r["score"],0)
    def test_coincident(self):
        self.assertEqual(triangle([[1,0],[1,0],[0,1]])["area"],0)
    def test_orthogonal(self):
        r=triangle([[1,0,0],[0,1,0],[0,0,1]])
        self.assertAlmostEqual(r["area"],math.sqrt(3)/2)
        self.assertAlmostEqual(r["score"],1/6)
    def test_embedding(self):
        a,b,c=[[2,3,8,-1],[1,0,5,9],[-9,2,-1,2]]
        r=triangle([a,b,c]); projected=triangle(r["coords"])
        for key in ["area","score"]:
            self.assertAlmostEqual(r[key],projected[key])
            self.assertAlmostEqual(r[key],triangle([a,c,b])[key])
        for pair,other in zip(r["pairs"],projected["pairs"]):
            for x,y in zip(pair,other): self.assertAlmostEqual(x,y)
    def test_invalid_vectors(self):
        for v in [[0,0],[float("nan")],[float("inf")]]:
            with self.assertRaises(ValueError): normalize(v)
    def test_words(self):
        model=Model.__new__(Model); model.vectors={"猫":None,"犬":None}
        for words in [["猫","","犬"],["猫","犬","未知"],["猫","猫","犬"]]:
            with self.assertRaises(ValueError): model.judge(words)
    def test_missing(self):
        with self.assertRaises(ValueError): Model(Path("nonexistent-model.sqlite"))
