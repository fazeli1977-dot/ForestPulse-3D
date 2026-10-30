import os, zipfile

root = r"c:\Users\alireza fazeli\Desktop\ForestPulse-3D"
out = r"c:\Users\alireza fazeli\Desktop\ForestPulse-3D_light.zip"
exclude_dirs = {".venv", ".git", "__pycache__", ".pytest_cache"}

with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
    for dirpath, dirnames, filenames in os.walk(root):
        # prune excluded dirs
        dirnames[:] = [d for d in dirnames if d not in exclude_dirs]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            arc = os.path.relpath(full, os.path.dirname(root))
            zf.write(full, arc)

print("done", os.path.getsize(out))
