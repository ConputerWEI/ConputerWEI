"""《食刻》汉堡模型交付复核脚本，AI 辅助编写。

运行示例    python3 tools/audit_glb.py /path/to/foodstage-3d
退出码      0 全部通过，1 文件缺失或检查失败，2 参数或根目录错误。

只读检查 4 对文件的 GLB 头部和 JSON 元数据。网格数和图片类型是此样例
的约定。完整 glTF 校验、视觉连续性和真机加载体验需要另行检查。
"""

import argparse
import json
import os
from pathlib import Path
from struct import Struct
import sys


HEADER = Struct("<4sIII4s")  # GLB 文件头和首个区块的头部
STAGES = range(4)
VARIANTS = (("models", "image/png"), ("models-mobile", "image/webp"))


def check_file(path: Path, expected_mime: str) -> int:
    """检查单个模型并返回实际字节数，无需读取二进制贴图和几何数据。"""
    with path.open("rb") as stream:
        header = stream.read(HEADER.size)
        if len(header) != HEADER.size:
            raise ValueError("头部不完整")
        magic, version, size, length, kind = HEADER.unpack(header)
        if magic != b"glTF" or version != 2:
            raise ValueError("需要 GLB 2.0 文件")
        if size != os.fstat(stream.fileno()).st_size:
            raise ValueError("声明长度与实际大小不符")
        if kind != b"JSON" or length % 4 or HEADER.size + length > size:
            raise ValueError("首个区块的类型或长度异常")
        meta = json.loads(stream.read(length).decode("utf-8"))

    if not isinstance(meta, dict):
        raise ValueError("JSON 根节点应为对象")
    meshes = meta.get("meshes")
    if not isinstance(meshes, list) or len(meshes) != 1 or not isinstance(meshes[0], dict):
        raise ValueError("应有 1 个网格")
    images = meta.get("images")
    if not isinstance(images, list) or len(images) != 2 or not all(
        isinstance(img, dict) and img.get("mimeType") == expected_mime for img in images
    ):
        raise ValueError(f"应有 2 张标为 {expected_mime} 的图片")
    return size


def audit(root: Path) -> int:
    original_total = mobile_total = passed = 0
    for stage in STAGES:
        name = f"burger-{stage}.glb"
        sizes = []
        for folder, mime in VARIANTS:
            relative = Path("public") / folder / name
            try:
                sizes.append(check_file(root / relative, mime))
            except (OSError, ValueError, RecursionError) as exc:
                detail = exc.strerror if isinstance(exc, OSError) else str(exc)
                print(f"需复核  {relative}  {detail}", file=sys.stderr)
        if len(sizes) != 2:
            continue

        original, mobile = sizes
        original_total += original
        mobile_total += mobile
        passed += 1
        print(f"{name}  {original:,} → {mobile:,} 字节，降幅 {1 - mobile / original:.1%}")

    if passed != len(STAGES):
        print(f"{passed}/{len(STAGES)} 对通过，暂不汇总体积。", file=sys.stderr)
        return 1
    print(f"{passed}/{len(STAGES)} 对通过，每个文件 1 个网格，2 张 PNG → 2 张 WebP。")
    reduction = 1 - mobile_total / original_total
    print(f"合计 {original_total:,} → {mobile_total:,} 字节，体积降幅 {reduction:.1%}。")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("root", type=Path, help="foodstage-3d 项目根目录，包含 public 目录")
    root = parser.parse_args().root
    if not root.is_dir():
        parser.error("请指定一个存在的项目根目录")
    return audit(root)


if __name__ == "__main__":
    sys.exit(main())
