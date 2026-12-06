"""Unit tests for colour object detection."""

import cv2
import numpy as np

from rov_vision.object_detector import ObjectDetector


def test_detects_large_red_region():
    """A red region above the area threshold is reported."""
    image = np.zeros((200, 200, 3), dtype=np.uint8)
    cv2.rectangle(image, (40, 50), (140, 150), (0, 0, 255), -1)

    _, detections = ObjectDetector._detect(None, image)

    assert len(detections) == 1
    assert detections[0]['class'] == 'red'
    assert detections[0]['center'] == {'x': 90, 'y': 100}


def test_ignores_regions_below_minimum_area():
    """Small colour noise is excluded from detection results."""
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    cv2.rectangle(image, (10, 10), (20, 20), (255, 0, 0), -1)

    _, detections = ObjectDetector._detect(None, image)

    assert detections == []
