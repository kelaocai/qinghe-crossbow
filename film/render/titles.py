"""通过环境变量指定本地字体，也可从 macOS 的字体目录读取。"""
import os
from pathlib import Path

def face(key, stem):
    path = os.environ.get(key)
    if path:
        candidate = Path(path).expanduser()
        if candidate.is_file():
            return str(candidate)
        raise FileNotFoundError(f"{key} 未指向可读字体文件")
    for folder in [Path.home() / 'Library/Fonts', Path('/Library/Fonts')]:
        for match in sorted(folder.glob(stem + '*')):
            if match.suffix.lower() in ('.ttf', '.otf'):
                return str(match)
    raise FileNotFoundError(f"找不到 {stem}，请用 {key} 指定字体绝对路径")

cn = face('QH_SANS', 'SourceHanSansCN-Heavy')
ser = face('QH_SERIF', 'SourceHanSerifCN-Heavy')
en = face('QH_LATIN', 'MiSans-Medium')
