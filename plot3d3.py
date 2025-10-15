import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
from datetime import datetime
import os
import requests
from io import StringIO

# plotly 설정
pio.renderers.default = 'browser'

class GenomeVisualizer3D:
    def __init__(self, figsize=(800, 800)):
        self.figsize = figsize
        self.data = None
        self.plotly_fig = None
        self.output_dir = 'output'

    def load_1000genomes_data(self):
        """1000 Genomes Project 데이터 로드"""
        try:
            # 1000 Genomes Project의 인구 빈도 데이터 URL
            url = "https://raw.githubusercontent.com/NHGRI-IGCG/1000-Genomes-Project/main/frequency_data.txt"
            response = requests.get(url)
            
            if response.status_code == 200:
                # 데이터 로드 및 전처리
                self.data = pd.read_csv(StringIO(response.text), sep='\t')
                self._preprocess_data()
            else:
                # 샘플 데이터 생성
                self._create_sample_data()
                
        except Exception as e:
            print(f"데이터 로드 중 오류 발생: {str(e)}")
            print("샘플 데이터를 대신 생성합니다.")
            self._create_sample_data()
            
        return self.data

    def _create_sample_data(self):
        """샘플 3D 유전체 데이터 생성"""
        np.random.seed(42)
        n_points = 1000
        
        self.data = pd.DataFrame({
            'chromosome': np.random.choice([f'chr{i}' for i in range(1, 23)], n_points),
            'position': np.random.randint(1, 1000000, n_points),
            'frequency': np.random.random(n_points),
            'effect_size': np.random.normal(0, 1, n_points),
            'significance': -np.log10(np.random.random(n_points) * 0.01)  # -log10(p-value)
        })

    def _preprocess_data(self):
        """데이터 전처리 및 정규화"""
        if self.data is not None:
            # 수치형 컬럼 정규화
            for col in ['frequency', 'effect_size', 'significance']:
                if col in self.data.columns:
                    self.data[f'{col}_norm'] = (self.data[col] - self.data[col].min()) / \
                                             (self.data[col].max() - self.data[col].min())

    def create_3d_plot(self):
        """3D 인터랙티브 플롯 생성"""
        if self.data is None:
            raise ValueError("데이터가 로드되지 않았습니다.")

        # 3D 산점도 생성
        fig = go.Figure(data=[go.Scatter3d(
            x=self.data['position'],
            y=self.data['frequency'],
            z=self.data['significance'],
            mode='markers',
            marker=dict(
                size=5,
                color=self.data['effect_size'],
                colorscale='Viridis',
                opacity=0.8,
                colorbar=dict(title="효과 크기")
            ),
            text=self.data['chromosome'],
            hovertemplate=(
                "염색체: %{text}<br>" +
                "위치: %{x}<br>" +
                "빈도: %{y:.3f}<br>" +
                "유의성: %{z:.3f}<br>" +
                "<extra></extra>"
            )
        )])

        # 레이아웃 설정
        fig.update_layout(
            title="3D 유전체 변이 시각화",
            scene=dict(
                xaxis_title="게놈 위치",
                yaxis_title="대립 유전자 빈도",
                zaxis_title="-log10(p-value)",
                camera=dict(
                    up=dict(x=0, y=0, z=1),
                    center=dict(x=0, y=0, z=0),
                    eye=dict(x=1.5, y=1.5, z=1.5)
                )
            ),
            width=self.figsize[0],
            height=self.figsize[1],
            showlegend=False
        )

        self.plotly_fig = fig
        return fig

    def save_plot(self, format_type='html'):
        """플롯 저장"""
        if self.plotly_fig is None:
            raise ValueError("플롯이 생성되지 않았습니다.")

        # 출력 디렉토리 생성
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

        # 파일명 생성
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"genome_3d_plot_{timestamp}.{format_type}"
        filepath = os.path.join(self.output_dir, filename)

        try:
            if format_type == 'html':
                self.plotly_fig.write_html(filepath)
            else:
                pio.write_image(self.plotly_fig, filepath)
            print(f"플롯이 저장되었습니다: {filepath}")
            return True
        except Exception as e:
            print(f"저장 중 오류 발생: {str(e)}")
            return False

def main():
    try:
        # 시각화 객체 생성
        visualizer = GenomeVisualizer3D()
        
        # 데이터 로드
        visualizer.load_1000genomes_data()
        
        # 3D 플롯 생성 및 표시
        plot = visualizer.create_3d_plot()
        plot.show()
        
        # 저장 메뉴
        while True:
            print("\n저장 옵션:")
            print("1. HTML로 저장 (인터랙티브)")
            print("2. PNG로 저장")
            print("3. SVG로 저장")
            print("4. PDF로 저장")
            print("0. 종료")
            
            choice = input("선택 (0-4): ").strip()
            
            if choice == '0':
                break
            elif choice in ['1', '2', '3', '4']:
                format_types = {'1': 'html', '2': 'png', '3': 'svg', '4': 'pdf'}
                visualizer.save_plot(format_types[choice])
            else:
                print("잘못된 선택입니다.")

    except Exception as e:
        print(f"오류 발생: {str(e)}")

if __name__ == "__main__":
    main()