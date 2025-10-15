import taichi as ti
import numpy as np

# GPU 가속 및 고해상도 설정
ti.init(arch=ti.gpu, device_memory_GB=4)

# 해상도 설정
res = 1024
pixels = ti.Vector.field(3, dtype=ti.f32, shape=(res, res))
zbuffer = ti.field(dtype=ti.f32, shape=(res, res))

# 3D 메시 설정
mesh_size = 200
vertices = ti.Vector.field(3, dtype=ti.f32, shape=(mesh_size * mesh_size))
colors = ti.Vector.field(3, dtype=ti.f32, shape=(mesh_size * mesh_size))

@ti.func
def sombrero(x, y, t):
    r = ti.sqrt(x*x + y*y) * 2.0
    base = ti.sin(r) / (r + 1e-5)
    wave = ti.sin(r - t) * 0.1
    return (base + wave) * 2.0

@ti.kernel
def generate_mesh(t: float):
    for i, j in ti.ndrange(mesh_size, mesh_size):
        idx = i * mesh_size + j
        
        # 정규화된 좌표
        x = (float(i) / mesh_size - 0.5) * 8.0
        y = (float(j) / mesh_size - 0.5) * 8.0
        z = sombrero(x, y, t)
        
        # 버텍스 위치 저장
        vertices[idx] = ti.Vector([x, y, z])
        
        # 동적 컬러 계산
        h = (z + 1.0) * 0.5
        colors[idx] = ti.Vector([
            ti.sin(h * 3.14159 + t) * 0.5 + 0.5,
            ti.sin(h * 3.14159 + t + 2.094) * 0.5 + 0.5,
            ti.sin(h * 3.14159 + t + 4.189) * 0.5 + 0.5
        ])

# 3D 렌더링을 위한 창 설정
window = ti.ui.Window("3D Sombrero Function", (res, res), vsync=True)
canvas = window.get_canvas()
scene = ti.ui.Scene()
camera = ti.ui.Camera()

# 카메라 초기 설정
camera.position(5, 5, 3)
camera.lookat(0, 0, 0)
camera.up(0, 0, 1)

# 메인 렌더링 루프
t = 0.0
while window.running:
    # 카메라 제어
    camera.track_user_inputs(window, movement_speed=0.03, hold_key=ti.ui.RMB)
    
    # 메시 업데이트
    generate_mesh(t)
    
    # 씬 설정
    scene.set_camera(camera)
    scene.ambient_light((0.1, 0.1, 0.1))
    scene.point_light(pos=(2, 2, 2), color=(1, 1, 1))
    scene.point_light(pos=(-2, 2, 2), color=(0.5, 0.5, 0.8))
    
    # 메시 렌더링
    scene.particles(vertices, per_vertex_color=colors, radius=0.02)
    
    # 화면 업데이트
    canvas.scene(scene)
    window.show()
    
    t += 0.03
