import sys
import cv2
import numpy as np
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QPushButton, QFrame, QStatusBar,
                             QGroupBox, QGridLayout, QTextEdit, QSplitter)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt6.QtGui import QImage, QPixmap, QFont, QPalette, QColor

class VideoDisplay(QLabel):
    """Widget personalizado para exibir vídeo"""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(640, 480)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("""
            QLabel {
                background-color: #2d2d2d;
                border: 2px solid #555;
                border-radius: 5px;
            }
        """)
        self.setText("Aguardando transmissão RTMP...")

    def set_frame(self, frame):
        """Define um frame para exibição"""
        if frame is not None:
            # Converte BGR para RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Cria QImage
            height, width, channel = rgb_frame.shape
            bytes_per_line = 3 * width
            q_image = QImage(rgb_frame.data, width, height, bytes_per_line, QImage.Format.Format_RGB888)

            # Define como pixmap
            pixmap = QPixmap.fromImage(q_image)
            self.setPixmap(pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio))
        else:
            self.clear()
            self.setText("Sem transmissão...")

class RTMPMonitorThread(QThread):
    """Thread para monitorar o stream RTMP em background"""

    # Sinais para comunicação com a interface
    frame_ready = pyqtSignal(object)  # Frame de vídeo
    status_update = pyqtSignal(str)   # Status da conexão
    stats_update = pyqtSignal(dict)   # Estatísticas (FPS, frames, etc.)

    def __init__(self, streamer):
        super().__init__()
        self.streamer = streamer
        self.running = True

    def run(self):
        """Loop principal do monitoramento"""
        while self.running:
            ret, frame = self.streamer.read_frame()

            if ret and frame is not None:
                self.frame_ready.emit(frame)
                self.status_update.emit("Connected")

                # Atualiza estatísticas
                stats = {
                    'fps': self.streamer.get_fps(),
                    'frames': self.streamer.frame_count,
                    'status': 'Connected'
                }
                self.stats_update.emit(stats)

            else:
                self.frame_ready.emit(None)
                if not self.streamer.is_connected:
                    self.status_update.emit("Disconnected")
                    stats = {
                        'fps': 0.0,
                        'frames': self.streamer.frame_count,
                        'status': 'Disconnected'
                    }
                    self.stats_update.emit(stats)
                else:
                    self.status_update.emit("Waiting")

            # Pequena pausa para não sobrecarregar a CPU
            self.msleep(30)  # ~30 FPS

    def stop(self):
        """Para o monitoramento"""
        self.running = False

