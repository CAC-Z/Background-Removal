"""
主程序模块 - 包含所有 Qt UI 代码
重要：请通过 launcher.py 启动本程序，不要直接运行 main.py
"""
import sys
import os
import multiprocessing

# === 获取当前目录（在任何导入之前）===
if getattr(sys, 'frozen', False):
    current_dir = sys._MEIPASS
else:
    current_dir = os.path.dirname(os.path.abspath(__file__))

# === 样式表 (科技蓝主题) ===
STYLESHEET = """
    QWidget {
        font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
        color: #e0e0e0;
    }
    
    QFrame#MainContainer {
        background-color: transparent; 
        border: 1px solid #333;
        border-radius: 10px;
    }
    QFrame#DialogContainer {
        background-color: #252525;
        border: 1px solid #444;
        border-radius: 12px;
    }
    QFrame#TitleBar {
        background-color: #1e1e1e;
        border-top-left-radius: 10px;
        border-top-right-radius: 10px;
        border-bottom: 1px solid #2a2a2a;
    }
    QFrame#Sidebar {
        background-color: #1e1e1e;
        border-right: 1px solid #333;
        border-bottom-left-radius: 10px; 
    }
    QFrame#WorkArea {
        background-color: transparent;
        border-bottom-right-radius: 10px;
    }

    QPushButton {
        background-color: #333;
        border: 1px solid #444;
        border-radius: 6px;
        color: #ddd;
        padding: 8px 16px;
        font-size: 14px;
        font-weight: 500;
    }
    QPushButton:hover {
        background-color: #444;
        border-color: #555;
    }
    QPushButton:pressed {
        background-color: #222;
    }
    QPushButton:disabled {
        background-color: #252525;
        color: #555;
        border-color: #333;
    }

    QPushButton.primary {
        background-color: #007AFF; 
        border: none;
        color: #ffffff;
        font-weight: bold;
    }
    QPushButton.primary:hover {
        background-color: #3395ff;
    }
    QPushButton.primary:pressed {
        background-color: #005bbd;
    }

    QRadioButton { color: #ccc; spacing: 8px; } 
    QRadioButton::indicator { width: 16px; height: 16px; border-radius: 9px; border: 2px solid #666; } 
    QRadioButton::indicator:checked { background-color: #007AFF; border-color: #007AFF; }

    QProgressBar {
        border: none;
        background-color: #2d2d2d;
        border-radius: 4px;
        height: 6px;
        text-align: center;
    }
    QProgressBar::chunk {
        background-color: #007AFF;
        border-radius: 4px;
    }
"""


