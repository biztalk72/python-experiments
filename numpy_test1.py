import taichi as ti
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time
import pandas as pd
import requests
from io import StringIO
import matplotlib.pyplot as plt
from tqdm import tqdm

# 데이터 다운로드 및 전처리 함수
def load_large_dataset():
    """NOAA 기상 데이터셋 로드 - float32 데이터 타입으로 변환"""
    print("데이터셋 다운로드 중...")
    
    # NOAA 기상 데이터 URL (2023년 전체 데이터)
    url = "https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/2023/"
    
    try:
        # 대용량 데이터 스트리밍 다운로드
        response = requests.get(url + "GSN_sample.csv")
        response.raise_for_status()  # HTTP 오류 체크
        
        # CSV 파일 읽기 시도
        try:
            df = pd.read_csv(StringIO(response.text))
            # 필요한 컬럼이 있는지 확인
            required_columns = ['TEMP', 'LATITUDE', 'LONGITUDE']
            if not all(col in df.columns for col in required_columns):
                raise KeyError("Required columns not found in the dataset")
            
            # 데이터 전처리 - float32로 변환
            data = df[required_columns].astype(np.float32).dropna()
            
            # 데이터 정규화 - float32 유지
            data_normalized = ((data - data.mean()) / (data.std() + 1e-8)).astype(np.float32)
            
            return data_normalized.values
            
        except (pd.errors.EmptyDataError, KeyError) as e:
            raise Exception(f"데이터셋 구조 오류: {str(e)}")
            
    except Exception as e:
        print(f"데이터 로드 실패, 샘플 데이터 생성 중: {str(e)}")
        # 샘플 데이터 생성 - float32 타입으로
        size = 1000000
        return np.random.randn(size, 3).astype(np.float32)

# Taichi 구현
def taichi_sombrero(data):
    ti.init(arch=ti.gpu)
    
    # 필드 설정
    n = data.shape[0]
    x_field = ti.field(dtype=ti.f32, shape=n)
    y_field = ti.field(dtype=ti.f32, shape=n)
    result = ti.field(dtype=ti.f32, shape=n)
    
    # NumPy 데이터를 Taichi 필드로 복사
    x_field.from_numpy(data[:, 0])
    y_field.from_numpy(data[:, 1])
    
    @ti.kernel
    def compute_sombrero():
        for i in range(n):
            x = x_field[i]
            y = y_field[i]
            r = ti.sqrt(x*x + y*y)
            result[i] = ti.sin(r) / (r + 1e-5)
    
    # 시간 측정
    start_time = time.time()
    compute_sombrero()
    end_time = time.time()
    
    return result.to_numpy(), end_time - start_time

# NumPy 구현
def numpy_sombrero(data):
    start_time = time.time()
    
    x = data[:, 0]
    y = data[:, 1]
    r = np.sqrt(x**2 + y**2, dtype=np.float32)
    result = (np.sin(r) / (r + 1e-5)).astype(np.float32)
    
    end_time = time.time()
    return result, end_time - start_time

# Plotly 시각화
def visualize_comparison(data, taichi_result, numpy_result, taichi_time, numpy_time):
    fig = make_subplots(
        rows=2, cols=2,
        specs=[[{'type': 'surface'}, {'type': 'surface'}],
               [{'type': 'bar', 'colspan': 2}, None]],
        subplot_titles=('Taichi 결과', 'NumPy 결과', '실행 시간 비교')
    )
    
    # 3D 표면 플롯 데이터 준비
    x = np.linspace(-5, 5, 100, dtype=np.float32)
    y = np.linspace(-5, 5, 100)
    X, Y = np.meshgrid(x, y)
    
    # Taichi 결과 플롯
    fig.add_trace(
        go.Surface(
            x=X, y=Y, z=taichi_result.reshape(100, 100),
            colorscale='Viridis',
            name='Taichi'
        ),
        row=1, col=1
    )
    
    # NumPy 결과 플롯
    fig.add_trace(
        go.Surface(
            x=X, y=Y, z=numpy_result.reshape(100, 100),
            colorscale='Viridis',
            name='NumPy'
        ),
        row=1, col=2
    )
    
    # 실행 시간 비교 바 차트
    fig.add_trace(
        go.Bar(
            x=['Taichi', 'NumPy'],
            y=[taichi_time, numpy_time],
            text=[f'{taichi_time:.4f}s', f'{numpy_time:.4f}s'],
            textposition='auto',
            name='실행 시간'
        ),
        row=2, col=1
    )
    
    # 레이아웃 설정
    fig.update_layout(
        title='Taichi vs NumPy 성능 비교',
        height=1000,
        width=1200,
        scene=dict(
            xaxis_title='X',
            yaxis_title='Y',
            zaxis_title='Z'
        ),
        scene2=dict(
            xaxis_title='X',
            yaxis_title='Y',
            zaxis_title='Z'
        )
    )
    
    return fig

def run_benchmark(iterations=5):
    print("벤치마크 시작...")
    
    # 데이터 로드
    data = load_large_dataset()
    print(f"데이터 크기: {data.shape}")
    
    # 여러 번 실행하여 평균 성능 측정
    taichi_times = []
    numpy_times = []
    
    for i in tqdm(range(iterations), desc="벤치마크 진행"):
        # Taichi 실행
        taichi_result, taichi_time = taichi_sombrero(data)
        taichi_times.append(taichi_time)
        
        # NumPy 실행
        numpy_result, numpy_time = numpy_sombrero(data)
        numpy_times.append(numpy_time)
    
    # 평균 실행 시간 계산
    avg_taichi_time = np.mean(taichi_times)
    avg_numpy_time = np.mean(numpy_times)
    
    print(f"\n=== 벤치마크 결과 ({iterations}회 평균) ===")
    print(f"Taichi 실행 시간: {avg_taichi_time:.4f}초")
    print(f"NumPy 실행 시간: {avg_numpy_time:.4f}초")
    print(f"속도 향상: {avg_numpy_time/avg_taichi_time:.2f}배")
    
    # 결과 시각화
    fig = visualize_comparison(
        data,
        taichi_result,
        numpy_result,
        avg_taichi_time,
        avg_numpy_time
    )
    
    # HTML 파일로 저장
    fig.write_html("benchmark_results.html")
    print("\n결과가 'benchmark_results.html'에 저장되었습니다.")

if __name__ == "__main__":
    run_benchmark()
