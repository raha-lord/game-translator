"""
Main Window for Game Translator GUI.
Simple interface with Start/Stop/Test buttons.
"""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTextEdit, QGroupBox, QMessageBox,
    QSplitter, QScrollArea
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QPoint
from PyQt5.QtGui import QFont, QPixmap, QPainter, QPen

from core.translator_core import TranslatorCore
from utils.logger import get_logger
from utils.hotkeys import HotkeyManager
import config
import os
import subprocess

logger = get_logger(__name__)


class ZoomableImageLabel(QLabel):
    """QLabel that displays image and handles mouse events."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setScaledContents(False)


class ImageViewer(QWidget):
    """Image viewer widget with zoom and pan support using QScrollArea."""

    def __init__(self):
        super().__init__()

        # Create layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Create scroll area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(False)
        self.scroll_area.setAlignment(Qt.AlignCenter)
        self.scroll_area.setStyleSheet("QScrollArea { background-color: #2b2b2b; }")

        # Create label for image
        self.image_label = ZoomableImageLabel()
        self.image_label.setText("Изображение появится здесь после обработки")
        self.image_label.setStyleSheet("QLabel { background-color: #2b2b2b; color: #888; }")

        self.scroll_area.setWidget(self.image_label)
        layout.addWidget(self.scroll_area)

        # State
        self.original_pixmap = None
        self.zoom_factor = 1.0

        # Enable mouse tracking for panning
        self.scroll_area.viewport().installEventFilter(self)
        self.is_panning = False
        self.last_mouse_pos = None

    def load_image(self, filepath: str):
        """Load and display image."""
        if not os.path.exists(filepath):
            return

        self.original_pixmap = QPixmap(filepath)
        self.zoom_factor = 1.0
        self.update_image()

    def update_image(self):
        """Update displayed image with current zoom."""
        if self.original_pixmap is None:
            return

        # Calculate scaled size
        scaled_size = self.original_pixmap.size() * self.zoom_factor
        scaled_pixmap = self.original_pixmap.scaled(
            scaled_size,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )

        self.image_label.setPixmap(scaled_pixmap)
        self.image_label.resize(scaled_pixmap.size())

    def eventFilter(self, obj, event):
        """Handle scroll area events for panning."""
        if obj == self.scroll_area.viewport():
            if event.type() == event.MouseButtonPress:
                if event.button() == Qt.LeftButton:
                    self.is_panning = True
                    self.last_mouse_pos = event.pos()
                    self.scroll_area.viewport().setCursor(Qt.ClosedHandCursor)
                    return True

            elif event.type() == event.MouseMove:
                if self.is_panning and self.last_mouse_pos is not None:
                    # Calculate movement delta
                    delta = event.pos() - self.last_mouse_pos
                    self.last_mouse_pos = event.pos()

                    # Move scrollbars
                    h_bar = self.scroll_area.horizontalScrollBar()
                    v_bar = self.scroll_area.verticalScrollBar()
                    h_bar.setValue(h_bar.value() - delta.x())
                    v_bar.setValue(v_bar.value() - delta.y())
                    return True

            elif event.type() == event.MouseButtonRelease:
                if event.button() == Qt.LeftButton:
                    self.is_panning = False
                    self.last_mouse_pos = None
                    self.scroll_area.viewport().setCursor(Qt.ArrowCursor)
                    return True

            elif event.type() == event.Wheel:
                # Handle zoom with mouse wheel
                if self.original_pixmap is not None:
                    delta = event.angleDelta().y()
                    if delta > 0:
                        self.zoom_factor = min(self.zoom_factor * 1.2, 5.0)
                    else:
                        self.zoom_factor = max(self.zoom_factor / 1.2, 0.1)
                    self.update_image()
                    return True

        return super().eventFilter(obj, event)

    def reset_view(self):
        """Reset zoom to fit window."""
        if self.original_pixmap is None:
            return

        self.zoom_factor = 1.0
        self.update_image()


class ProcessingThread(QThread):
    """Background thread for processing to avoid freezing UI."""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self):
        super().__init__()

    def run(self):
        try:
            # Create TranslatorCore in this thread to avoid mss threading issues
            from core.translator_core import TranslatorCore
            translator_core = TranslatorCore()
            result = translator_core.process_screen()
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.translator_core = TranslatorCore()
        self.processing_thread = None
        self.is_active = False
        self.hotkey_manager = HotkeyManager()

        self.init_ui()
        self.setup_hotkeys()

    def init_ui(self):
        """Initialize user interface."""
        self.setWindowTitle("Game Translator")
        self.setGeometry(100, 100, 1200, 800)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout - vertical
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Top bar - title and controls
        top_layout = QHBoxLayout()

        # Title
        title = QLabel("🎮 Game Translator")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        top_layout.addWidget(title)

        top_layout.addStretch()

        # Status
        self.status_label = QLabel("Готов к работе")
        self.status_label.setFont(QFont("Arial", 10))
        self.status_label.setStyleSheet("QLabel { color: green; padding: 5px; }")
        top_layout.addWidget(self.status_label)

        # Control buttons
        self.test_btn = QPushButton("🧪 Тест")
        self.test_btn.setFont(QFont("Arial", 10))
        self.test_btn.setMinimumHeight(40)
        self.test_btn.clicked.connect(self.on_test_clicked)
        self.test_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; }")
        top_layout.addWidget(self.test_btn)

        self.start_btn = QPushButton("▶ Старт (F9)")
        self.start_btn.setFont(QFont("Arial", 10))
        self.start_btn.setMinimumHeight(40)
        self.start_btn.clicked.connect(self.on_start_clicked)
        self.start_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; }")
        top_layout.addWidget(self.start_btn)

        self.reset_zoom_btn = QPushButton("🔍 Сброс Zoom")
        self.reset_zoom_btn.setFont(QFont("Arial", 10))
        self.reset_zoom_btn.setMinimumHeight(40)
        self.reset_zoom_btn.clicked.connect(self.on_reset_zoom)
        top_layout.addWidget(self.reset_zoom_btn)

        main_layout.addLayout(top_layout)

        # Image viewer - takes all available space
        self.image_viewer = ImageViewer()
        main_layout.addWidget(self.image_viewer)

        # Bottom info bar
        self.info_label = QLabel("💡 Нажмите F9 в игре для перевода | Колесо мыши - zoom | Зажмите левую кнопку мыши - перемещение")
        self.info_label.setStyleSheet("QLabel { color: #666; font-size: 9pt; padding: 8px; background-color: #f0f0f0; }")
        main_layout.addWidget(self.info_label)

    def setup_hotkeys(self):
        """Setup global hotkeys."""
        try:
            # Register F9 hotkey
            self.hotkey_manager.register(config.DEFAULT_HOTKEY, self.on_hotkey_triggered)
            self.hotkey_manager.enable()
            logger.info(f"Hotkey {config.DEFAULT_HOTKEY} registered successfully")
        except PermissionError as e:
            logger.error(f"Failed to setup hotkeys - need admin rights: {e}")
            # Show warning to user
            QMessageBox.warning(
                self,
                "Требуются права администратора",
                f"⚠️ Для работы глобальных горячих клавиш (F9) требуются права администратора.\n\n"
                f"Закройте приложение и запустите его от имени администратора:\n"
                f"1. Правой кнопкой мыши на GameTranslator.exe\n"
                f"2. 'Запуск от имени администратора'\n\n"
                f"Или используйте кнопку '🧪 Тест' вместо горячих клавиш."
            )
            # Disable Start button if hotkeys failed
            self.start_btn.setEnabled(False)
            self.start_btn.setText("❌ Нужны права админа")
            self.start_btn.setStyleSheet("QPushButton { background-color: #999; color: white; }")
        except Exception as e:
            logger.error(f"Failed to setup hotkeys: {e}")
            # Disable Start button if hotkeys failed
            self.start_btn.setEnabled(False)
            self.start_btn.setText("❌ Ошибка hotkeys")

    def on_hotkey_triggered(self):
        """Called when F9 is pressed."""
        if self.is_active:
            logger.info("Hotkey F9 triggered - processing screen")
            self.on_test_clicked()

    def on_reset_zoom(self):
        """Reset image zoom to default."""
        self.image_viewer.reset_view()

    def on_test_clicked(self):
        """Handle Test button click - process screen immediately."""
        if self.processing_thread and self.processing_thread.isRunning():
            QMessageBox.warning(self, "Обработка", "Уже идёт обработка, подождите...")
            return

        self.update_status("⏳ Обработка экрана...", "orange")
        self.test_btn.setEnabled(False)

        # Start processing in background thread
        self.processing_thread = ProcessingThread()
        self.processing_thread.finished.connect(self.on_processing_finished)
        self.processing_thread.error.connect(self.on_processing_error)
        self.processing_thread.start()

    def on_start_clicked(self):
        """Handle Start/Stop button click - toggle hotkey listening."""
        # TODO: Implement hotkey support
        if not self.is_active:
            self.is_active = True
            self.start_btn.setText("⏸ Стоп")
            self.start_btn.setStyleSheet("QPushButton { background-color: #f44336; color: white; }")
            self.update_status("🎮 Активен: нажмите F9 в игре", "blue")
        else:
            self.is_active = False
            self.start_btn.setText("▶ Старт (F9)")
            self.start_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; }")
            self.update_status("Готов к работе", "green")

    def on_processing_finished(self, result):
        """Handle successful processing completion."""
        self.test_btn.setEnabled(True)

        if "error" in result:
            self.on_processing_error(result["error"])
            return

        # Update status
        translated_count = result.get("total_texts_translated", 0)
        processing_time = result.get("processing_time_ms", 0)
        total_found = result.get("total_texts_found", 0)

        self.update_status(
            f"✅ Готово! Найдено: {total_found} | Переведено: {translated_count} | Время: {processing_time}ms",
            "green"
        )

        # Load visualization image into viewer
        visual_path = result.get("visual_filepath")
        if visual_path and os.path.exists(visual_path):
            self.image_viewer.load_image(visual_path)
            logger.info(f"Loaded image into viewer: {visual_path}")

    def on_processing_error(self, error_msg):
        """Handle processing error."""
        self.test_btn.setEnabled(True)
        self.update_status(f"❌ Ошибка: {error_msg}", "red")

        QMessageBox.critical(
            self,
            "Ошибка",
            f"Произошла ошибка при обработке:\n\n{error_msg}"
        )

    def update_status(self, text, color="black"):
        """Update status label."""
        self.status_label.setText(text)
        self.status_label.setStyleSheet(f"QLabel {{ color: {color}; padding: 10px; }}")

    def closeEvent(self, event):
        """Handle window close event."""
        # Cleanup hotkeys
        try:
            self.hotkey_manager.unregister_all()
            logger.info("Hotkeys unregistered on close")
        except Exception as e:
            logger.error(f"Error unregistering hotkeys: {e}")

        event.accept()
