import sys
from PySide6.QtWidgets import QApplication
from services.serial_service import SerialService
from services.camera_service import CameraService
from ui.main_ui import MainUI


def main():
    app = QApplication(sys.argv)

    # Initialize hardware services
    serial_service = SerialService(port="COM1", baudrate=9600, timeout=1)
    camera_service = CameraService(camera_index=1)

    # Initialize and display main window
    main_ui = MainUI(serial_service=serial_service, camera_service=camera_service)
    main_ui.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()