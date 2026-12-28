import os
import sys
from datetime import datetime
from PySide6.QtCore import QFile, QIODevice, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import QApplication, QWidget


class MainUI:
    def __init__(self, serial_service, camera_service):
        self.serial = serial_service
        self.camera = camera_service
        self.serial.log_callback = self.log_info

        # Product counters
        self.red_count = 0
        self.white_count = 0
        self.blue_count = 0

        # Inspection & control states
        self.color_code = 0
        self.trigger_inspection = 0
        self.is_offline_test = False
        self.system_state_cmd = 0
        self.operation_mode = 0
        self.conveyor_state = 0
        self.current_mode = 0
        self.current_state = 0

        # Load Qt Designer .ui file
        ui_dir = os.path.dirname(__file__)
        ui_path = os.path.join(ui_dir, "color_inspection.ui")
        ui_file = QFile(ui_path)
        if not ui_file.open(QIODevice.OpenModeFlag.ReadOnly):
            print(f"Failed to open UI file: {ui_file.errorString()}")
            sys.exit(-1)

        loader = QUiLoader()
        self.window = loader.load(ui_file)
        ui_file.close()

        if not self.window:
            print(loader.errorString())
            sys.exit(-1)

        # Set application & window icon
        icon_path = os.path.join(ui_dir, "OpenCV_logo_black.png")
        if os.path.exists(icon_path):
            app_icon = QIcon(icon_path)
            self.window.setWindowIcon(app_icon)
            app = QApplication.instance()
            if app is not None:
                app.setWindowIcon(app_icon)

        # Bind UI widgets and connect events
        self.bind_widgets()
        self._connect_signals()
        self._sync_camera_button_ui()

        # Startup logs
        self.log_info("Color Inspection UI initialized successfully.")
        self.log_info(self.serial.init_message)

        # Start main polling timer (50 ms)
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_loop)
        self.timer.start(50)

    def bind_widgets(self):
        """Map widget objectNames from the .ui file to descriptive English attributes."""
        # Control buttons
        self.btn_exit = self.window.findChild(QWidget, "THOAT")
        self.btn_mode = self.window.findChild(QWidget, "BT_MODE")
        self.btn_start = self.window.findChild(QWidget, "BT_START")
        self.btn_stop = self.window.findChild(QWidget, "BT_STOP")
        self.btn_pos1 = self.window.findChild(QWidget, "BT_T1")
        self.btn_pos2 = self.window.findChild(QWidget, "BT_T2")
        self.btn_pos3 = self.window.findChild(QWidget, "BT_T3")
        self.btn_conveyor = self.window.findChild(QWidget, "BT_BT")
        self.btn_push = self.window.findChild(QWidget, "BT_DAY")
        self.btn_pull = self.window.findChild(QWidget, "BT_THU")

        # Camera & Offline Test buttons
        self.btn_activate_cam = self.window.findChild(QWidget, "BT_ACTIVATE_CAM")
        self.btn_test = self.window.findChild(QWidget, "BT_TEST")

        # Display labels & indicators
        self.lbl_white_count = self.window.findChild(QWidget, "lb_luc")
        self.lbl_red_count = self.window.findChild(QWidget, "lb_do")
        self.lbl_blue_count = self.window.findChild(QWidget, "lb_lam")
        self.lbl_status = self.window.findChild(QWidget, "lb_st")
        self.lbl_camera = self.window.findChild(QWidget, "lb_cam")
        self.lbl_processed_img = self.window.findChild(QWidget, "lb_im")
        self.lbl_detected_color = self.window.findChild(QWidget, "lb_mau")

        # Information log panel
        self.log_widget = self.window.findChild(QWidget, "information_log")

    def _connect_signals(self):
        """Bind UI buttons to their event handlers."""
        if self.btn_exit:
            self.btn_exit.clicked.connect(self.on_exit_clicked)
        if self.btn_mode:
            self.btn_mode.clicked.connect(self.on_mode_clicked)
        if self.btn_start:
            self.btn_start.clicked.connect(self.on_start_clicked)
        if self.btn_stop:
            self.btn_stop.clicked.connect(self.on_stop_clicked)
        if self.btn_pos1:
            self.btn_pos1.clicked.connect(self.on_pos1_clicked)
        if self.btn_pos2:
            self.btn_pos2.clicked.connect(self.on_pos2_clicked)
        if self.btn_pos3:
            self.btn_pos3.clicked.connect(self.on_pos3_clicked)
        if self.btn_conveyor:
            self.btn_conveyor.clicked.connect(self.on_conveyor_clicked)
        if self.btn_push:
            self.btn_push.clicked.connect(self.on_push_clicked)
        if self.btn_pull:
            self.btn_pull.clicked.connect(self.on_pull_clicked)
        if self.btn_activate_cam:
            self.btn_activate_cam.clicked.connect(self.on_activate_cam_clicked)
        if self.btn_test:
            self.btn_test.clicked.connect(self.on_test_clicked)

    def _sync_camera_button_ui(self):
        """Update Activate Cam button text based on current camera state."""
        if self.btn_activate_cam:
            if self.camera.is_active:
                self.btn_activate_cam.setText("Deactivate Cam")
            else:
                self.btn_activate_cam.setText("Activate Cam")

    def show(self):
        self.window.show()

    def log_info(self, message):
        """Append a timestamped log message to the information_log widget."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        formatted_text = f"[{timestamp}] {message}"
        print(formatted_text)

        if self.log_widget is not None:
            if hasattr(self.log_widget, "append"):             # QTextEdit
                self.log_widget.append(formatted_text)
            elif hasattr(self.log_widget, "appendPlainText"):  # QPlainTextEdit
                self.log_widget.appendPlainText(formatted_text)
            elif hasattr(self.log_widget, "addItem"):          # QListWidget
                self.log_widget.addItem(formatted_text)
                self.log_widget.scrollToBottom()
            elif hasattr(self.log_widget, "setText"):          # QLabel
                self.log_widget.setText(formatted_text)

    def update_loop(self):
        """Periodic update loop for UI labels, camera feed, and serial communication."""
        # Update counter labels
        if self.lbl_white_count:
            self.lbl_white_count.setText(str(self.white_count))
        if self.lbl_red_count:
            self.lbl_red_count.setText(str(self.red_count))
        if self.lbl_blue_count:
            self.lbl_blue_count.setText(str(self.blue_count))

        # Update mode button appearance
        if self.btn_mode:
            if self.current_mode == 0:
                self.btn_mode.setText("MODE: AUTO")
                self.btn_mode.setStyleSheet("background-color: rgb(0, 170, 255)")
            elif self.current_mode == 1:
                self.btn_mode.setText("MODE: MANUAL")
                self.btn_mode.setStyleSheet("background-color: rgb(255, 170, 0)")

        # Update system status indicator
        if self.lbl_status:
            if self.current_state == 0:
                self.lbl_status.setStyleSheet("background-color: rgb(255, 255, 255)")
            elif self.current_state == 1:
                self.lbl_status.setStyleSheet("background-color: rgb(85, 255, 0)")
            elif self.current_state == 2:
                self.lbl_status.setStyleSheet("background-color: rgb(255, 0, 0)")

        # Enable Test button when running in Offline mode (no Arduino connected)
        if self.btn_test:
            self.btn_test.setEnabled(not self.serial.is_connected)

        # Capture and display live camera feed with ROI & contour overlay
        frame = self.camera.read_frame()
        if frame is not None and self.lbl_camera:
            display_frame = self.camera.draw_overlay(frame)
            camera_pixmap = self.camera.frame_to_pixmap(display_frame)
            self.lbl_camera.setPixmap(camera_pixmap)

        # Read incoming feedback from Arduino
        serial_data = self.serial.read_data()
        if serial_data is not None:
            self.current_mode = serial_data["current_mode"]
            self.current_state = serial_data["current_state"]
            self.trigger_inspection = serial_data["trigger_inspection"]
            self.white_count = serial_data["white_count"]
            self.red_count = serial_data["red_count"]
            self.blue_count = serial_data["blue_count"]

        # Run color inspection when triggered (by Arduino or Offline Test button)
        if self.trigger_inspection == 1:
            if frame is not None:
                processed_pixmap, self.color_code, color_name, (avg_r, avg_g, avg_b) = (
                    self.camera.inspect_color(frame)
                )
                if self.lbl_processed_img:
                    self.lbl_processed_img.setPixmap(processed_pixmap)
                if self.lbl_detected_color:
                    self.lbl_detected_color.setText(color_name)

                if self.color_code != -1:
                    if self.is_offline_test:
                        # Update local counters directly in Offline Test mode
                        if self.color_code == 0:
                            self.blue_count += 1
                        elif self.color_code == 1:
                            self.red_count += 1
                        elif self.color_code == 2:
                            self.white_count += 1

                        self.log_info(
                            f"[Offline Test] Detected color: {color_name} "
                            f"(R:{avg_r:.1f}, G:{avg_g:.1f}, B:{avg_b:.1f})"
                        )
                    else:
                        self.log_info(
                            f"Detected color: {color_name} "
                            f"(R:{avg_r:.1f}, G:{avg_g:.1f}, B:{avg_b:.1f})"
                        )
                        self.serial.send_command(
                            f"g|{self.color_code}", f"Sent inspection result: {color_name}"
                        )
                else:
                    if self.is_offline_test:
                        self.log_info(
                            "[Offline Test] Inspection triggered, but no valid object detected."
                        )
                    else:
                        self.log_info(
                            "No valid object detected -> Defaulting to WHITE (code 2)."
                        )
                        self.serial.send_command(
                            "g|2", "Sent fallback inspection result: WHITE"
                        )
            else:
                if self.is_offline_test:
                    self.log_info(
                        "[Offline Test] Inspection failed: Camera frame is unavailable."
                    )
                else:
                    self.log_info(
                        "Camera frame unavailable -> Defaulting to WHITE (code 2)."
                    )
                    self.serial.send_command(
                        "g|2", "Sent fallback inspection result: WHITE"
                    )

            self.trigger_inspection = 0
            self.is_offline_test = False

    # --- Camera & Offline Test Handlers ---
    def on_activate_cam_clicked(self):
        """Toggle camera stream on or off."""
        if self.camera.is_active:
            self.camera.stop()
            if self.lbl_camera:
                self.lbl_camera.clear()
            if self.lbl_processed_img:
                self.lbl_processed_img.clear()
            self.log_info("Camera deactivated.")
        else:
            self.log_info("Activating camera...")
            if self.camera.start():
                self.log_info("Camera activated successfully.")
            else:
                self.log_info("Failed to activate camera. Please check camera index or connection.")

        self._sync_camera_button_ui()

    def on_test_clicked(self):
        """Trigger a single manual color inspection when in Offline mode."""
        if self.serial.is_connected:
            self.log_info("Test button is only available in Offline mode (Arduino disconnected).")
            return

        if not self.camera.is_active:
            self.log_info("Cannot run test: Camera is inactive. Please click 'Activate Cam' first.")
            return

        self.is_offline_test = True
        self.trigger_inspection = 1
        self.log_info("Running manual color inspection test...")

    # --- Arduino Control Button Handlers ---
    def on_mode_clicked(self):
        self.operation_mode = 0 if self.operation_mode + 1 >= 2 else self.operation_mode + 1
        if not self.serial.is_connected:
            self.current_mode = self.operation_mode
        mode_label = "MANUAL" if self.operation_mode == 1 else "AUTO"
        self.serial.send_command(
            f"a|{self.operation_mode}", f"Switched operation mode to {mode_label}"
        )

    def on_start_clicked(self):
        self.system_state_cmd = 1
        if not self.serial.is_connected:
            self.current_state = 1
        self.serial.send_command(f"b|{self.system_state_cmd}", "START pressed - System running")

    def on_stop_clicked(self):
        self.system_state_cmd = 2
        if not self.serial.is_connected:
            self.current_state = 2
        self.serial.send_command(f"b|{self.system_state_cmd}", "STOP pressed - System stopped")

    def on_pos1_clicked(self):
        self.serial.send_command("c|1", "Move robot to Position 1 (Pos. 1)")

    def on_pos2_clicked(self):
        self.serial.send_command("d|1", "Move robot to Position 2 (Pos. 2)")

    def on_pos3_clicked(self):
        self.serial.send_command("e|1", "Move robot to Position 3 (Pos. 3)")

    def on_conveyor_clicked(self):
        self.conveyor_state = 0 if self.conveyor_state + 1 >= 2 else self.conveyor_state + 1
        state_label = "ON" if self.conveyor_state == 1 else "OFF"
        self.serial.send_command(
            f"f|{self.conveyor_state}", f"Conveyor belt toggled: {state_label}"
        )

    def on_push_clicked(self):
        self.serial.send_command("h|1", "Actuator command: Push")

    def on_pull_clicked(self):
        self.serial.send_command("h|0", "Actuator command: Pull")

    def on_exit_clicked(self):
        self.timer.stop()
        self.camera.stop()
        self.serial.close()
        self.window.close()
        QApplication.quit()