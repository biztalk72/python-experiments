import seaborn as sns
import matplotlib.pyplot as plt

# Seaborn 스타일 설정
sns.set_theme(style="ticks", color_codes=True)

# 커스텀 색상 팔레트 설정
custom_palette = sns.color_palette("husl", 3)  # 3가지 색상으로 구성된 팔레트

# Iris 데이터셋 로드
iris = sns.load_dataset("iris")

# pairplot 생성
g = sns.pairplot(iris, 
                hue="species",
                palette=custom_palette,
                markers=["o", "s", "D"],
                plot_kws={'alpha': 0.8, 's': 80, 'edgecolor': 'k'})

# 그래프 제목 추가
plt.suptitle('Iris 데이터셋의 특성 상관관계', y=1.02, fontsize=14, fontweight='bold')

# 범례 위치 조정
g._legend.set_bbox_to_anchor((1.02, 0.5))
g._legend.set_title('종류')

# 그래프 표시
plt.tight_layout()
plt.show()

