"""将 mesh.bin 的三角面变成 GPU 线框权重。行序保持原样，xyz 分别为三个顶点的对边。"""
from pathlib import Path
import json
import numpy as np

ROOT = Path.cwd()


def edge_weights(mesh):
    # 只焊接同一动画组中完全相同的坐标，避免薄片与相邻零件粘连。
    p = mesh[:, :, :3].astype(np.float64)
    normals = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    area2 = np.linalg.norm(normals, axis=1)
    if np.any(area2 == 0):
        raise ValueError("输入含有零面积三角形")
    normals /= area2[:, None]
    x, y, z = p.reshape(-1, 3).T
    group = mesh[:, :, 7].ravel()
    perm = np.lexsort((z, y, x, group))
    start = np.zeros(len(x), dtype=bool)
    for column in (x, y, z, group):
        v = column[perm]
        start[1:] |= v[1:] != v[:-1]
    ids = np.empty(len(x), dtype=np.uint64)
    ids[perm] = start.cumsum()
    ids = ids.reshape(-1, 3)
    a, b = ids[:, [1, 2, 0]], ids[:, [2, 0, 1]]
    code = ((np.minimum(a, b) << 32) | np.maximum(a, b)).ravel()
    order = np.argsort(code)
    sorted_code = code[order]
    offsets = np.r_[0, 1 + np.flatnonzero(sorted_code[:-1] != sorted_code[1:]), len(code)]
    pairs = offsets[:-1][np.diff(offsets) == 2]
    first, second = order[pairs], order[pairs + 1]
    i, j = first // 3, second // 3
    cos_angle = np.einsum('ij,ij->i', normals[i], normals[j])
    # 细长面法线容易放大 float32 舍入误差。排除在坐标精度内共面的三角剖分线。
    length = np.linalg.norm(p[i, (first + 1) % 3] - p[i, (first + 2) % 3], axis=1)
    height = np.minimum(area2[i], area2[j]) / length
    separation = np.sqrt(np.maximum(0., 1. - cos_angle ** 2)) * height
    weights = np.select(
        [mesh[i, 0, 3] != mesh[j, 0, 3],
         cos_angle < np.cos(np.deg2rad(30.)),
         cos_angle <= np.cos(np.deg2rad(5.)),
         (cos_angle >= np.cos(np.deg2rad(.08))) | (separation <= 4.e-7)],
        [1., 1., .6, 0.], default=.24)
    # 外轮廓、未缝合的边或多重交接的边均保留。共享边在两侧应有相同的权重。
    lines = np.ones(len(code), dtype='<f4')
    lines[first] = lines[second] = weights
    out = np.zeros((len(mesh), 4), dtype='<f4')
    out[:, :3] = lines.reshape(-1, 3)
    return out


def check_layout():
    # 相邻两面分别使用 0 和 2 号对边，并遍历角度分档和共面材质交界。
    mesh = np.zeros((2, 3, 8), dtype='<f4')
    mesh[0, :, :3] = [[0, 1, 0], [0, 0, 0], [1, 0, 0]]
    for angle, material, value in [(0, 0, 0), (2, 0, .24), (15, 0, .6), (60, 0, 1), (0, 1, 1)]:
        r = np.deg2rad(angle)
        mesh[1, :, :3] = [[1, 0, 0], [0, 0, 0], [0, -np.cos(r), np.sin(r)]]
        mesh[1, :, 3] = material
        np.testing.assert_allclose(edge_weights(mesh), [[value, 1, 1, 0], [1, 1, value, 0]])


if __name__ == '__main__':
    check_layout()
    metadata = json.loads((ROOT / 'mesh.json').read_text())
    mesh = np.fromfile(ROOT / 'mesh.bin', dtype='<f4').reshape(metadata['triangles'], 3, 8)
    out = edge_weights(mesh)
    path = ROOT / 'edge.bin'
    out.tofile(path)
    assert path.stat().st_size == 16 * len(mesh)
    assert np.array_equal(np.fromfile(path, dtype='<f4').reshape(-1, 4), out)
    assert not np.any(out[:, 3])
    values, counts = np.unique(out[:, :3], return_counts=True)
    print('三角形', len(mesh), '字节', path.stat().st_size, '权重分布', dict(zip(values, counts)))
