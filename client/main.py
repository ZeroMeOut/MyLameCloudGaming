import os
import sys
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest
from PySide6.QtWidgets import QApplication, QLabel, QPushButton, QVBoxLayout, QWidget

HERE = Path(__file__).resolve().parent
SERVER_URL = os.environ.get("SERVER_URL", "http://127.0.0.1:8080/")
TIMEOUT_MS = 5000


class Sound:
    """An mp3 that restarts from the beginning each time it is played."""

    def __init__(self, filename: str, parent: QWidget):
        self.output = QAudioOutput(parent)
        self.player = QMediaPlayer(parent)
        self.player.setAudioOutput(self.output)
        self.player.setSource(QUrl.fromLocalFile(str(HERE / filename)))

    def play(self):
        self.player.stop()
        self.player.play()


class PingWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("My Lame Cloud Gaming")
        self.resize(300, 140)

        self.ping_sound = Sound("ding.mp3", self)
        self.pong_sound = Sound("pingpongball.mp3", self)
        self.network = QNetworkAccessManager(self)

        self.button = QPushButton("Ping")
        self.button.setMinimumHeight(56)
        self.button.clicked.connect(self.send_ping)
        self.status = QLabel(SERVER_URL)
        self.status.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.addWidget(self.button)
        layout.addWidget(self.status)

    def send_ping(self):
        self.button.setEnabled(False)
        self.status.setText("Pinging...")
        self.ping_sound.play()

        request = QNetworkRequest(QUrl(SERVER_URL))
        request.setTransferTimeout(TIMEOUT_MS)
        # Asynchronous, so the window stays responsive while we wait.
        reply = self.network.get(request)
        reply.finished.connect(lambda: self.on_reply(reply))

    def on_reply(self, reply: QNetworkReply):
        if reply.error() == QNetworkReply.NetworkError.NoError:
            self.status.setText(f"Received: {reply.readAll().toStdString()}")
            self.pong_sound.play()
        else:
            self.status.setText(f"Ping failed: {reply.errorString()}")
        self.button.setEnabled(True)
        reply.deleteLater()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PingWindow()
    window.show()
    sys.exit(app.exec())
