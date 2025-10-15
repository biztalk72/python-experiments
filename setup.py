import sys
sys.setrecursionlimit(5000)  # Increase recursion limit
from cx_Freeze import setup, Executable

build_exe_options = {
    "packages": [
        "PyQt6",
        "PyQt6.QtCore",
        "PyQt6.QtGui",
        "PyQt6.QtWidgets",
        "numpy",
        "numpy.core",
        "matplotlib",
        "matplotlib.backends",
        "taichi"
    ],
    "includes": [
        "numpy.core._methods",
        "numpy.lib.format",
        "matplotlib.backends.backend_qt5agg",
    ],
    "include_files": [],
    "excludes": [
        "tkinter",
        "unittest",
        "email",
        "http",
        "xml",
        "pydoc",
        "pdb",
        "setuptools",
        "distutils",
        "PIL"
    ],
    "zip_include_packages": "*",
    "zip_exclude_packages": [],
    "optimize": 2,
    "include_msvcr": True,
    "namespace_packages": ["zope", "PyQt6"]
}
    "packages": ["PyQt6", "numpy", "matplotlib", "taichi"],
    "excludes": [],
    "include_files": []
}

setup(
    name="plot3D",
    version="1.0",
    description="Python Application",
    options={
        "build_exe": build_exe_options
    },
    executables=[
        Executable("plot3d4_app.py")
    ]
)

