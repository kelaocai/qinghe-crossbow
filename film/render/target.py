"""清河弩片尾道具 · 朱漆铜鼓靶。局部空间靶心位于原点，脸面朝向 -X。"""
from pathlib import Path
from math import pi, sin, cos
import numpy as np

IRON, SILVER, BRONZE, GOLD, BLACK, RED = 5, 6, 7, 8, 9, 10
triangles = []


def normalized(v):
    return v / np.maximum(1.e-30, np.linalg.norm(v, axis=-1, keepdims=True))


def store(p, m, n=None):
    p = np.asarray(p).reshape(-1, 3, 3)
    face = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    keep = np.linalg.norm(face, axis=-1) > 1.e-11
    if n is None:
        n = normalized(face)[:, None, :]
    out = np.empty((len(p), 3, 8), dtype='<f4')
    out[:, :, :3] = p
    out[:, :, 3] = m
    out[:, :, 4:7] = n
    out[:, :, 7] = 20
    triangles.append(out[keep])


def lathe(profile, samples, origin=(0, 0, 0)):
    # (半径, 纵深, 从此点到下一点表面的材质)。轮廓的软边由相邻切线夹角决定。
    t = np.arange(samples) * (2*pi/samples)
    radials = np.stack([np.zeros_like(t), np.sin(t), np.cos(t)], axis=-1)
    rx = np.array([row[:2] for row in profile])
    vectors = normalized(np.diff(rx, axis=0))
    def normal(v):
        return v[1] * radials - [v[0], 0, 0]
    def boundary(i):
        if i > 0 and i < len(vectors) and vectors[i-1]@vectors[i] > .60:
            return normal(normalized(vectors[i] + vectors[i-1]))
        return None
    corners = [origin + radials*r + [x,0,0] for r,x in rx]
    for i, (_, _, mat) in enumerate(profile[:-1]):
        a, b = corners[i:i+2]
        na, nb = boundary(i), boundary(i+1)
        if na is None: na = normal(vectors[i])
        if nb is None: nb = normal(vectors[i])
        def faces(u, v):
            U, V = np.roll(u,-1,axis=0), np.roll(v,-1,axis=0)
            return np.stack([u,v,V, u,V,U], axis=1).reshape(-1, 3, 3)
        store(faces(a,b), mat, faces(na,nb))


# 靶心朱砂釉，腹板乌铁，边缘有错金复线，外圈包铜。
lathe([
    (0,0,RED), (.082,.0006,RED), (.17,.0032,RED), (.237,.007,RED),
    (.274,.010,BRONZE), (.277,.008,GOLD), (.281,.008,BRONZE), (.283,.011,RED),
    (.326,.017,RED), (.337,.023,BLACK), (.341,.026,BRONZE),
    (.345,.004,GOLD), (.353,-.001,GOLD), (.373,-.001,GOLD), (.379,.003,BRONZE),
    (.387,.022,BRONZE), (.396,.029,BLACK), (.401,.033,IRON),
    (.416,.033,GOLD), (.422,.030,GOLD), (.432,.030,BRONZE),
    (.439,.039,BLACK), (.452,.064,IRON), (.461,.070,IRON),
    (.909,.070,BLACK), (.926,.065,BRONZE), (.937,.041,GOLD),
    (.941,.038,GOLD), (.950,.038,BRONZE), (.958,.050,BLACK),
    (.967,.054,RED), (1.019,.054,BLACK), (1.025,.047,BRONZE),
    (1.032,.034,GOLD), (1.038,.031,GOLD), (1.055,.031,BRONZE),
    (1.069,.041,IRON), (1.082,.059,BLACK), (1.093,.063,IRON),
    (1.343,.063,BLACK), (1.355,.057,BRONZE), (1.367,.032,GOLD),
    (1.374,.029,GOLD), (1.382,.029,BRONZE), (1.390,.037,BLACK),
    (1.394,.044,RED), (1.558,.044,BLACK), (1.565,.037,BRONZE),
    (1.573,.025,GOLD), (1.583,.020,BRONZE), (1.609,.020,BRONZE),
    (1.630,.027,BRONZE), (1.645,.043,IRON), (1.650,.064,IRON),
    (1.650,.104,BRONZE), (1.643,.115,GOLD), (1.643,.133,BRONZE),
    (1.649,.141,IRON), (1.649,.168,BLACK), (1.632,.186,RED),
    (1.632,.303,BRONZE), (1.646,.317,BRONZE), (1.646,.345,GOLD),
    (1.638,.355,BRONZE), (1.608,.365,IRON), (0,.365,IRON),
], 384)


