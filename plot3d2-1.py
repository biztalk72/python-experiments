import os
from datetime import datetime

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

# plotly 설정
pio.renderers.default = "browser"


class GenomeVisualizer:
    def __init__(self, figsize=(10, 10)):
        self.figsize = figsize
        self.data = None
        self.plotly_fig = None

    def get_save_location(self, default_filename):
        """저장 위치와 파일명 입력 받기"""
        while True:
            print("\n저장 위치 설정:")
            directory = input("저장할 폴더 경로를 입력하세요 (현재 폴더는 '.'): ").strip()
            
            # 기본 디렉토리 처리
            if not directory:
                directory = '.'
            
            # 디렉토리 생성 또는 확인
            try:
                if directory != '.' and not os.path.exists(directory):
                    create = input(f"'{directory}' 폴더가 없습니다. 생성하시겠습니까? (y/n): ")
                    if create.lower() == 'y':
                        os.makedirs(directory)
                    else:
                        continue
                
                # 파일명 입력
                filename = input(f"파일명을 입력하세요 (기본값: {default_filename}): ").strip()
                if not filename:
                    filename = default_filename
                
                # 전체 경로 생성
                full_path = os.path.join(directory, filename)
                
                # 파일 존재 확인
                if os.path.exists(full_path):
                    overwrite = input(f"'{full_path}' 파일이 이미 존재합니다. 덮어쓰시겠습니까? (y/n): ")
                    if overwrite.lower() != 'y':
                        continue
                
                return full_path
            
            except Exception as e:
                print(f"오류 발생: {str(e)}")
                retry = input("다시 시도하시겠습니까? (y/n): ")
                if retry.lower() != 'y':
                    return None

    def save_plot(self, format_type='png', filename=None):
        """플롯 저장"""
        if self.plotly_fig is None:
            raise ValueError("플롯이 생성되지 않았습니다.")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"genome_plot_{timestamp}.{format_type}"
        
        # 저장 위치 입력 받기
        save_path = self.get_save_location(default_filename)
        
        if save_path:
            try:
                # 플롯 저장
                pio.write_image(self.plotly_fig, save_path)
                print(f"플롯이 저장되었습니다: {save_path}")
                return True
            except Exception as e:
                print(f"저장 중 오류 발생: {str(e)}")
                return False
        else:
            print("저장이 취소되었습니다.")
            return False

    def create_interactive_plot(self):
        """인터랙티브 Plotly 기반 플롯 생성"""
        if self.data is None:
            raise ValueError("데이터가 로드되지 않았습니다. load_data()를 먼저 실행하세요.")

        fig = go.Figure()

        # 각 염색체별 데이터 추가
        angles = np.linspace(0, 360, len(self.data))
        
        fig.add_trace(go.Scatterpolar(
            r=self.data['value_norm'],
            theta=angles,
            mode='markers',
            marker=dict(
                size=10,
                color=self.data['gene_density_norm'],
                colorscale='Viridis',
                showscale=True
            ),
            text=self.data['chromosome'],
            hovertemplate=(
                "염색체: %{text}<br>" +
                "값: %{r:.3f}<br>" +
                "밀도: %{marker.color:.3f}<br>"
            )
        ))

        # 레이아웃 설정
        fig.update_layout(
            title="인터랙티브 게놈 시각화",
            polar=dict(
                radialaxis=dict(range=[0, 1]),
                angularaxis=dict(
                    ticktext=self.data['chromosome'],
                    tickvals=angles,
                    direction="clockwise"
                )
            ),
            width=800,
            height=800,
            showlegend=False
        )

        self.plotly_fig = fig
        return fig

    def load_data(self, file_path=None):
        """데이터 로드 및 전처리"""
        if file_path and os.path.exists(file_path):
            self.data = pd.read_csv(file_path)
        else:
            # 예시 데이터 생성
            np.random.seed(42)
            chromosomes = [f"chr{i}" for i in range(1, 23)] + ["chrX", "chrY"]
            self.data = pd.DataFrame(
                {
                    "chromosome": chromosomes,
                    "start": np.random.randint(1, 1000000, len(chromosomes)),
                    "end": np.random.randint(1000001, 2000000, len(chromosomes)),
                    "value": np.random.random(len(chromosomes)),
                    "gene_density": np.random.random(len(chromosomes)),
                }
            )

        # 데이터 정규화
        for col in ["value", "gene_density"]:
            if col in self.data.columns:
                self.data[f"{col}_norm"] = (self.data[col] - self.data[col].min()) / (
                    self.data[col].max() - self.data[col].min()
                )
        return self.data


def main():
    try:
        # 시각화 객체 생성
        visualizer = GenomeVisualizer()
        
        # 데이터 로드
        visualizer.load_data()
        
        # matplotlib 플롯 생성 및 표시
        fig_static, ax = visualizer.create_circular_plot()
        plt.show()
        
        # 인터랙티브 플롯 생성 및 표시
        interactive_plot = visualizer.create_interactive_plot()
        interactive_plot.show()
        
        # 저장 메뉴
        while True:
            print("\n저장 옵션:")
            print("1. PNG로 저장")
            print("2. SVG로 저장")
            print("3. PDF로 저장")
            print("0. 종료")
            
            choice = input("\n저장 형식을 선택하세요 (0-3): ")
            if choice == '0':
                break
            elif choice in ['1', '2', '3']:
                format_types = {'1': 'png', '2': 'svg', '3': 'pdf'}
                visualizer.save_plot(format_types[choice])
            else:
                print("잘못된 선택입니다.")
        
    except Exception as e:
        print(f"오류 발생: {str(e)}")

if __name__ == "__main__":
    main()
