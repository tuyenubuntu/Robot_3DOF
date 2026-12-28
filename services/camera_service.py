import os
import xml.etree.ElementTree as ET
import cv2
import numpy as np
from PySide6.QtGui import QImage, QPixmap


class CameraService:
    def __init__(self, camera_index=0, config_path=None, auto_start=False):
        self.camera_index = camera_index
        self.cap = None

        # Default fallback settings
        self.min_pixel_threshold = 500
        self.morph_kernel = np.ones((5, 5), np.uint8)
        self.roi = (40, 390, 110, 470)  # (y_start, y_end, x_start, x_end)
        self.color_thresholds = {}
        self.color_codes = {}

        # Resolve default config path: <project_root>/configs/configuration_color.xml
        if config_path is None:
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            config_path = os.path.join(project_root, "configs", "configuration_color.xml")

        self.config_path = config_path
        self.load_color_config()

        if auto_start:
            self.start()

    @property
    def is_active(self):
        """Return True if the camera stream is currently open."""
        return self.cap is not None and self.cap.isOpened()

    def start(self):
        """Open the camera capture device."""
        print(f"[DEBUG] Dang mo camera voi index = {self.camera_index}")
        if self.is_active:
            return True

        self.cap = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(self.camera_index)
        if not self.cap.isOpened():
            self.cap.release()
            self.cap = None
            return False
        return True

    def stop(self):
        """Release the camera capture device."""
        if self.cap is not None:
            if self.cap.isOpened():
                self.cap.release()
            self.cap = None

    def load_color_config(self):
        """Load HSV thresholds, color codes, and ROI settings from XML file."""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Color configuration file not found: {self.config_path}")

        tree = ET.parse(self.config_path)
        root = tree.getroot()

        # 1. Load general settings
        settings_node = root.find("settings")
        if settings_node is not None:
            min_px_node = settings_node.find("min_pixel_threshold")
            if min_px_node is not None and min_px_node.text:
                self.min_pixel_threshold = int(min_px_node.text.strip())

            kernel_node = settings_node.find("morph_kernel_size")
            if kernel_node is not None and kernel_node.text:
                k_size = int(kernel_node.text.strip())
                self.morph_kernel = np.ones((k_size, k_size), np.uint8)

            roi_node = settings_node.find("roi")
            if roi_node is not None:
                self.roi = (
                    int(roi_node.attrib.get("y_start", 40)),
                    int(roi_node.attrib.get("y_end", 390)),
                    int(roi_node.attrib.get("x_start", 110)),
                    int(roi_node.attrib.get("x_end", 470)),
                )

        # 2. Load color thresholds and protocol codes
        self.color_thresholds.clear()
        self.color_codes.clear()

        colors_node = root.find("colors")
        if colors_node is not None:
            for color_elem in colors_node.findall("color"):
                color_name = color_elem.attrib["name"].strip().upper()
                color_code = int(color_elem.attrib["code"])
                ranges = []

                for range_elem in color_elem.findall("range"):
                    lower = np.array([
                        int(range_elem.attrib["h_min"]),
                        int(range_elem.attrib["s_min"]),
                        int(range_elem.attrib["v_min"]),
                    ], dtype=np.uint8)

                    upper = np.array([
                        int(range_elem.attrib["h_max"]),
                        int(range_elem.attrib["s_max"]),
                        int(range_elem.attrib["v_max"]),
                    ], dtype=np.uint8)

                    ranges.append((lower, upper))

                if ranges:
                    self.color_thresholds[color_name] = ranges
                    self.color_codes[color_name] = color_code

    def read_frame(self):
        """Capture and resize a frame from the camera if active."""
        if not self.is_active:
            return None

        ret, frame = self.cap.read()
        if not ret or frame is None:
            return None

        height, width = frame.shape[:2]
        target_width = 600
        target_height = int(height * (target_width / width))
        return cv2.resize(frame, (target_width, target_height), interpolation=cv2.INTER_AREA)

    @staticmethod
    def frame_to_pixmap(frame):
        """Convert an OpenCV BGR image into a Qt QPixmap."""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        height, width, channels = rgb_frame.shape
        bytes_per_line = channels * width
        qt_image = QImage(
            rgb_frame.data, width, height, bytes_per_line, QImage.Format.Format_RGB888
        )
        return QPixmap.fromImage(qt_image.copy())

    def _build_color_mask(self, hsv_frame, color_name):
        """Create and clean a binary mask for a given color using XML threshold ranges."""
        combined_mask = np.zeros(hsv_frame.shape[:2], dtype=np.uint8)

        for lower_bound, upper_bound in self.color_thresholds[color_name]:
            range_mask = cv2.inRange(hsv_frame, lower_bound, upper_bound)
            combined_mask = cv2.bitwise_or(combined_mask, range_mask)

        combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, self.morph_kernel)
        combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_CLOSE, self.morph_kernel)
        return combined_mask

    def draw_overlay(self, frame):
        """Draw ROI box, object contours, and detected color label onto a copy of the frame."""
        display_frame = frame.copy()
        y_start, y_end, x_start, x_end = self.roi

        # 1. Vẽ khung giới hạn vùng nhận diện (ROI) màu xanh lá
        cv2.rectangle(display_frame, (x_start, y_start), (x_end, y_end), (0, 255, 0), 2)
        cv2.putText(
            display_frame, "ROI", (x_start, max(y_start - 8, 15)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 2
        )

        # 2. Nhận diện màu trong vùng ROI
        roi_frame = frame[y_start:y_end, x_start:x_end]
        hsv_frame = cv2.cvtColor(roi_frame, cv2.COLOR_BGR2HSV)

        best_color = "NONE"
        best_mask = None
        max_pixels = 0

        for color_name in self.color_thresholds:
            mask = self._build_color_mask(hsv_frame, color_name)
            pixel_count = cv2.countNonZero(mask)
            if pixel_count > max_pixels:
                max_pixels = pixel_count
                best_color = color_name
                best_mask = mask

        # 3. Nếu đạt ngưỡng pixel, vẽ đường bao (contour) và nhãn tên màu lên vật thể
        if best_mask is not None and max_pixels >= self.min_pixel_threshold:
            contours, _ = cv2.findContours(best_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in contours:
                if cv2.contourArea(cnt) >= self.min_pixel_threshold:
                    cnt_shifted = cnt + np.array([[[x_start, y_start]]])
                    cv2.drawContours(display_frame, [cnt_shifted], -1, (0, 0, 255), 2)
                    x, y, w, h = cv2.boundingRect(cnt_shifted)
                    cv2.putText(
                        display_frame, f"{best_color} ({max_pixels}px)",
                        (x, max(y - 10, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2
                    )

        return display_frame

    def inspect_color(self, frame):
        """
        Detect object color using HSV thresholds loaded from configuration_color.xml.
        Returns: (processed_pixmap, color_code, color_name, (avg_r, avg_g, avg_b))
        """
        y_start, y_end, x_start, x_end = self.roi
        roi_frame = frame[y_start:y_end, x_start:x_end]
        hsv_frame = cv2.cvtColor(roi_frame, cv2.COLOR_BGR2HSV)

        best_color = "UNKNOWN"
        best_mask = np.zeros(hsv_frame.shape[:2], dtype=np.uint8)
        max_pixels = 0

        for color_name in self.color_thresholds:
            mask = self._build_color_mask(hsv_frame, color_name)
            pixel_count = cv2.countNonZero(mask)

            if pixel_count > max_pixels:
                max_pixels = pixel_count
                best_color = color_name
                best_mask = mask

        if max_pixels < self.min_pixel_threshold:
            best_color = "NONE"
            color_code = -1
        else:
            color_code = self.color_codes[best_color]

        masked_frame = cv2.bitwise_and(roi_frame, roi_frame, mask=best_mask)
        processed_pixmap = self.frame_to_pixmap(masked_frame)
        mean_b, mean_g, mean_r, _ = cv2.mean(roi_frame, mask=best_mask)

        return processed_pixmap, color_code, best_color, (mean_r, mean_g, mean_b)