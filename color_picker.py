import sys
import platform
import pyperclip
from PySide6.QtWidgets import (QApplication, QSystemTrayIcon, QMenu, 
                              QWidget, QVBoxLayout, QLabel, QPushButton,
                              QColorDialog, QCheckBox, QComboBox, 
                              QKeySequenceEdit)
from PySide6.QtGui import (QIcon, QPixmap, QColor, QScreen, QCursor,
                          QKeySequence, QAction, QShortcut, QDesktopServices)
from PySide6.QtCore import Qt, QSize, QTimer, QSettings, Signal, QUrl
import resources_rc

class ColorPickerApp(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = QSettings("ColorPicker", "ScreenColorPicker")
        self.picking = False  # 添加这行初始化代码
        self.initUI()
        self.initTray()
        self.initShortcuts()
        self.loadSettings()

    def initUI(self):
        self.setWindowTitle("屏幕取色工具")
        icon = QIcon(":/icons/color_picker.png")
        self.setWindowIcon(icon)
        self.setFixedSize(350, 250)

        layout = QVBoxLayout()

        self.color_label = QLabel()
        self.color_label.setAlignment(Qt.AlignCenter)
        self.color_label.setFixedHeight(80)
        layout.addWidget(self.color_label)

        self.color_text = QLabel("RGB: (0, 0, 0)")
        self.color_text.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.color_text)

        self.pick_btn = QPushButton("开始取色 (F2)")
        self.pick_btn.clicked.connect(self.startColorPicking)
        layout.addWidget(self.pick_btn)

        self.settings_btn = QPushButton("设置")
        self.settings_btn.clicked.connect(self.showSettings)
        layout.addWidget(self.settings_btn)

        self.copyright_label = LinkLabel("https://smalbox.top", "Design by SmalBox")
        self.copyright_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.copyright_label)

        self.setLayout(layout)

    def initTray(self):
        self.tray_icon = QSystemTrayIcon(self)
        icon = QIcon(":/icons/color_picker.png")
        self.tray_icon.setIcon(icon)
        
        menu = QMenu()
        show_action = menu.addAction("显示窗口")
        show_action.triggered.connect(self.showNormal)
        
        pick_action = menu.addAction("取色")
        pick_action.triggered.connect(self.startColorPicking)
        
        settings_action = menu.addAction("设置")
        settings_action.triggered.connect(self.showSettings)
        
        exit_action = menu.addAction("退出")
        exit_action.triggered.connect(self.closeApp)
        
        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()

    def initShortcuts(self):
        self.shortcut = QShortcut(QKeySequence("F2"), self)
        self.shortcut.activated.connect(self.startColorPicking)

    def showSettings(self):
        self.settings_dialog = QWidget()
        self.settings_dialog.setWindowTitle("设置")
        self.settings_dialog.setFixedSize(350, 250)
        
        layout = QVBoxLayout()
        
        self.startup_check = QCheckBox("开机自启动")
        self.startup_check.setChecked(self.settings.value("startup", False, type=bool))
        layout.addWidget(self.startup_check)
        
        self.format_label = QLabel("剪贴板格式:")
        layout.addWidget(self.format_label)
        
        self.format_combo = QComboBox()
        self.format_combo.addItems(["RGB", "HEX", "RGBA", "HSL"])
        current_format = self.settings.value("format", "RGB")
        self.format_combo.setCurrentText(current_format)
        layout.addWidget(self.format_combo)
        
        self.shortcut_label = QLabel("取色快捷键:")
        layout.addWidget(self.shortcut_label)
        
        self.shortcut_edit = QKeySequenceEdit()
        current_shortcut = self.settings.value("shortcut", "F2")
        self.shortcut_edit.setKeySequence(QKeySequence(current_shortcut))
        layout.addWidget(self.shortcut_edit)
        
        save_btn = QPushButton("保存设置")
        save_btn.clicked.connect(self.saveSettings)
        layout.addWidget(save_btn)

        self.copyright_label = LinkLabel("https://smalbox.top", "Design by SmalBox")
        self.copyright_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.copyright_label)
        
        self.settings_dialog.setLayout(layout)
        self.settings_dialog.show()

    def saveSettings(self):
        self.settings.setValue("startup", self.startup_check.isChecked())
        self.settings.setValue("format", self.format_combo.currentText())
        self.settings.setValue("shortcut", self.shortcut_edit.keySequence().toString())
        
        # 更新快捷键
        self.shortcut.setKey(self.shortcut_edit.keySequence())
        self.pick_btn.setText(f"开始取色 ({self.shortcut_edit.keySequence().toString()})")
        
        self.setStartup(self.startup_check.isChecked())
        self.settings_dialog.close()

    def loadSettings(self):
        self.setStartup(self.settings.value("startup", False, type=bool))
        shortcut = self.settings.value("shortcut", "F2")
        self.pick_btn.setText(f"开始取色 ({shortcut})")

    def setStartup(self, enable):
        if platform.system() == "Windows":
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0, winreg.KEY_SET_VALUE
            )
            if enable:
                winreg.SetValueEx(key, "ScreenColorPicker", 0, winreg.REG_SZ, sys.executable)
            else:
                try:
                    winreg.DeleteValue(key, "ScreenColorPicker")
                except WindowsError:
                    pass
            key.Close()

    def startColorPicking(self):
        self.picking = True
        self.pick_btn.setText("正在取色...")
        self.pick_btn.setEnabled(False)
        QTimer.singleShot(100, self.pickColor)

    def pickColor(self):
        if not self.picking:
            return
            
        screen = QApplication.primaryScreen()
        pixmap = screen.grabWindow(0, QCursor.pos().x(), QCursor.pos().y(), 1, 1)
        image = pixmap.toImage()
        color = QColor(image.pixel(0, 0))
        
        self.updateColor(color)
        QTimer.singleShot(50, self.pickColor)

    def updateColor(self, color):
        format_type = self.settings.value("format", "RGB")
        
        if format_type == "RGB":
            text = f"RGB: ({color.red()}, {color.green()}, {color.blue()})"
            clipboard_text = f"rgb({color.red()}, {color.green()}, {color.blue()})"
        elif format_type == "HEX":
            text = f"HEX: {color.name()}"
            clipboard_text = color.name()
        elif format_type == "RGBA":
            text = f"RGBA: ({color.red()}, {color.green()}, {color.blue()}, {color.alpha()})"
            clipboard_text = f"rgba({color.red()}, {color.green()}, {color.blue()}, {color.alpha()})"
        else:  # HSL
            hsl = color.getHsl()
            text = f"HSL: ({hsl[0]}, {hsl[1]}%, {hsl[2]}%)"
            clipboard_text = f"hsl({hsl[0]}, {hsl[1]}%, {hsl[2]}%)"
            
        self.color_text.setText(text)
        self.color_label.setStyleSheet(f"background-color: {color.name()};")
        pyperclip.copy(clipboard_text)

    def mouseReleaseEvent(self, event):
        if self.picking:
            self.picking = False
            shortcut = self.settings.value("shortcut", "F2")
            self.pick_btn.setText(f"开始取色 ({shortcut})")
            self.pick_btn.setEnabled(True)

    def closeEvent(self, event):
        event.ignore()
        self.hide()

    def closeApp(self):
        self.tray_icon.hide()
        QApplication.quit()

class LinkLabel(QLabel):
    def __init__(self, url, text):
        super().__init__(f'<a href="{url}">{text}</a>')
        self.url = url
        self.setOpenExternalLinks(False)
        self.setStyleSheet("""
            QLabel { color: blue; text-decoration: underline; }
            QLabel:hover { color: red; }
        """)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            QDesktopServices.openUrl(QUrl(self.url))
        super().mousePressEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    
    # 创建并显示应用程序
    picker = ColorPickerApp()
    picker.show()
    
    sys.exit(app.exec())
