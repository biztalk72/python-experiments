import numpy as np
import matplotlib.pyplot as plt

# 랜덤 시드 설정
np.random.seed(19680801)

# 데이터 생성
N = 50
x = np.random.rand(N)
y = np.random.rand(N)
colors = np.random.rand(N)
area = (30 * np.random.rand(N))**2

# 산점도 생성
plt.scatter(x, y, s=area, c=colors, alpha=0.5)
plt.title('랜덤 산점도')
plt.xlabel('X 축')
plt.ylabel('Y 축')
plt.colorbar(label='색상 값')
plt.grid(True)

# 그래프 표시
plt.show()
