import sys
from pathlib import Path
import cv2
import numpy as np
import torch
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QPushButton, QLabel, QFileDialog, QStatusBar)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
import sam2
from sam2.utils.transforms import ResizeLongestSide
from sam2.build_sam import sam_model_registry

class TrackerWorker(QThread):
    frame_ready = pyqtSignal(np.ndarray, np.ndarray)  # 원본 프레임, 마스크
    status_update = pyqtSignal(str)
    
    def __init__(self, model_type="vit_h"):
        super().__init__()
        self.model_type = model_type
        self.video_path = None
        self.init_bbox = None
        self.running = True
        
    def setup_model(self):
        self.status_update.emit("SAM 모델 로딩 중...")
        
        # SAM 모델 설정
        sam_checkpoint = "checkpoints/sam2_vit_h.pth"
        self.model = sam_model_registry[self.model_type]()
        self.model.load_state_dict(torch.load(sam_checkpoint))
        self.model.to(device="cuda" if torch.cuda.is_available() else "cpu")
        
        # 전처리 설정
        self.transform = ResizeLongestSide(self.model.image_encoder.img_size)
        
    def run(self):
        if not self.video_path or not self.init_bbox:
            self.status_update.emit("비디오 경로와 초기 바운딩 박스가 필요합니다.")
            return
            
        self.setup_model()
        cap = cv2.VideoCapture(self.video_path)
        
        frame_count = 0
        prev_mask = None
        
        while cap.isOpened() and self.running:
            ret, frame = cap.read()
            if not ret:
                break
                
            if frame_count == 0:
                # 첫 프레임 처리
                x, y, w, h = self.init_bbox
                prompt_box = np.array([[x, y], [x+w, y], [x+w, y+h], [x, y+h]])
                
            # 이미지 전처리
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            preprocessed = self.transform.apply_image(image)
            preprocessed_tensor = torch.as_tensor(preprocessed).cuda()
            
            # SAM 추론
            with torch.no_grad():
                image_embedding = self.model.image_encoder(preprocessed_tensor)
                sparse_embeddings, dense_embeddings = self.model.prompt_encoder(
                    points=None,
                    boxes=torch.tensor(prompt_box[None, :, :]).cuda(),
                    masks=prev_mask.cuda() if prev_mask is not None else None
                )
                mask_predictions = self.model.mask_decoder(
                    image_embeddings=image_embedding,
                    image_pe=self.model.prompt_encoder.get_dense_pe(),
                    sparse_prompt_embeddings=sparse_embeddings,
                    dense_prompt_embeddings=dense_embeddings
                )
                
            # 마스크 후처리
            mask = mask_predictions[0].cpu().numpy()
            mask = (mask > 0.5).astype(np.uint8)
            prev_mask = torch.from_numpy(mask)
            
            # 결과 시각화
            masked_frame = cv2.addWeighted(
                frame,
                1,
                (cv2.cvtColor(mask * 255, cv2.COLOR_GRAY2BGR)),
                0.5,
                0
            )
            
            self.frame_ready.emit(frame, masked_frame)
            frame_count += 1
            
        cap.release()
        self.status_update.emit("처리 완료")

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SAMURAI Object Tracker")
        self.setGeometry(100, 100, 1200, 800)
        
        # 메인 위젯 설정
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        
        # 비디오 표시 레이블
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.video_label)
        
        # 컨트롤 버튼
        self.load_button = QPushButton("비디오 로드")
        self.load_button.clicked.connect(self.load_video)
        layout.addWidget(self.load_button)
        
        self.start_button = QPushButton("추적 시작")
        self.start_button.clicked.connect(self.start_tracking)
        self.start_button.setEnabled(False)
        layout.addWidget(self.start_button)
        
        # 상태바
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        
        # 트래커 워커
        self.tracker = None
        
    def load_video(self):
        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "비디오 파일 선택",
            "",
            "Video Files (*.mp4 *.avi *.mov)"
        )
        
        if file_name:
            self.video_path = file_name
            self.statusBar.showMessage(f"비디오 로드됨: {file_name}")
            self.start_button.setEnabled(True)
            
    def start_tracking(self):
        if not hasattr(self, 'video_path'):
            self.statusBar.showMessage("먼저 비디오를 로드하세요")
            return
            
        # 초기 바운딩 박스 설정 (예시)
        self.init_bbox = [100, 100, 200, 200]  # [x, y, w, h]
        
        self.tracker = TrackerWorker()
        self.tracker.video_path = self.video_path
        self.tracker.init_bbox = self.init_bbox
        
        self.tracker.frame_ready.connect(self.update_frame)
        self.tracker.status_update.connect(self.statusBar.showMessage)
        
        self.start_button.setEnabled(False)
        self.load_button.setEnabled(False)
        self.tracker.start()
        
    def update_frame(self, original_frame, masked_frame):
        h, w = masked_frame.shape[:2]
        bytes_per_line = 3 * w
        
        # QImage 생성
        q_image = QImage(
            masked_frame.data,
            w,
            h,
            bytes_per_line,
            QImage.Format.Format_RGB888
        )
        
        # 레이블 크기에 맞게 스케일링
        scaled_pixmap = QPixmap.fromImage(q_image).scaled(
            self.video_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio
        )
        
        self.video_label.setPixmap(scaled_pixmap)
        
    def closeEvent(self, event):
        if self.tracker and self.tracker.isRunning():
            self.tracker.running = False
            self.tracker.wait()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
