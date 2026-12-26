# 清河弩动画 · 重建画面

这一版从 [Blender 场景](../../miniature/Qinghe_Motion.blend) 读取道具，在 Metal 里生成手稿、线框、材质、镜头运动和碎盾特效。横、竖版各有一套相机。输出为 30 fps 的静音 MP4，适合重新配乐和剪辑。画面里的动作是影视表演，不用于验证实物性能。

## 准备环境

实测环境为 Apple Silicon、Blender 5.3、Python 3、NumPy 1.26、Pillow 10.2 和 SciPy 1.10。还需要 macOS 的 Metal 图形设备、Xcode 命令行工具、支持 libx264 的 FFmpeg 和 ffprobe。进入仓库根目录后执行以下命令。

```bash
cd film/render
python3 -m venv .build/venv
source .build/venv/bin/activate
python3 -m pip install -r requirements.txt
python3 check.py
```

字幕需要思源黑体 CN Heavy、思源宋体 CN Heavy 和 MiSans Medium。可通过[思源黑体](https://github.com/adobe-fonts/source-han-sans)、[思源宋体](https://github.com/adobe-fonts/source-han-serif)与 [MiSans](https://hyperos.mi.com/font/zh/download/) 取得字体。脚本会在用户和系统字体目录查找对应的单字重 OTF 或 TTF。若使用自定义目录，可将下列路径换成本机实际位置。仓库不分发字体文件。

```bash
export QH_SANS="$HOME/Library/Fonts/SourceHanSansCN-Heavy.otf"
export QH_SERIF="$HOME/Library/Fonts/SourceHanSerifCN-Heavy.otf"
export QH_LATIN="$HOME/Library/Fonts/MiSans-Medium.ttf"
```

## 渲染

```bash
bash render.sh both preview full
QH_REUSE=1 bash render.sh both 4K full
QH_REUSE=1 bash render.sh vertical 1080p action
```

| 参数 | 选项 | 含义 |
|---|---|---|
| 画幅 | `wide`、`vertical`、`both` | 横屏、竖屏或两者 |
| 画质 | `preview`、`1080p`、`4K` | 预览长边 640 像素，后两档开启四倍抗锯齿及多时刻采样 |
| 剪辑 | `full`、`action` | 全片 705 帧，或从「成器」开始的 375 帧 |

成片与缓存保存在 `.build/`。例如 `wide_4K_full.mp4` 是 23.5 秒横版，`vertical_1080p_action.mp4` 为 12.5 秒竖版。重复渲染将替换同名文件。首次生成缓存约需 450 MB，可单独执行 `bash render.sh prepare`。修改模型、字体、Python 或渲染器源码后，请去掉 `QH_REUSE=1` 重建。自定义 Blender 程序和场景文件可分别通过 `BLENDER` 与 `QH_MODEL` 指定绝对路径。

如果已在相邻的音效工程生成匹配的音轨，可直接封装，无需再次编码画面。以下示例对应上面的竖版动作篇。

```bash
ffmpeg -n -i .build/vertical_1080p_action.mp4 -i ../audio/.build/vertical_action.m4a \
  -map 0:v -map 1:a -c copy -movflags +faststart .build/vertical_with_sound.mp4
```

## 镜头与分工

- `export.py` 按模型原有的编号分组导出三角面和法线。改模时保留分组名及道具坐标系。
- `edges.py` 计算线框边权，`press.py` 生成海报字版，`opening.py` 编排片头镜头，`intro.metal` 绘制手稿、白模和成器画面。
- `target.py` 与 `fracture.py` 生成装饰盾与分裂碎片。`direct.py` 与 `portrait.py` 提供相机和动作曲线，`rhythm.py` 调整速度、镜位和字卡。
- `engine.mm` 加载两套着色器。`action.metal` 完成后段光影、粒子、景深和片名。

完整剪辑使用片头第 0 至 344 帧，再接动作序列第 15 至 374 帧。动作篇从片头第 330 帧起取 15 帧「成器」，接入同一动作序列。放弦、破盾、片名分别在全片第 17、21、22 秒，动作篇对应第 6、10、11 秒。
