# 清河弩 · Blender 道具项目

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
