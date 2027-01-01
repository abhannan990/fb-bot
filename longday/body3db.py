"""The closer body shot (see body3d.py)."""
import os, runpy
os.environ["VAR"] = "b"; runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "body3d.py"), run_name="__main__")
