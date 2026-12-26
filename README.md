# 清河弩 · Blender 道具项目

## 整件微缩摆件与回弹动画

[整件 3MF](miniature/Qinghe_Miniature.3mf) · [STL](miniature/Qinghe_Miniature.stl) · [Shapr3D 网格工程](miniature/Qinghe_Miniature.shapr) · [双机位动作演示](miniature/Qinghe_Motion.mp4) · [动画工程](miniature/Qinghe_Motion.blend)

长 160 mm 的单体摆件已通过带支撑离线切片，尚未实机打印。扳片和花盘只在动画中联动，打印件固定。详见[模型预览和检查记录](miniature/README.md)。

## 剧照细化版

[可编辑模型](detail/Qinghe_Detail.blend) · [高清全景](detail/Qinghe_Hero.png) · [产品结构图](detail/Qinghe_Structure.png) · [零件爆炸图](detail/Qinghe_Exploded.png) · [局部细节图](detail/Qinghe_Closeup.png)

新版用 Blender 5.3.0 制作。第 **1** 帧展示三支道具箭，第 **80** 帧展示 12 组外观分件。尾箍下的弧环为固定饰件。另有一块已完成离线切片检查的单体浮雕，详见[细化说明与验证结果](detail/README.md)。

## 初版工程

打开 [动画工程](blender/Qinghe_motion.blend)，切换到摄像机视图（小键盘 0），按空格播放。第 **361** 帧是爆炸图全景。若只想修改外形，请从[静态工程](blender/Qinghe.blend)开始。

![清河弩外观分组](previews/Qinghe_exploded.png)

[动画预览](previews/Qinghe_motion.mp4) · [三视图](previews/Qinghe.jpg) · [静态 GLB](exports/Qinghe.glb)

## 继续制作

工程使用 Blender 3.0.1 保存。木纹贴图已打包，另附[纹理原图](blender/textures/grain.png)。动画为 24 fps，共 576 帧。

| 帧 | 时间线标记 | 编辑位置 |
|---:|---|---|
| 1 | 外观 | 摄像机与整体构图 |
| 97 | 旋柄往复 | `05` 父对象的旋转关键帧 |
| 241 | 外观件分离 | 编号父对象的位置与旋转 |
| 361 | 分解全览 | 11 组父对象对应上图编号 |
| 416 | 复位 | 分组回收的时间与曲线 |
| 529 | 合体 | 结尾运镜 |

修改整体运动时选中编号父对象，修改造型时编辑其子网格。静态和动画文件各自独立，编辑不会自动同步。预览中的文字、引线和底色是后期叠加，不在 Blender 场景内。渲染输出目录为 `blender/renders/`。

## 参考与边界

以[军武次位面文章中林昭持弩的剧照](https://history.ifeng.com/c/8yBFqL4cERB)为外观参考。双翼、尾托和纹饰为推想补绘；旋柄运动与分组仅作视觉展示。非官方模型，不含可工作的内部机构或实物尺寸。
