"""检查代码语法、镜头索引、边权算法和 GPU 帧布局，无需调用 Blender 或 Metal。"""
from pathlib import Path
import sys
import subprocess
import numpy as np

sys.dont_write_bytecode = True
from edges import check_layout
from opening import camera, shots
from rhythm import cue, render

root = Path(__file__).resolve().parent
for path in root.glob("*.py"):
    compile(path.read_text(), path.name, "exec")
subprocess.run(["bash", "-n", str(root / "render.sh")], check=True)
check_layout()
assert shots[0] == 0 and shots[-2] == 330 and shots[-1] >= 345
assert cue[:2] == [0, 15] and cue[-1] == 375
assert 345 + cue[-1] - cue[1] == 705
for keys in (shots, cue):
    assert np.all(np.diff(keys) > 0)
for vertical in [False, True]:
    for index in range(345):
        data = camera(index, vertical, auto=False)
        assert data.shape == (13, 4) and np.isfinite(data).all()
    for index in range(15, 375):
        data = render(index, vertical, auto=False)
        assert data.shape == (13, 4) and np.isfinite(data).all()
print("检查通过，完整版 705 帧，动作篇 375 帧。")