def run_app():
    """
    主程序入口函数 - 由 launcher.py 调用
    所有 Qt 导入都在这个函数内部完成，确保子进程不会加载 Qt
    """
    # === Windows 任务栏图标修复 ===
    import ctypes
    try:
        # 设置 AppID，确保任务栏显示独立图标而不是 Python 默认图标
        myappid = 'mycompany.aimatting.studio.1.0'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except:
        pass

    # === 在函数内部导入 Qt（关键！）===
    from PyQt5.QtWidgets import (QApplication, QWidget, QFileDialog, QPushButton, 
                                 QVBoxLayout, QHBoxLayout, QLabel, QProgressBar, 
                                 QFrame, QDialog, QGraphicsDropShadowEffect, 
                                 QRadioButton, QButtonGroup, QSizePolicy)
    from PyQt5.QtGui import (QColor, QPixmap, QIcon, QPainter, QPen, QFontMetrics, 
                             QBrush, QFont, QPainterPath)
    from PyQt5.QtCore import (Qt, QPoint, QRect, pyqtSignal, QSize, QEasingCurve, 
                              pyqtProperty, QTimer, QPropertyAnimation, QRectF, QMimeData)
    
    # 导入后端函数（也在函数内部）
    from backend import run_ai_service
    
    # === 高分屏适配 ===
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    
    # 插件路径修复
    import PyQt5
    plugin_path = os.path.join(os.path.dirname(PyQt5.__file__), 'Qt5', 'plugins')
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = plugin_path

    # === 自定义弹窗 ===
    class CustomMessageBox(QDialog):
        def __init__(self, parent, title, content, is_error=False):
            super().__init__(parent)
            self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
            self.setAttribute(Qt.WA_TranslucentBackground)
            self.resize(400, 220)
            
            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            
            self.container = QFrame()
            self.container.setObjectName("DialogContainer")
            
            inner_layout = QVBoxLayout(self.container)
            inner_layout.setContentsMargins(20, 20, 20, 20)
            
            icon_label = QLabel("⚠️" if is_error else "✅")
            icon_label.setStyleSheet("font-size: 40px; margin-bottom: 10px; background: transparent;")
            icon_label.setAlignment(Qt.AlignCenter)
            inner_layout.addWidget(icon_label)
            
            title_label = QLabel(title)
            title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: white; background: transparent;")
            title_label.setAlignment(Qt.AlignCenter)
            inner_layout.addWidget(title_label)
            
            content_label = QLabel(content)
            content_label.setStyleSheet("font-size: 14px; color: #aaa; margin: 10px 0; background: transparent;")
            content_label.setWordWrap(True)
            content_label.setAlignment(Qt.AlignCenter)
            inner_layout.addWidget(content_label)
            
            btn = QPushButton("确 定")
            btn.setProperty("class", "primary")
            btn.setCursor(Qt.PointingHandCursor)
            btn.setFixedHeight(36)
            btn.clicked.connect(self.accept)
            inner_layout.addWidget(btn)
            
            layout.addWidget(self.container)
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(20)
            shadow.setColor(QColor(0, 0, 0, 150))
            shadow.setOffset(0, 5)
            self.container.setGraphicsEffect(shadow)

    # === 标题栏 ===
    class TitleBar(QFrame): 
        def __init__(self, parent=None):
            super().__init__(parent)
            self.setObjectName("TitleBar")
            self.parent_window = parent
            self.setFixedHeight(40)
            self.initUI()
            self.start = QPoint(0, 0)
            self.pressing = False

        def initUI(self):
            layout = QHBoxLayout()
            layout.setContentsMargins(15, 0, 10, 0)
            
            # 这里可以也加一个小图标，如果需要的话
            # icon_lbl = QLabel()
            # icon_lbl.setPixmap(QIcon(os.path.join(current_dir, 'bjqc.ico')).pixmap(16, 16))
            # layout.addWidget(icon_lbl)
            
            title = QLabel("AI Matting Studio")
            title.setStyleSheet("font-weight: bold; color: #aaa; font-size: 13px; background: transparent; margin-left: 5px;")
            layout.addWidget(title)
            layout.addStretch()
            
            btn_size = QSize(40, 28)
            btn_style = "QPushButton { border: none; background: transparent; border-radius: 4px; color: #aaa; } QPushButton:hover { background-color: #333; color: white; }"
            close_style = "QPushButton { border: none; background: transparent; border-radius: 4px; color: #aaa; } QPushButton:hover { background-color: #d32f2f; color: white; }"
            
            self.min_btn = QPushButton("—")
            self.min_btn.setFixedSize(btn_size)
            self.min_btn.setStyleSheet(btn_style)
            self.min_btn.clicked.connect(self.parent_window.showMinimized)
            
            self.close_btn = QPushButton("✕")
            self.close_btn.setFixedSize(btn_size)
            self.close_btn.setStyleSheet(close_style)
            self.close_btn.clicked.connect(self.parent_window.close)
            
            layout.addWidget(self.min_btn)
            layout.addWidget(self.close_btn)
            self.setLayout(layout)

        def mousePressEvent(self, event):
            if event.button() == Qt.LeftButton:
                self.pressing = True
                self.start = event.globalPos()
        def mouseMoveEvent(self, event):
            if self.pressing:
                self.parent_window.move(self.parent_window.pos() + event.globalPos() - self.start)
                self.start = event.globalPos()
        def mouseReleaseEvent(self, event):
            self.pressing = False

    # === 图片对比控件 (已修复拖放功能) ===
    class ImageComparisonWidget(QWidget):
        # 定义信号：当文件拖入时触发
        file_dropped = pyqtSignal(str)

        def __init__(self, parent=None):
            super().__init__(parent)
            self.original_pix = None
            self.processed_pix = None
            self.slider_pos = 0.5
            self.dragging = False
            self.setMouseTracking(True)
            self.setAcceptDrops(True)  # 开启拖放支持
            self.placeholder_text = "拖放图片至此 \n或点击左侧上传"

        def dragEnterEvent(self, event):
            if event.mimeData().hasUrls():
                event.acceptProposedAction()
            else:
                event.ignore()

        def dropEvent(self, event):
            urls = event.mimeData().urls()
            if urls:
                file_path = urls[0].toLocalFile()
                if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.webp')):
                    self.file_dropped.emit(file_path)

        def set_images(self, original_path, processed_path=None):
            if not os.path.exists(original_path): return
            self.original_pix = QPixmap(original_path)
            self.processed_pix = QPixmap(processed_path) if processed_path and os.path.exists(processed_path) else self.original_pix
            self.update()

        def mousePressEvent(self, e):
            if e.button() == Qt.LeftButton: self.dragging = True; self._update_slider(e.pos())
        def mouseMoveEvent(self, e):
            if self.dragging: self._update_slider(e.pos())
        def mouseReleaseEvent(self, e): self.dragging = False
        def _update_slider(self, pos):
            self.slider_pos = max(0.0, min(1.0, pos.x() / self.width()))
            self.update()

        def paintEvent(self, event):
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setRenderHint(QPainter.SmoothPixmapTransform)
            w, h = self.width(), self.height()

            path = QPainterPath()
            path.moveTo(0, 0)
            path.lineTo(w, 0) 
            path.lineTo(w, h - 10) 
            path.arcTo(w - 20, h - 20, 20, 20, 0, -90) 
            path.lineTo(0, h)
            path.closeSubpath()
            
            painter.setClipPath(path)
            painter.fillRect(0, 0, w, h, QColor("#121212"))
            self._draw_checkerboard(painter, w, h)

            if not self.original_pix:
                painter.setPen(QColor("#666"))
                painter.setFont(QFont("Microsoft YaHei", 16))
                painter.drawText(self.rect(), Qt.AlignCenter, self.placeholder_text)
                return

            scaled_w, scaled_h = self._get_scaled_size(self.original_pix.size(), w, h)
            offset_x, offset_y = (w - scaled_w) // 2, (h - scaled_h) // 2
            target_rect = QRect(offset_x, offset_y, scaled_w, scaled_h)
            if self.processed_pix: painter.drawPixmap(target_rect, self.processed_pix)

            split_x = int(w * self.slider_pos)
            painter.save()
            painter.setClipRect(0, 0, split_x, h, Qt.IntersectClip)
            painter.drawPixmap(target_rect, self.original_pix)
            painter.restore()

            painter.setPen(QPen(Qt.white, 2))
            painter.drawLine(split_x, offset_y, split_x, offset_y + scaled_h)
            handle_y = offset_y + scaled_h // 2
            painter.setBrush(QColor(255, 255, 255, 200))
            painter.setPen(Qt.NoPen)
            painter.drawEllipse(QPoint(split_x, handle_y), 12, 12)

        def _get_scaled_size(self, img_size, max_w, max_h):
            ratio = min((max_w - 40) / img_size.width(), (max_h - 40) / img_size.height())
            return int(img_size.width() * ratio), int(img_size.height() * ratio)

        def _draw_checkerboard(self, painter, w, h):
            size = 20
            color1, color2 = QColor(25, 25, 25), QColor(32, 32, 32)
            if not hasattr(self, '_bg_pattern'):
                pix = QPixmap(size * 2, size * 2)
                pt = QPainter(pix)
                pt.fillRect(0, 0, size, size, color1)
                pt.fillRect(size, 0, size, size, color2)
                pt.fillRect(0, size, size, size, color2)
                pt.fillRect(size, size, size, size, color1)
                pt.end()
                self._bg_pattern = QBrush(pix)
            painter.fillRect(0, 0, w, h, self._bg_pattern)

    # === 开关控件 ===
    class ModernToggle(QWidget):
        toggled = pyqtSignal(bool)
        def __init__(self, parent=None):
            super().__init__(parent)
            self.setFixedSize(44, 24)
            self.checked = False
            self.thumb_x = 3
            self.anim = QPropertyAnimation(self, b"thumb_pos")
            self.anim.setDuration(200)
            self.anim.setEasingCurve(QEasingCurve.OutQuad)
        def paintEvent(self, e):
            p = QPainter(self)
            p.setRenderHint(QPainter.Antialiasing)
            p.setBrush(QColor("#007AFF") if self.checked else QColor("#4a4a4a"))
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(0,0,self.width(),self.height(),12,12)
            p.setBrush(Qt.white)
            p.drawEllipse(self.thumb_x, 3, 18, 18)
        def mouseReleaseEvent(self, e):
            if e.button() == Qt.LeftButton:
                self.checked = not self.checked
                self.anim.setStartValue(self.thumb_x)
                self.anim.setEndValue(self.width() - 21 if self.checked else 3)
                self.anim.start()
                self.toggled.emit(self.checked)
        def get_thumb_pos(self): return self.thumb_x
        def set_thumb_pos(self, x): self.thumb_x = x; self.update()
        thumb_pos = pyqtProperty(int, get_thumb_pos, set_thumb_pos)

    # === 主程序 ===
    class BackgroundRemoverApp(QWidget):
        def __init__(self):
            super().__init__()
            self.setWindowFlags(Qt.FramelessWindowHint)
            self.setAttribute(Qt.WA_TranslucentBackground)
            self.initUI()
            self.center()
            
            self.ai_input = multiprocessing.Queue()
            self.ai_output = multiprocessing.Queue()
            self.ai_process = None
            self.start_ai_process()
            
            self.timer = QTimer()
            self.timer.timeout.connect(self.check_ai_messages)
            self.timer.start(50)

        def initUI(self):
            # === 设置任务栏图标 ===
            icon_path = os.path.join(current_dir, 'bjqc.ico')
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
            else:
                print(f"警告: 图标文件未找到 -> {icon_path}")

            self.resize(1100, 750)
            self.setStyleSheet(STYLESHEET)
            main_layout = QVBoxLayout(self)
            main_layout.setContentsMargins(0, 0, 0, 0)
            main_layout.setSpacing(0)
            
            self.container = QFrame()
            self.container.setObjectName("MainContainer")
            container_layout = QVBoxLayout(self.container)
            container_layout.setContentsMargins(0, 0, 0, 0)
            container_layout.setSpacing(0)
            
            self.title_bar = TitleBar(self)
            container_layout.addWidget(self.title_bar)
            
            content_layout = QHBoxLayout()
            content_layout.setSpacing(0)
            
            sidebar = QFrame()
            sidebar.setObjectName("Sidebar")
            sidebar.setFixedWidth(320)
            sidebar_layout = QVBoxLayout(sidebar)
            sidebar_layout.setContentsMargins(20, 20, 20, 20)
            sidebar_layout.setSpacing(15)
            
            header = QHBoxLayout()
            # 可以选择这里是否也显示图片Logo，暂时保持emoji
            icon = QLabel("🎨")
            icon.setStyleSheet("font-size: 32px; background: transparent;")
            title = QLabel("AI Matting")
            title.setStyleSheet("font-size: 24px; font-weight: bold; color: #fff; background: transparent;")
            header.addWidget(icon)
            header.addWidget(title)
            header.addStretch()
            sidebar_layout.addLayout(header)
            
            line = QFrame()
            line.setFrameShape(QFrame.HLine)
            line.setStyleSheet("color: #444;")
            sidebar_layout.addWidget(line)
            
            mode_layout = QHBoxLayout()
            mode_label = QLabel("批量模式")
            mode_label.setStyleSheet("background: transparent;")
            self.mode_switch = ModernToggle()
            self.mode_switch.toggled.connect(self.toggle_mode)
            mode_layout.addWidget(mode_label)
            mode_layout.addStretch()
            mode_layout.addWidget(self.mode_switch)
            sidebar_layout.addLayout(mode_layout)
            
            self.control_stack = QVBoxLayout()
            self.btn_upload = QPushButton("上传图片")
            self.btn_upload.setProperty("class", "primary")
            self.btn_upload.clicked.connect(self.select_image)
            self.btn_out = QPushButton("选择保存位置")
            self.btn_out.clicked.connect(self.select_output)
            self.lbl_path = QLabel("未选择位置")
            self.lbl_path.setStyleSheet("color: #666; font-size: 12px; background: transparent;")
            self.control_stack.addWidget(self.btn_upload)
            self.control_stack.addWidget(self.btn_out)
            self.control_stack.addWidget(self.lbl_path)
            sidebar_layout.addLayout(self.control_stack)
            
            opt_group = QFrame()
            opt_group.setStyleSheet("background-color: #252525; border-radius: 6px; padding: 10px;")
            opt_l = QVBoxLayout(opt_group)
            self.radio_remove = QRadioButton("仅去除背景")
            self.radio_outline = QRadioButton("仅提取轮廓")
            self.radio_both = QRadioButton("去除背景 + 提取轮廓")
            self.radio_both.setChecked(True)
            opt_l.addWidget(self.radio_remove)
            opt_l.addWidget(self.radio_outline)
            opt_l.addWidget(self.radio_both)
            sidebar_layout.addWidget(opt_group)
            
            sidebar_layout.addStretch()
            self.status_label = QLabel("正在启动引擎...")
            self.status_label.setStyleSheet("color: #888; background: transparent;")
            sidebar_layout.addWidget(self.status_label)
            self.progress_bar = QProgressBar()
            sidebar_layout.addWidget(self.progress_bar)
            
            self.btn_run = QPushButton("开始处理")
            self.btn_run.setProperty("class", "primary")
            self.btn_run.setFixedHeight(45)
            self.btn_run.clicked.connect(self.start_process_task)
            self.btn_run.setEnabled(False)
            sidebar_layout.addWidget(self.btn_run)
            
            content_layout.addWidget(sidebar)
            
            self.work_area = QFrame()
            self.work_area.setObjectName("WorkArea")
            work_layout = QVBoxLayout(self.work_area)
            work_layout.setContentsMargins(0, 0, 0, 0)
            self.image_widget = ImageComparisonWidget()
            # 链接拖拽信号
            self.image_widget.file_dropped.connect(self.on_file_dropped)
            work_layout.addWidget(self.image_widget)
            content_layout.addWidget(self.work_area, 1)
            
            container_layout.addLayout(content_layout)
            main_layout.addWidget(self.container)

            self.is_batch = False
            self.input_folder = None
            self.output_folder = None
            self.current_img = None
            self.ai_ready = False

        def center(self):
            geo = self.frameGeometry()
            geo.moveCenter(QApplication.primaryScreen().availableGeometry().center())
            self.move(geo.topLeft())

        def start_ai_process(self):
            self.ai_process = multiprocessing.Process(
                target=run_ai_service,
                args=(self.ai_input, self.ai_output, current_dir)
            )
            self.ai_process.daemon = True
            self.ai_process.start()

        def check_ai_messages(self):
            while not self.ai_output.empty():
                msg_type, data = self.ai_output.get()
                if msg_type == "status" and data == "ready":
                    self.ai_ready = True
                    self.btn_run.setEnabled(True)
                    self.status_label.setText("AI 引擎已就绪")
                elif msg_type == "log":
                    self.status_label.setText(data)
                elif msg_type == "progress":
                    current, total = data
                    self.progress_bar.setMaximum(total)
                    self.progress_bar.setValue(current)
                elif msg_type == "preview":
                    removed, outline = data
                    self.image_widget.set_images(self.current_img, removed or outline)
                elif msg_type == "finished":
                    self.btn_run.setEnabled(True)
                    self.show_custom_msg("处理完成", "所有的图片处理任务已完成。")
                elif msg_type == "error_log":
                    print(f"Error: {data}")
                elif msg_type == "error" or msg_type == "fatal_error":
                    self.show_custom_msg("AI 引擎错误", data, is_error=True)
                    self.btn_run.setEnabled(False)
        
        # === 处理拖拽文件的回调 ===
        def on_file_dropped(self, file_path):
            self.current_img = file_path
            self.image_widget.set_images(file_path)
            # 如果是单张拖入，即使之前是批量模式，通常用户的意图是处理这一张
            # 这里简单起见，仅加载路径，并设置默认输出位置
            if not self.output_folder:
                self.output_folder = os.path.dirname(file_path)
                self.lbl_path.setText(self.output_folder)
            
            if self.ai_ready:
                self.btn_run.setEnabled(True)

        def start_process_task(self):
            if not self.ai_ready: return
            tasks = []
            if self.is_batch:
                if not self.input_folder or not self.output_folder: return self.show_custom_msg("提示", "请先选择输入和输出文件夹", True)
                exts = ('.png','.jpg','.jpeg','.bmp')
                tasks = [os.path.join(self.input_folder, f) for f in os.listdir(self.input_folder) if f.lower().endswith(exts)]
            else:
                if not self.current_img: return self.show_custom_msg("提示", "请先上传图片", True)
                if not self.output_folder: return self.show_custom_msg("提示", "请选择保存位置", True)
                tasks = [self.current_img]
            mode = 'remove'
            if self.radio_outline.isChecked(): mode = 'black'
            elif self.radio_both.isChecked(): mode = 'both'
            self.btn_run.setEnabled(False)
            self.progress_bar.setValue(0)
            self.ai_input.put(("process", (tasks, mode, self.output_folder)))

        def show_custom_msg(self, title, content, is_error=False):
            dlg = CustomMessageBox(self, title, content, is_error)
            dlg.exec_()

        def toggle_mode(self, is_batch):
            self.is_batch = is_batch
            self.btn_upload.setText("选择输入文件夹" if is_batch else "上传图片")
            self.btn_out.setText("选择输出文件夹" if is_batch else "选择保存位置")
            # 批量模式时可以禁用拖放提示，或者保留拖放作为单图预览
            self.image_widget.placeholder_text = "批量模式预览不可用" if is_batch else "拖放图片至此 \n或点击左侧上传"
            self.image_widget.update()

        def select_image(self):
            if self.is_batch:
                d = QFileDialog.getExistingDirectory(self, "选择输入文件夹")
                if d: 
                    self.input_folder = d
                    self.lbl_path.setText(d)
            else:
                f, _ = QFileDialog.getOpenFileName(self, "选图", "", "Img (*.png *.jpg *.jpeg)")
                if f:
                    self.current_img = f
                    self.image_widget.set_images(f)
                    if not self.output_folder:
                        self.output_folder = os.path.dirname(f)
                        self.lbl_path.setText(self.output_folder)

        def select_output(self):
            d = QFileDialog.getExistingDirectory(self, "选择保存位置")
            if d: 
                self.output_folder = d
                self.lbl_path.setText(d)

        def closeEvent(self, event):
            if self.ai_process and self.ai_process.is_alive():
                self.ai_input.put(None)
                self.ai_process.terminate()
            event.accept()

    # === 启动应用 ===
    app = QApplication(sys.argv)
    font = QFont("Segoe UI", 10)
    font.setStyleHint(QFont.SansSerif)
    app.setFont(font)
    window = BackgroundRemoverApp()
    window.show()
    sys.exit(app.exec_())


# === 如果直接运行此文件，给出提示 ===
if __name__ == '__main__':
    print("=" * 50)
    print("请通过 launcher.py 启动程序！")
    print("运行命令: python launcher.py")
    print("=" * 50)
    multiprocessing.freeze_support()
    run_app()