import taichi as ti
import math
import time
# Initialize GPU acceleration
ti.init(arch=ti.gpu)

# Parameters
n = 400  # grid resolution
window_width = 1200
window_height = 800
parameters = {
    'zoom': ti.field(dtype=ti.f32, shape=()),
    'center_x': ti.field(dtype=ti.f32, shape=()),
    'center_y': ti.field(dtype=ti.f32, shape=()),
    'julia_x': ti.field(dtype=ti.f32, shape=()),
    'julia_y': ti.field(dtype=ti.f32, shape=())
}
# 3D mesh fields
vertices = ti.Vector.field(3, dtype=ti.f32, shape=(n * n))
indices = ti.field(dtype=ti.i32, shape=((n-1) * (n-1) * 6))
colors = ti.Vector.field(3, dtype=ti.f32, shape=(n * n))

@ti.func
def hsv_to_rgb(h: float, s: float, v: float) -> ti.Vector:
    h = h % 1.0
    i = ti.floor(h * 6)
    f = h * 6 - i
    p = v * (1 - s)
    q = v * (1 - f * s)
    t = v * (1 - (1 - f) * s)
    
    r, g, b = v, t, p
    if i == 1: r, g, b = q, v, p
    elif i == 2: r, g, b = p, v, t
    elif i == 3: r, g, b = p, q, v
    elif i == 4: r, g, b = t, p, v
    elif i == 5: r, g, b = v, p, q
    
    return ti.Vector([r, g, b])

@ti.func
def complex_sqr(z):
    return ti.Vector([z[0]**2 - z[1]**2, z[1] * z[0] * 2])

@ti.kernel
def initialize_mesh():
    # Generate indices for triangles
    for i, j in ti.ndrange(n-1, n-1):
        quad_id = i * (n-1) + j
        # First triangle
        indices[quad_id * 6 + 0] = i * n + j
        indices[quad_id * 6 + 1] = (i + 1) * n + j
        indices[quad_id * 6 + 2] = i * n + (j + 1)
        # Second triangle
        indices[quad_id * 6 + 3] = (i + 1) * n + j
        indices[quad_id * 6 + 4] = (i + 1) * n + (j + 1)
        indices[quad_id * 6 + 5] = i * n + (j + 1)

@ti.kernel
def compute_julia_set(t: float):
    zoom = parameters['zoom'][None]
    center_x = parameters['center_x'][None]
    center_y = parameters['center_y'][None]
    julia_x = parameters['julia_x'][None]
    julia_y = parameters['julia_y'][None]

    for i, j in ti.ndrange(n, n):
        # Normalize coordinates with zoom and center offsets
        x = (float(i) / n * 4.0 - 2.0) / zoom + center_x
        y = (float(j) / n * 4.0 - 2.0) / zoom + center_y
        
        c = ti.Vector([julia_x, julia_y])
        z = ti.Vector([x, y])
        
        iterations = 0
        while z.norm() < 20.0 and iterations < 50:
            z = complex_sqr(z) + c
            iterations += 1
        
        # Calculate height and color based on iterations
        height = (1.0 - iterations * 0.02) * 0.5
        vertex_id = i * n + j
        vertices[vertex_id] = ti.Vector([x, y, height])
        
        # Color calculation using HSV
        hue = (iterations * 0.02 + t * 0.1) % 1.0
        sat = 0.8
        val = 1.0 if iterations < 50 else 0.0
        colors[vertex_id] = hsv_to_rgb(hue, sat, val)
# Initialize the window and scene
window = ti.ui.Window("3D Julia Set", (window_width, window_height))
canvas = window.get_canvas()
scene = window.get_scene()
camera = ti.ui.Camera()

# Initialize camera position
camera.position(0.0, 0.0, 3.0)
camera.lookat(0.0, 0.0, 0.0)
camera.up(0.0, 1.0, 0.0)

initialize_mesh()

# Initialize parameters
parameters['zoom'][None] = 1.0
parameters['center_x'][None] = 0.0
parameters['center_y'][None] = 0.0
parameters['julia_x'][None] = -0.8
parameters['julia_y'][None] = 0.0

# UI
# Main loop
t = 0.0
while window.running:
    # Update Julia set
    compute_julia_set(t)
    t += 0.03
    
    # Mouse interaction
    mouse_x, mouse_y = window.get_cursor_pos()
    if window.is_pressed("LMB"):
        parameters['julia_x'][None] = (mouse_x - 0.5) * 4
        parameters['julia_y'][None] = (mouse_y - 0.5) * 4

    # Mouse wheel zoom
    wheel_dx, wheel_dy = window.get_scroll()
    if wheel_dy != 0:
        zoom_factor = 0.1
        parameters['zoom'][None] *= (1.0 - wheel_dy * zoom_factor)
        parameters['zoom'][None] = max(0.1, min(5.0, parameters['zoom'][None]))

    # Camera controls
    camera.track_user_inputs(window, movement_speed=0.03, hold_key=ti.ui.RMB)

    # UI controls
    gui = window.get_gui()
    gui.begin("Julia Set Controls", 0.02, 0.02, 0.3, 0.4)

    gui.text("Parameters")
    gui.separator()

    # Julia set parameters
    _, parameters['julia_x'][None] = gui.slider_float("Julia Real (X)", parameters['julia_x'][None], -2.0, 2.0)
    _, parameters['julia_y'][None] = gui.slider_float("Julia Imag (Y)", parameters['julia_y'][None], -2.0, 2.0)

    gui.separator()
    gui.text("View Controls")
    gui.separator()

    # View parameters
    _, parameters['zoom'][None] = gui.slider_float("Zoom Level", parameters['zoom'][None], 0.1, 5.0)
    _, parameters['center_x'][None] = gui.slider_float("Center X", parameters['center_x'][None], -2.0, 2.0)
    _, parameters['center_y'][None] = gui.slider_float("Center Y", parameters['center_y'][None], -2.0, 2.0)

    gui.separator()
    gui.text("Current Values:")
    gui.text(f"Julia Set: ({parameters['julia_x'][None]:.3f}, {parameters['julia_y'][None]:.3f})")
    gui.text(f"Center: ({parameters['center_x'][None]:.3f}, {parameters['center_y'][None]:.3f})")
    gui.text(f"Zoom: {parameters['zoom'][None]:.2f}x")

    gui.end()

    # Scene setup
    scene.set_camera(camera)
    scene.point_light(pos=(0, 1, 2), color=(1, 1, 1))
    scene.ambient_light((0.1, 0.1, 0.1))
    
    # Draw mesh
    try:
        scene.mesh(
            vertices=vertices,
            indices=indices,
            per_vertex_color=colors,
            two_sided=True
        )
    except Exception as e:
        print(f"Error rendering mesh: {e}")
        
    # Render
    canvas.scene(scene)
    window.show()
