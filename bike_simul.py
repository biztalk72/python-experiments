import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import math
from matplotlib.patches import Arc

# 기준 설정
handlebar_reach = 80  # 일반 핸들바 리치 (mm)
handlebar_drop = 125  # 일반 핸들바 드롭 (mm)

# 스택/리치 및 스템 길이로부터 가상의 핸들 포지션을 계산
def calculate_reach_drop(stack, reach, stem_length, stem_angle_deg=6):
    angle_rad = np.radians(stem_angle_deg)
    dx = stem_length * np.cos(angle_rad)
    dy = stem_length * np.sin(angle_rad)
    x = reach + dx + handlebar_reach
    y = stack + dy - handlebar_drop
    return x, y

# 비교할 조합
configs = [
    {"label": "Dogma F8 + 100mm", "stack": 530, "reach": 387, "stem": 100},
    {"label": "SEKA S + 110mm", "stack": 520, "reach": 383, "stem": 110},
    {"label": "SEKA M + 100mm", "stack": 540, "reach": 390, "stem": 100},
]

# 계산
positions = []
for cfg in configs:
    x, y = calculate_reach_drop(cfg["stack"], cfg["reach"], cfg["stem"])
    positions.append({"label": cfg["label"], "X Position": x, "Y Position": y})

df_positions = pd.DataFrame(positions)

# 전체 그래프 설정
plt.figure(figsize=(15, 5))

# 1. 전체 비교 그래프
plt.subplot(131)
sns.scatterplot(data=df_positions, x="X Position", y="Y Position", hue="label", s=100)
for _, row in df_positions.iterrows():
    plt.text(row["X Position"] + 5, row["Y Position"], row["label"], fontsize=9)
plt.xlabel("Horizontal Reach (mm)")
plt.ylabel("Vertical Drop (mm)")
plt.title("전체 비교")
plt.grid(True)
plt.gca().invert_yaxis()

# 2. Dogma F8 상세 그래프
plt.subplot(132)
dogma_data = df_positions[df_positions['label'].str.contains('Dogma')]
sns.scatterplot(data=dogma_data, x="X Position", y="Y Position", s=150, color='red')
plt.text(dogma_data["X Position"].iloc[0] + 5, dogma_data["Y Position"].iloc[0], 
         dogma_data["label"].iloc[0], fontsize=9)
plt.xlabel("Horizontal Reach (mm)")
plt.ylabel("Vertical Drop (mm)")
plt.title("Dogma F8 상세")
plt.grid(True)
plt.gca().invert_yaxis()

# 3. SEKA 비교 그래프
plt.subplot(133)
seka_data = df_positions[df_positions['label'].str.contains('SEKA')]
sns.scatterplot(data=seka_data, x="X Position", y="Y Position", hue="label", s=150)
for _, row in seka_data.iterrows():
    plt.text(row["X Position"] + 5, row["Y Position"], row["label"], fontsize=9)
plt.xlabel("Horizontal Reach (mm)")
plt.ylabel("Vertical Drop (mm)")
plt.title("SEKA 모델 비교")
plt.grid(True)
plt.gca().invert_yaxis()

plt.suptitle("자전거 프레임 핸들 포지션 비교", fontsize=14, y=1.05)
plt.tight_layout()
plt.show()