def polar(x, r, a):
    return np.array([x, r*sin(a), r*cos(a)])


def surface(rows, materials):
    rows = np.array(rows)
    for j, m in enumerate(materials):
        a, b = rows[:-1,j], rows[:-1,j+1]
        c, d = rows[1:,j], rows[1:,j+1]
        store(np.stack((a, c, d, a, d, b), axis=1), m)


# 内圈八长八短的莲瓣，折面铜胎、错金叶缘和金色叶脉。
def petal(theta, r0, r1, width, rise, silhouette):
    rows = []
    for t in np.linspace(0,1,15):
        r = r0 + t*(r1-r0)
        swell = .016 + sin(t*pi)**.78 * (1.12-.56*t)
        rows.append([polar(.074 - rise*h*(.30+.70*swell),r,theta+w*width*swell/r)
                     for w,h in silhouette])
    # 隐藏瓣首、瓣足的断面。
    rows[0] = [p + [.027,0,0] for p in rows[0]]
    rows[-1] = [p + [.027,0,0] for p in rows[-1]]
    return rows


for i in range(8):
    ang = i*pi/4
    surface(petal(ang,.453,.918,.18,.044,[
        (-1,0),(-.91,.55),(-.79,.64),(-.66,.37),(-.09,.91),(0,1),(.09,.91),
        (.66,.37),(.79,.64),(.91,.55),(1,0)]),
        [BRONZE,GOLD,BRONZE,IRON,GOLD,GOLD,IRON,BRONZE,GOLD,BRONZE])
    surface(petal(ang+pi/8,.482,.801,.095,.035,[
        (-1,0),(-.79,.70),(-.64,.66),(0,1),(.64,.66),(.79,.70),(1,0)]),
        [BRONZE,GOLD,BRONZE,BRONZE,GOLD,BRONZE])
    lathe([(0,.037,RED),(.020,.039,RED),(.027,.045,GOLD),(.031,.040,GOLD),
           (.038,.042,BRONZE),(.043,.072,BRONZE)],24,polar(0,.856,ang+pi/8))


# 雷纹带。每个回钩独立起伏，采用斜切连接使转角连续。
def relief(theta, path, width, mat):
    path = np.asarray(path)
    dirs = normalized(np.diff(path,axis=0))
    n = np.stack([-dirs[:,1], dirs[:,0]],axis=-1)
    bisector = normalized(n[1:]+n[:-1])
    offset = np.vstack([n[:1],bisector/np.sum(bisector*n[:-1],axis=1,keepdims=True),n[-1:]])
    rows = []
    for p,delta in zip(path,offset):
        row = []
        for k,x in [(-1,.065),(-.65,.047),(.65,.047),(1,.065)]:
            r,s = p + width*k*delta
            row.append(polar(x,r,theta+s/1.218))
        rows.append(row)
    surface(rows,[BRONZE,mat,BRONZE])
    for row in (rows[0],rows[-1][::-1]):
        store([row[0],row[1],row[2],row[0],row[2],row[3]],BRONZE)


for i in range(24):
    angle = i*pi/12
    # 对称连环双回纹
    path = [(1.204,-.077),(1.204,-.101),(1.247,-.101),(1.247,-.046),
            (1.159,-.046),(1.159,-.141),(1.299,-.141),(1.299,.0)]
    for sign in (1,-1):
        relief(angle,[(1.218+sign*(r-1.218),sign*s) for r,s in path],.011,GOLD)
    relief(angle,[(1.159,0),(1.299,0)],.011,GOLD)

# 外缘包钉与黑色底圈
for i in range(48):
    theta = 2*pi*i/48
    lathe([(0,-.020,GOLD),(.021,-.018,GOLD),(.038,-.008,BRONZE),
           (.048,.007,BRONZE),(.049,.017,BLACK),(.055,.021,BLACK),
           (.060,.021,GOLD),(.065,.026,BRONZE),(.067,.046,BRONZE)],
          20,polar(0,1.476,theta))


data = np.concatenate(triangles)
assert len(data) < 100000 and np.isfinite(data).all()
assert np.allclose(np.linalg.norm(data[:,:,4:7],axis=-1),1,atol=1e-5)
assert np.max(np.linalg.norm(data[:,:,1:3],axis=-1)) < 1.65001
tri = data[:,:,:3]
faces = normalized(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
assert (np.sum(data[:,:,4:7] * faces[:,None],axis=2) > .35).all()
data.tofile(Path('target.bin'))
print(f'{len(data):,} triangles / {data.nbytes:,} bytes')
print('Bounds:', tri.min((0,1)), tri.max((0,1)))
