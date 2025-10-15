import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.io as pio
from datetime import datetime
import os

# plotly 설정
pio.renderers.default = 'browser'

class GenomeVisualizer:
    def __init__(self, figsize=(10, 10)):
        self.figsize = figsize
        self.data = None
        self.plotly_fig = None
        self.output_dir = 'output'  # 기본 출력 디렉토리

    def load_data(self, file_path=None):
        """데이터 로드 및 전처리"""
        if file_path and os.path.exists(file_path):
            self.data = pd.read_csv(file_path)
        else:
            # 예시 데이터 생성
            np.random.seed(42)
            chromosomes = [f'chr{i}' for i in range(1, 23)] + ['chrX', 'chrY']
            self.data = pd.DataFrame({
                'chromosome': chromosomes,
                'start': np.random.randint(1, 1000000, len(chromosomes)),
                'end': np.random.randint(1000001, 2000000, len(chromosomes)),
                'value': np.random.random(len(chromosomes)),
                'gene_density': np.random.random(len(chromosomes))
            })
        
        # 데이터 정규화
        for col in ['value', 'gene_density']:
            if col in self.data.columns:
                self.data[f'{col}_norm'] = (self.data[col] - self.data[col].min()) / \
                                         (self.data[col].max() - self.data[col].min())
        return self.data

    def create_interactive_plot(self):
        """인터랙티브 Plotly 기반 플롯 생성"""
        if self.data is None:
            raise ValueError("데이터가 로드되지 않았습니다.")

        fig = go.Figure()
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

        fig.update_layout(
            title="게놈 데이터 시각화",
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

    def save_plot(self, format_type='png'):
        """플롯 저장"""
        if self.plotly_fig is None:
            raise ValueError("플롯이 생성되지 않았습니다.")

        # 출력 디렉토리 생성
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

        # 파일명 생성
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"genome_plot_{timestamp}.{format_type}"
        filepath = os.path.join(self.output_dir, filename)

        try:
            pio.write_image(self.plotly_fig, filepath)
            print(f"플롯이 저장되었습니다: {filepath}")
            return True
        except Exception as e:
            print(f"저장 중 오류 발생: {str(e)}")
            return False

def main():
    try:
        # 시각화 객체 생성
        visualizer = GenomeVisualizer()
        
        # 데이터 로드
        visualizer.load_data()
        
        # 인터랙티브 플롯 생성 및 표시
        plot = visualizer.create_interactive_plot()
        plot.show()
        
        # 저장 메뉴
        while True:
            print("\n저장 옵션:")
            print("1. PNG로 저장")
            print("2. SVG로 저장")
            print("3. PDF로 저장")
            print("0. 종료")
            
            choice = input("선택 (0-3): ").strip()
            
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