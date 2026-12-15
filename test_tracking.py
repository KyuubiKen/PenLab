"""Run with python -m unittest test_tracking. No personal footage required."""
import unittest
from unittest.mock import patch

import cv2 as cv
import numpy as np

from penlab import track_pen


class TrackingTests(unittest.TestCase):
    def follow(self, frames, seed=(80, 60, 0)):
        with patch('penlab.cv.VideoCapture') as capture:
            stream = capture.return_value
            stream.get.side_effect = {cv.CAP_PROP_FRAME_WIDTH: 160, cv.CAP_PROP_FRAME_HEIGHT: 120}.get
            stream.read.side_effect = [(True, frame) for frame in frames] + [(False, None)]
            return track_pen('test.mp4', seed)[0]

    @staticmethod
    def frame(x):
        image = np.full((120, 160, 3), 35, dtype=np.uint8)
        if x is not None:
            cv.line(image, (x, 60), (x + 30, 99), (210, 210, 210), 14)
        return image

    def test_gap_and_recovery(self):
        frames = [self.frame(80)] + [self.frame(None)] * 12 + [self.frame(15)]
        points = self.follow(frames)
        self.assertTrue(np.isnan(points[1:-1]).all())
        np.testing.assert_allclose(points[-1, :2], [15, 60], atol=2)

    def test_edge_exit(self):
        points = self.follow([self.frame(x) for x in range(80, 205, 4)])
        visible = points[np.isfinite(points[:, 0]), :2]
        self.assertTrue((visible >= 0).all())
        self.assertTrue((visible < [160, 120]).all())
        self.assertGreater(visible[:, 0].max(), 140)
        self.assertTrue(np.isnan(points[-1]).all())

    def test_invalid_seed(self):
        for seed in [(160, 60, 0), (80, -1, 0), (80, 60, 9), (80, 60, float('nan'))]:
            with self.subTest(seed=seed), self.assertRaises(SystemExit):
                self.follow([self.frame(80)], seed)

    def test_blank_seed(self):
        with self.assertRaises(SystemExit):
            self.follow([self.frame(None)])
