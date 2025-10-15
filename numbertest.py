import pandas as pd
import polars as pl
import matplotlib.pyplot as plt
import seaborn as sns
import requests
import time
from pathlib import Path
from datetime import datetime
import numpy as np
import os
from tqdm import tqdm
import gzip
import shutil

def ensure_directories():
    """필요한 디렉토리 생성"""
    for dir_name in ["data", "output", "temp"]:
        Path(dir_name).mkdir(exist_ok=True)
    return Path("data")

def generate_sample_data():
    """샘플 기후 데이터 생성"""
    print("샘플 데이터 생성 중...")
    
    # 1000개의 가상 관측소 데이터 생성
    np.random.seed(42)
    n_stations = 1000
    
    sample_data = {
        "station_data": pd.DataFrame({
            "year": np.repeat(np.arange(1950, 2024), n_stations),
            "temperature": np.random.normal(0, 1, (2024-1950) * n_stations),
            "latitude": np.repeat(np.random.uniform(-90, 90, n_stations), 2024-1950),
            "longitude": np.repeat(np.random.uniform(-180, 180, n_stations), 2024-1950)
        }),
        "metadata": pd.DataFrame({
            "station_id": range(n_stations),
            "name": [f"Station_{i}" for i in range(n_stations)],
            "latitude": np.random.uniform(-90, 90, n_stations),
            "longitude": np.random.uniform(-180, 180, n_stations)
        })
    }
    
    return sample_data

def download_nasa_data():
    """NASA GISTEMP 데이터 다운로드"""
    data_dir = ensure_directories()
    print("NASA 기후 데이터 다운로드 중...")
    
    # API 엔드포인트 및 헤더 설정
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
        "Accept": "application/json",
        "Accept-Language": "en-US,en;q=0.9"
    }
    
    sources = {
        "station_data": "https://api.data.giss.nasa.gov/gistemp/v4/api/stations/data",
        "metadata": "https://api.data.giss.nasa.gov/gistemp/v4/api/stations/metadata"
    }
    
    downloaded_files = {}
    
    for name, url in sources.items():
        gz_path = data_dir / f"{name}.gz"
        final_path = data_dir / f"{name}.csv"
        
        # 이미 처리된 파일이 있는지 확인
        if final_path.exists():
            print(f"{name} 데이터가 이미 존재합니다.")
            downloaded_files[name] = final_path
            continue
            
        max_retries = 3
        retry_count = 0

        while retry_count < max_retries:
            try:
                print(f"{name} 다운로드 시도 {retry_count + 1}/{max_retries}...")
                response = requests.get(url, headers=headers, stream=True, timeout=30)
                response.raise_for_status()
                
                # JSON 데이터를 pandas DataFrame으로 변환
                data = response.json()
                if name == "station_data":
                    df = pd.DataFrame(data['observations'])
                else:
                    df = pd.DataFrame(data['stations'])
                
                # CSV 파일로 저장
                df.to_csv(final_path, index=False)
                downloaded_files[name] = final_path
                print(f"{name} 처리 완료")
                break
                
            except requests.exceptions.RequestException as e:
                retry_count += 1
                if retry_count == max_retries:
                    print(f"{name} 다운로드 실패 ({e}), 샘플 데이터 사용")
                    break
                print(f"다운로드 실패, 재시도 중... ({e})")
                time.sleep(2 ** retry_count)  # Exponential backoff
            except Exception as e:
                print(f"{name} 처리 실패: {e}")
                break
        # 모든 다운로드가 실패한 경우 샘플 데이터 사용
        if not downloaded_files:
            print("다운로드 실패, 샘플 데이터로 대체합니다.")
            sample_data = generate_sample_data()
            data_dir = ensure_directories()
            
            for name, df in sample_data.items():
                final_path = data_dir / f"{name}.csv"
                df.to_csv(final_path, index=False)
                downloaded_files[name] = final_path
            
        return downloaded_files

def load_and_process_data(files):
    """데이터 로드 및 전처리"""
    print("\n데이터 로드 및 전처리 중...")
    
    # Pandas로 데이터 로드
    pandas_start = time.time()
    pandas_data = {}
    for name, file_path in files.items():
        try:
            df = pd.read_csv(file_path, low_memory=False)
            pandas_data[name] = df
        except Exception as e:
            print(f"Pandas {name} 로드 실패: {e}")
    pandas_time = time.time() - pandas_start
    
    # Polars로 데이터 로드
    polars_start = time.time()
    polars_data = {}
    for name, file_path in files.items():
        try:
            df = pl.read_csv(file_path)
            polars_data[name] = df
        except Exception as e:
            print(f"Polars {name} 로드 실패: {e}")
    polars_time = time.time() - polars_start
    
    return pandas_data, polars_data, pandas_time, polars_time

