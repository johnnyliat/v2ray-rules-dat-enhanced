#!/usr/bin/env python3
"""算本次构建的 build_hash：路由 + DNS 文件内容 + 脚本与测试内容 + 工具版本。

build_hash 覆盖 v2rayN/ 下全部 JSON（路由三套、DNS 三份、指针与模板），
按文件名排序逐个取内容哈希；再覆盖 scripts/ 下全部 .py 与 tests/
下全部文件（同样按相对路径排序取内容哈希）——改了校验或生成逻辑
即使 JSON 不变，哈希也会变，构建不再跳过；最后混入 geodat2srs
锁定 commit、Xray 与 sing-box 校验版本。任一变化都会改变哈希。

用途：manifest.json 里的 build_hash，以及 build.yml 跳过判断——
只有 source_hash（上游 dat）与 build_hash 都没变，才跳过发布；
上游没变但规则、DNS、脚本或工具变了，仍要重新构建发布。

用法：
  python3 scripts/build_hash.py \
    --geodat2srs-ref 368e4b32... --xray-version 26.11.9 \
    --singbox-version 1.14.8
只打印一行十六进制摘要。
"""

import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def compute(repo: Path, geodat2srs_ref: str, xray_version: str,
            singbox_version: str) -> str:
    digest = hashlib.sha256()
    for path in sorted((repo / "v2rayN").glob("*.json")):
        digest.update(path.name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    # 脚本与测试也进指纹：只取 .py（排除 __pycache__）与 tests/ 下
    # 的文件；顺序固定为相对路径排序，与 verify_release.py 的重算
    # 保持一致（见该文件，独立实现，不 import 本脚本）。
    code_files: list[Path] = []
    code_files += sorted((repo / "scripts").glob("*.py"))
    tests_dir = repo / "tests"
    if tests_dir.is_dir():
        code_files += sorted(p for p in tests_dir.iterdir()
                             if p.is_file())
    for path in code_files:
        rel = path.relative_to(repo).as_posix()
        digest.update(rel.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    for field in (geodat2srs_ref, xray_version, singbox_version):
        digest.update(field.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="计算 build_hash")
    parser.add_argument("--repo", default=str(ROOT))
    parser.add_argument("--geodat2srs-ref", required=True)
    parser.add_argument("--xray-version", required=True)
    parser.add_argument("--singbox-version", required=True)
    args = parser.parse_args()
    print(compute(Path(args.repo), args.geodat2srs_ref,
                  args.xray_version, args.singbox_version))


if __name__ == "__main__":
    main()
