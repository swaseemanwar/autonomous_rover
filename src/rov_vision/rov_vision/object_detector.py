#!/usr/bin/env python3
"""
Object detector node for the autonomous rover.

Subscribes to /camera/image_raw and detects coloured objects using
HSV colour thresholding (OpenCV). Publishes an annotated image and
a JSON detection summary.

Topics published:
  /camera/detections/image  (sensor_msgs/Image)  - annotated view
  /camera/detections        (std_msgs/String)     - JSON list of detections
"""

import json

import cv2
from cv_bridge import CvBridge
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String


# HSV ranges for colour detection.
# Each entry: colour_name -> (lower_hsv, upper_hsv[, lower_hsv2, upper_hsv2])
# Red wraps around in HSV, so it needs two ranges.
COLOUR_RANGES = {
    'red':    ([0,  100, 80], [10, 255, 255], [170, 100, 80], [180, 255, 255]),
    'green':  ([40,  60, 60], [80, 255, 255]),
    'blue':   ([100, 60, 60], [130, 255, 255]),
    'yellow': ([20, 100, 80], [35, 255, 255]),
}

# BGR draw colours for each class
DRAW_COLOURS = {
    'red':    (0, 0, 255),
    'green':  (0, 200, 0),
    'blue':   (255, 100, 0),
    'yellow': (0, 220, 220),
}

MIN_AREA = 600   # px² – ignore tiny blobs


class ObjectDetector(Node):

    def __init__(self):
        super().__init__('object_detector')

        self.bridge = CvBridge()

        self.sub = self.create_subscription(
            Image, '/camera/image_raw', self._image_cb, 10)

        self.img_pub = self.create_publisher(
            Image, '/camera/detections/image', 10)

        self.det_pub = self.create_publisher(
            String, '/camera/detections', 10)

        self.get_logger().info('Object detector started — listening on /camera/image_raw')

    # ------------------------------------------------------------------
    def _image_cb(self, msg: Image):
        try:
            bgr = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        except Exception as exc:
            self.get_logger().error(f'cv_bridge: {exc}')
            return

        annotated, detections = self._detect(bgr)

        # Publish annotated image
        try:
            out = self.bridge.cv2_to_imgmsg(annotated, 'bgr8')
            out.header = msg.header
            self.img_pub.publish(out)
        except Exception as exc:
            self.get_logger().error(f'publish image: {exc}')

        # Publish detection summary
        payload = String()
        payload.data = json.dumps({'count': len(detections), 'objects': detections})
        self.det_pub.publish(payload)

    # ------------------------------------------------------------------
    def _detect(self, bgr: np.ndarray):
        """Run HSV colour detection and return (annotated_img, detections)."""
        hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
        annotated = bgr.copy()
        detections = []

        # Morphological kernel for noise removal
        kernel = np.ones((5, 5), np.uint8)

        for name, ranges in COLOUR_RANGES.items():
            # Build mask (handle optional second range for red)
            mask = cv2.inRange(hsv, np.array(ranges[0]), np.array(ranges[1]))
            if len(ranges) == 4:
                mask |= cv2.inRange(hsv, np.array(ranges[2]), np.array(ranges[3]))

            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

            contours, _ = cv2.findContours(
                mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            colour = DRAW_COLOURS[name]
            for cnt in contours:
                area = cv2.contourArea(cnt)
                if area < MIN_AREA:
                    continue

                x, y, w, h = cv2.boundingRect(cnt)
                cx, cy = x + w // 2, y + h // 2

                cv2.rectangle(annotated, (x, y), (x + w, y + h), colour, 2)
                cv2.circle(annotated, (cx, cy), 4, colour, -1)
                cv2.putText(
                    annotated,
                    f'{name}  {area:.0f}px',
                    (x, max(y - 8, 12)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, colour, 1,
                    cv2.LINE_AA,
                )

                detections.append({
                    'class': name,
                    'bbox':  {'x': x, 'y': y, 'w': w, 'h': h},
                    'center': {'x': cx, 'y': cy},
                    'area':  float(area),
                })

        # HUD: detection count
        label = f'Detections: {len(detections)}'
        cv2.putText(annotated, label, (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)

        return annotated, detections


# ----------------------------------------------------------------------
def main(args=None):
    rclpy.init(args=args)
    node = ObjectDetector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