class RTMPViewer(QMainWindow):
    """Interface principal da aplicação RTMP Viewer"""

    def __init__(self, streamer):
        super().__init__()
        self.streamer = streamer
        self.monitor_thread = None

        self.init_ui()
        self.init_monitoring()
        self.apply_dark_theme()

    def init_ui(self):
        """Inicializa a interface do usuário"""
        self.setWindowTitle("RTMP Stream Viewer - Xpertizer Tools")
        self.setGeometry(100, 100, 1000, 700)

        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal
        main_layout = QHBoxLayout(central_widget)

        # Splitter para dividir vídeo e controles
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Área de vídeo
        video_group = QGroupBox("Video Stream")
        video_layout = QVBoxLayout(video_group)
        self.video_display = VideoDisplay()
        video_layout.addWidget(self.video_display)

        # Área de controles
        controls_group = QGroupBox("Controls & Info")
        controls_layout = QVBoxLayout(controls_group)

        # Botões de controle
        buttons_layout = QHBoxLayout()

        self.connect_btn = QPushButton("🔗 Connect")
        self.connect_btn.clicked.connect(self.toggle_connection)
        self.connect_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)

        self.reconnect_btn = QPushButton("🔄 Reconnect")
        self.reconnect_btn.clicked.connect(self.manual_reconnect)
        self.reconnect_btn.setEnabled(False)

        buttons_layout.addWidget(self.connect_btn)
        buttons_layout.addWidget(self.reconnect_btn)
        buttons_layout.addStretch()

        controls_layout.addLayout(buttons_layout)

        # Informações em tempo real
        info_group = QGroupBox("Stream Information")
        info_layout = QGridLayout(info_group)

        # Labels para informações
        self.status_label = QLabel("Status: Disconnected")
        self.fps_label = QLabel("FPS: 0.00")
        self.frames_label = QLabel("Frames: 0")
        self.uptime_label = QLabel("Uptime: 00:00:00")

        # Estilo para labels
        label_style = """
            QLabel {
                font-size: 12px;
                padding: 5px;
                background-color: #3a3a3a;
                border-radius: 3px;
                color: #ffffff;
            }
        """

        for label in [self.status_label, self.fps_label, self.frames_label, self.uptime_label]:
            label.setStyleSheet(label_style)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        info_layout.addWidget(QLabel("Connection:"), 0, 0)
        info_layout.addWidget(self.status_label, 0, 1)
        info_layout.addWidget(QLabel("FPS:"), 1, 0)
        info_layout.addWidget(self.fps_label, 1, 1)
        info_layout.addWidget(QLabel("Frames:"), 2, 0)
        info_layout.addWidget(self.frames_label, 2, 1)
        info_layout.addWidget(QLabel("Uptime:"), 3, 0)
        info_layout.addWidget(self.uptime_label, 3, 1)

        controls_layout.addWidget(info_group)

        # Log de eventos
        log_group = QGroupBox("Event Log")
        log_layout = QVBoxLayout(log_group)

        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)
        self.log_text.setReadOnly(True)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #ffffff;
                border: 1px solid #555;
                border-radius: 3px;
                font-family: 'Courier New', monospace;
                font-size: 10px;
            }
        """)

        log_layout.addWidget(self.log_text)
        controls_layout.addWidget(log_group)

        # Adiciona widgets ao splitter
        splitter.addWidget(video_group)
        splitter.addWidget(controls_group)
        splitter.setSizes([700, 300])

        main_layout.addWidget(splitter)

        # Status bar
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("Ready - RTMP Server: rtmp://localhost:1936/live")

        # Timer para atualizar uptime
        self.uptime_timer = QTimer()
        self.uptime_timer.timeout.connect(self.update_uptime)
        self.uptime_timer.start(1000)  # Atualiza a cada segundo

        self.start_time = None

    def apply_dark_theme(self):
        """Aplica tema escuro à aplicação"""
        palette = QPalette()

        # Cores para tema escuro
        palette.setColor(QPalette.ColorRole.Window, QColor(45, 45, 45))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Base, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(45, 45, 45))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Text, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Button, QColor(53, 53, 53))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 0, 0))
        palette.setColor(QPalette.ColorRole.Link, QColor(42, 130, 218))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(42, 130, 218))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor(0, 0, 0))

        self.setPalette(palette)

        # Estilo para group boxes
        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #555;
                border-radius: 5px;
                margin-top: 1ex;
                color: #ffffff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 10px 0 10px;
            }
        """)

    def init_monitoring(self):
        """Inicializa o monitoramento do stream"""
        self.monitor_thread = RTMPMonitorThread(self.streamer)

        # Conecta sinais
        self.monitor_thread.frame_ready.connect(self.update_video_frame)
        self.monitor_thread.status_update.connect(self.update_status)
        self.monitor_thread.stats_update.connect(self.update_stats)

    def toggle_connection(self):
        """Alterna conexão/desconexão"""
        if self.monitor_thread and self.monitor_thread.isRunning():
            self.stop_monitoring()
            self.connect_btn.setText("🔗 Connect")
            self.connect_btn.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    padding: 10px 20px;
                    border-radius: 5px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #45a049;
                }
            """)
            self.reconnect_btn.setEnabled(False)
            self.log_event("Monitoring stopped")
        else:
            self.start_monitoring()
            self.connect_btn.setText("⏹️ Disconnect")
            self.connect_btn.setStyleSheet("""
                QPushButton {
                    background-color: #f44336;
                    color: white;
                    border: none;
                    padding: 10px 20px;
                    border-radius: 5px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #d32f2f;
                }
            """)
            self.reconnect_btn.setEnabled(True)
            self.start_time = self.streamer.start_time
            self.log_event("Monitoring started")

    def start_monitoring(self):
        """Inicia o monitoramento"""
        if not self.monitor_thread.isRunning():
            self.monitor_thread.start()

    def stop_monitoring(self):
        """Para o monitoramento"""
        if self.monitor_thread and self.monitor_thread.isRunning():
            self.monitor_thread.stop()
            self.monitor_thread.wait()

    def manual_reconnect(self):
        """Reconexão manual"""
        self.log_event("Manual reconnection requested")
        self.streamer.connect()

    def update_video_frame(self, frame):
        """Atualiza o frame de vídeo na interface"""
        self.video_display.set_frame(frame)

    def update_status(self, status):
        """Atualiza o status na interface"""
        self.status_label.setText(f"Status: {status}")

        # Atualiza cor do status
        if status == "Connected":
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    padding: 5px;
                    background-color: #4CAF50;
                    border-radius: 3px;
                    color: #ffffff;
                    font-weight: bold;
                }
            """)
        elif status == "Disconnected":
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    padding: 5px;
                    background-color: #f44336;
                    border-radius: 3px;
                    color: #ffffff;
                    font-weight: bold;
                }
            """)
        else:
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    padding: 5px;
                    background-color: #ff9800;
                    border-radius: 3px;
                    color: #ffffff;
                    font-weight: bold;
                }
            """)

    def update_stats(self, stats):
        """Atualiza as estatísticas na interface"""
        self.fps_label.setText(f"FPS: {stats['fps']:.2f}")
        self.frames_label.setText(f"Frames: {stats['frames']}")

    def update_uptime(self):
        """Atualiza o tempo de atividade"""
        if self.start_time:
            uptime_seconds = int(time.time() - self.start_time)
            hours, remainder = divmod(uptime_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            self.uptime_label.setText(f"Uptime: {hours:02d}:{minutes:02d}:{seconds:02d}")
        else:
            self.uptime_label.setText("Uptime: 00:00:00")

    def log_event(self, message):
        """Adiciona evento ao log"""
        timestamp = time.strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")

        # Limita o log a 100 linhas
        if self.log_text.document().blockCount() > 100:
            cursor = self.log_text.textCursor()
            cursor.movePosition(cursor.MoveOperation.Start)
            cursor.select(cursor.SelectionType.LineUnderCursor)
            cursor.removeSelectedText()
            cursor.deleteChar()

    def closeEvent(self, event):
        """Evento de fechamento da aplicação"""
        self.stop_monitoring()
        event.accept()

def create_gui_app(streamer):
    """Cria e retorna a aplicação GUI"""
    app = QApplication(sys.argv)
    app.setApplicationName("RTMP Stream Viewer")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("Xpertizer Tools")

    window = RTMPViewer(streamer)
    window.show()

    return app, window