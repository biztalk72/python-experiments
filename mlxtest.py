import mlx.core as mx
import mlx.nn as nn
import numpy as np
from pathlib import Path
import requests
from PIL import Image
from typing import Tuple, List
import time

class SimpleConvNet(nn.Module):
    """간단한 CNN 모델
    
    MLX를 사용한 기본적인 컨볼루션 신경망 구현
    """
    def __init__(self, num_classes: int = 1000, input_channels: int = 3):
        """
        Args:
            num_classes (int): 분류할 클래스 수
            input_channels (int): 입력 이미지의 채널 수 (기본값: 3 for RGB)
        """
        super().__init__()
        
        if input_channels not in [1, 3, 4]:
            raise ValueError(f"Unsupported number of input channels: {input_channels}. Expected 1, 3, or 4.")
        
        self.features = nn.Sequential(
            nn.Conv2d(input_channels, 64, kernel_size=3, stride=1, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
            
            nn.Conv2d(64, 128, kernel_size=3, stride=1, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
            
            nn.Conv2d(128, 256, kernel_size=3, stride=1, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
        )
        
        self.classifier = nn.Sequential(
            nn.Linear(256 * 4 * 4, 512),
            nn.ReLU(),
            nn.Linear(512, num_classes)
        )
    Args:
        num_classes (int): 분류할 클래스 수
        input_channels (int): 입력 이미지의 채널 수 (기본값: 3 for RGB)
    """
    super().__init__()
    
    if input_channels not in [1, 3, 4]:
        raise ValueError(f"Unsupported number of input channels: {input_channels}. Expected 1, 3, or 4.")
        
        self.features = nn.Sequential(
            nn.Conv2d(3, 64, kernel_size=3, stride=1, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
            
            nn.Conv2d(64, 128, kernel_size=3, stride=1, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
            
            nn.Conv2d(128, 256, kernel_size=3, stride=1, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2),
        )
        
        self.classifier = nn.Sequential(
            nn.Linear(256 * 4 * 4, 512),
            nn.ReLU(),
            nn.Linear(512, num_classes)
        )

    def __call__(self, x):
    # Input validation
    if not isinstance(x, mx.array):
        raise TypeError(f"Expected mx.array input, got {type(x)}")
    
    # Check input tensor dimensions
    if len(x.shape) != 4:
        raise ValueError(f"Input tensor must be 4D (batch, channels, height, width), got {x.shape}")
    
    if x.shape[1] != 3:
        raise ValueError(f"Expected 3 input channels (RGB), got {x.shape[1]} channels")
    
    # Dynamically adjust features based on input size
    batch_size, channels, height, width = x.shape
    
    # Compute the output size of the features layer dynamically
    x = self.features(x)
    flattened_size = x.shape[1] * x.shape[2] * x.shape[3]
    
    x = x.reshape(batch_size, flattened_size)
    x = self.classifier(x)
    return x

class ImageClassifier:
    """이미지 분류 애플리케이션
    
    MLX를 사용한 이미지 분류 기능 구현
    """
    def __init__(self, model_path: str = None):
        """
        Args:
            model_path (str, optional): 사전 학습된 모델 경로
        """
        self.device = "gpu" if mx.metal.is_available() else "cpu"
        print(f"Using device: {self.device}")
        
        # 모델 초기화
        self.model = SimpleConvNet()
        if model_path and Path(model_path).exists():
            self.load_model(model_path)
            
        # 클래스 레이블 로드
        self.class_labels = self._load_class_labels()
        
    def _load_class_labels(self) -> List[str]:
        """ImageNet 클래스 레이블 로드"""
        url = "https://raw.githubusercontent.com/anishathalye/imagenet-simple-labels/master/imagenet-simple-labels.json"
        response = requests.get(url)
        return response.json()
    
    def preprocess_image(self, image_path: str) -> mx.array:
        """이미지 전처리

        Args:
            image_path (str): 이미지 파일 경로
            
        Returns:
            mx.array: 전처리된 이미지 텐서
        """
        # 이미지 로드 및 리사이즈
        print(f"Processing image: {image_path}")
        image = Image.open(image_path).convert('RGB')
        print(f"Original image size: {image.size}")
        image = image.resize((32, 32))

        # numpy 배열로 변환 및 정규화
        image_array = np.array(image, dtype=np.float32) / 255.0
        image_array = image_array.transpose(2, 0, 1)  # CHW 형식으로 변환

        # MLX 텐서로 변환
        input_tensor = mx.array(image_array[None, ...], dtype=mx.float32)

        # Debug tensor details
        print(f"Input tensor shape: {input_tensor.shape}")
        print(f"Input tensor dtype: {input_tensor.dtype}")
        print(f"Input tensor min: {mx.min(input_tensor)}")
        print(f"Input tensor max: {mx.max(input_tensor)}")

        return input_tensor
    def predict(self, image_path: str) -> Tuple[str, float]:
        """이미지 분류 예측
        
        Args:
            image_path (str): 이미지 파일 경로
            
        Returns:
            Tuple[str, float]: (예측 클래스, 신뢰도)
        """
        # 이미지 전처리
        input_tensor = self.preprocess_image(image_path)
        
        # 추론
        start_time = time.time()
        outputs = self.model(input_tensor)
        
        # 결과 처리
        probabilities = mx.softmax(outputs, axis=1)
        pred_class = mx.argmax(probabilities, axis=1).item()
        confidence = probabilities[0, pred_class].item()
        
        inference_time = time.time() - start_time
        print(f"Inference time: {inference_time:.3f}s")
        
        return self.class_labels[pred_class], confidence
    
    def load_model(self, path: str):
        """모델 가중치 로드
        
        Args:
            path (str): 모델 가중치 파일 경로
        """
        weights = mx.load(path)
        self.model.load_weights(weights)
        print(f"Model loaded from {path}")
    
    def save_model(self, path: str):
        """모델 가중치 저장
        
        Args:
            path (str): 저장할 파일 경로
        """
        mx.save(path, self.model.parameters())
        print(f"Model saved to {path}")

def main():
    """메인 실행 함수"""
    # 분류기 초기화
    classifier = ImageClassifier()
    
    # 테스트 이미지 다운로드
    test_image_url = "https://raw.githubusercontent.com/pytorch/hub/master/images/dog.jpg"
    test_image_path = "test_image.jpg"
    
    response = requests.get(test_image_url)
    with open(test_image_path, "wb") as f:
        f.write(response.content)
    
    # 예측 실행
    predicted_class, confidence = classifier.predict(test_image_path)
    
    # 결과 출력
    print(f"\nPrediction Results:")
    print(f"Class: {predicted_class}")
    print(f"Confidence: {confidence:.2%}")

if __name__ == "__main__":
    main()