def create_visualizations(pandas_data, polars_data, pandas_time, polars_time):
    """데이터 시각화"""
    try:
        fig = plt.figure(figsize=(20, 12))
    except Exception as e:
        print(f"그래프 초기화 실패: {e}")
        return
    
    # 1. 시계열 분석
    print("시계열 분석 생성 중...")
    try:
        plt.subplot(231)
        temp_data_polars = polars_data['station_data']
        plt.plot(temp_data_polars['year'], 
                temp_data_polars['temperature'], 
                label='Polars', alpha=0.7)
    except Exception as e:
        print(f"시계열 분석 (Polars) 생성 실패: {e}")
    plt.title(f"Temperature Trends (Polars)\nLoad time: {polars_time:.2f}s")
    plt.xlabel("Year")
    plt.ylabel("Temperature Anomaly (°C)")
    
    plt.subplot(232)
    try:
        temp_data_pandas = pandas_data['station_data']
        plt.plot(temp_data_pandas['year'], 
                temp_data_pandas['temperature'], 
                label='Pandas', alpha=0.7)
    except Exception as e:
        print(f"시계열 분석 (Pandas) 생성 실패: {e}")
    plt.title(f"Temperature Trends (Pandas)\nLoad time: {pandas_time:.2f}s")
    plt.xlabel("Year")
    plt.ylabel("Temperature Anomaly (°C)")
    
    # 2. 지리적 분포
    print("지리적 분포 생성 중...")
    try:
        plt.subplot(233)
        station_data_polars = polars_data['station_data']
        plt.scatter(station_data_polars['longitude'],
                station_data_polars['latitude'],
                c=station_data_polars['temperature'],
                cmap='RdYlBu_r', alpha=0.5)
    except Exception as e:
        print(f"지리적 분포 (Polars) 생성 실패: {e}")
    plt.colorbar(label='Temperature Anomaly (°C)')
    plt.title("Geographic Distribution (Polars)")
    
    plt.subplot(234)
    station_data_pandas = pandas_data['station_data']
    plt.scatter(station_data_pandas['longitude'],
                station_data_pandas['latitude'],
                c=station_data_pandas['temperature'],
                cmap='RdYlBu_r', alpha=0.5)
    plt.colorbar(label='Temperature Anomaly (°C)')
    plt.title("Geographic Distribution (Pandas)")
    
    # 3. 통계 분포
    # 3. 통계 분포
    print("통계 분포 생성 중...")
    try:
        plt.subplot(235)
        sns.boxplot(data=polars_data['station_data'], 
                y='temperature', 
                orient='v',
                showfliers=True)
    except Exception as e:
        print(f"통계 분포 (Polars) 생성 실패: {e}")
        try:
            plt.subplot(236)
            sns.boxplot(data=pandas_data['station_data'], 
                    y='temperature', 
                    orient='v',
                    showfliers=True)
            plt.title("Temperature Distribution (Pandas)")
        except Exception as e:
            print(f"통계 분포 (Pandas) 생성 실패: {e}")
        
        # 전체 레이아웃 조정 및 저장
        try:
            plt.tight_layout()
            plt.suptitle('NASA GISTEMP Data Analysis: Polars vs Pandas', 
                    y=1.02, fontsize=16)
            
            # 결과 저장
            output_dir = Path("output")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            plt.savefig(output_dir / f'climate_analysis_{timestamp}.png', 
                    dpi=300, bbox_inches='tight')
            plt.show()
        except Exception as e:
            print(f"그래프 저장/표시 실패: {e}")
            plt.close()
        print(f"그래프 저장/표시 실패: {e}")
    
    # 성능 비교 출력
    print("\n=== 성능 비교 ===")
    print(f"Polars 로드 시간: {polars_time:.2f}초")
    print(f"Pandas 로드 시간: {pandas_time:.2f}초")
    print(f"속도 차이: {pandas_time/polars_time:.2f}배")

def main():
    # 데이터 다운로드
    files = download_nasa_data()
    
    # 데이터 로드 및 처리
    pandas_data, polars_data, pandas_time, polars_time = load_and_process_data(files)
    
    # 시각화 및 성능 비교
    create_visualizations(pandas_data, polars_data, pandas_time, polars_time)

if __name__ == "__main__":
    main()
