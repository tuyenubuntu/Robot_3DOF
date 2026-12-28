import sys
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile

class RobotControlApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # 1. Nạp tệp giao diện .ui đã thiết kế từ Qt Designer
        ui_file = QFile("ui/color_inspection.ui")
        ui_file.open(QFile.ReadOnly)
        
        loader = QUiLoader()
        self.ui = loader.load(ui_file, self)
        ui_file.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = RobotControlApp()
    window.ui.show()  # Hiển thị cửa sổ giao diện lên màn hình
    sys.exit(app.exec())