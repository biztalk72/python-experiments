import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QPushButton, QLabel, QProgressBar, QStatusBar)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
import taichi as ti
import numpy as np
from pathlib import Path
import time
from datetime import datetime
import matplotlib
matplotlib.use('Qt5Agg')
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class PlotWorker(QThread):
    """백그라운드 작업을 위한 워커 스레드"""
    progress = pyqtSignal(int)
    finished = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.n = 320
        ti.init(arch=ti.gpu)
        self.pixels = ti.field(dtype=float, shape=(self.n * 2, self.n))

    @ti.func
    def complex_sqr(self, z):
        return ti.Vector([z[0]**2 - z[1]**2, z[1] * z[0] * 2])

    @ti.kernel
    def paint(self, t: float):
        for i, j in self.pixels:
            c = ti.Vector([-0.8, ti.cos(t) * 0.2])
            z = ti.Vector([i / self.n - 1, j / self.n - 0.5]) * 2
            iterations = 0
            while z.norm() < 20 and iterations < 50:
                z = self.complex_sqr(z) + c
                iterations += 1
            self.pixels[i, j] = 1 - iterations * 0.02

    def run(self):
        try:
            result_frames = []
            for i in range(100):  # 프레임 수 제한
                self.paint(i * 0.03)
                frame = self.pixels.to_numpy()
                result_frames.append(frame.copy())
                self.progress.emit(i)
                time.sleep(0.01)  # CPU 부하 감소
            self.finished.emit(result_frames)
        except Exception as e:
            self.error.emit(str(e))

class PlotCanvas(FigureCanvas):
    """Matplotlib 캔버스"""
    def __init__(self, parent=None, width=8, height=6, dpi=100):
        fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = fig.add_subplot(111)
        super().__init__(fig)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Plot Viewer")
        self.setGeometry(100, 100, 1200, 800)
        
        # 메인 위젯 설정
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)

        # Matplotlib 캔버스
        self.canvas = PlotCanvas(self)
        layout.addWidget(self.canvas)

        # 컨트롤 버튼
        self.start_button = QPushButton("Start Visualization")
        self.start_button.clicked.connect(self.start_visualization)
        layout.addWidget(self.start_button)

        # 프로그레스 바
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)

        # 상태 바
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)

        # 결과 저장 경로
        self.output_dir = Path("output")
        self.output_dir.mkdir(exist_ok=True)

        # 워커 스레드 설정
        self.worker = None
        self.frames = None
        self.current_frame = 0

    def start_visualization(self):
        if self.worker is None or not self.worker.isRunning():
            self.start_button.setEnabled(False)
            self.statusBar.showMessage("Calculating...")
            self.progress_bar.setMaximum(99)
            
            self.worker = PlotWorker()
            self.worker.progress.connect(self.update_progress)
            self.worker.finished.connect(self.visualization_finished)
            self.worker.error.connect(self.handle_error)
            self.worker.start()

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def visualization_finished(self, frames):
        self.frames = frames
        self.current_frame = 0
        self.start_button.setEnabled(True)
        self.statusBar.showMessage("Visualization complete!")
        
        # 결과 저장
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        save_path = self.output_dir / f'3d_plot_{timestamp}.png'
        
        # 마지막 프레임 표시 및 저장
        self.canvas.axes.clear()
        self.canvas.axes.imshow(frames[-1], cmap='viridis')
        self.canvas.draw()
        self.canvas.figure.savefig(save_path)
        
        self.statusBar.showMessage(f"Results saved to {save_path}")

    def handle_error(self, error_msg):
        self.statusBar.showMessage(f"Error: {error_msg}")
        self.start_button.setEnabled(True)

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.terminate()
            self.worker.wait()
        event.accept()

def main():
    # 하이 DPI 지원
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    if hasattr(Qt, 'AA_UseHighDpiPixmaps'):
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main() 