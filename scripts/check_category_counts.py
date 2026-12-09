#!/usr/bin/env python3
"""O3 实质守卫：统计 dat 里使用分类（动态收集）的条目数，写出或与上一版比对。

查实质、不只查数量：manifest 记的是从 dat 里解析出来的各分类
条目数，构建时和上一版 manifest 逐项比对；任一分类缩水超过
阈值（默认 20%）或消失，构建失败并打印缩水分类、旧/新条目数
与抽查丢失域名；缩水在阈值以内只警告；扩张不限。

geosite 解析复用 crosscheck_upstream.parse_geosite；geoip 是
这里自己写的最小解析（GeoIPList 里每个条目计 CIDR 条数）。
使用分类从路由与 DNS 文件动态收集，复用
verify_cores.collect_categories——这是构建内校验，不是独立
验证器（独立验证器是 scripts/verify_release.py，它不 import
仓库里任何其他脚本）；为避免循环 import，这里在函数里才
import verify_cores。

用法：
  python3 scripts/check_category_counts.py \\
    --geoip-dat ./publish/geoip.dat --geosite-dat ./publish/geosite.dat \\
    --write-counts ./tmp/category-counts.json
  python3 scripts/check_category_counts.py \\
    --geoip-dat ./publish/geoip.dat --geosite-dat ./publish/geosite.dat \\
    --compare ./prev/manifest.json ./tmp/category-counts.json \\
    [--prev-geosite-dat ./prev/geosite.dat] [--threshold 20]
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crosscheck_upstream import iter_fields, parse_geosite  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_THRESHOLD = 20.0
MAX_LOST_SAMPLE = 20


def fail(msg: str) -> None:
    print(f"check_category_counts.py: 失败: {msg}", file=sys.stderr)


def parse_geoip(path: Path) -> dict[str, list[tuple[bytes, int]]]:
    """最小解析 geoip.dat，返回 {小写分类名: [(ip 字节, 前缀长), ...]}。

    GeoIPList：顶层 field 1（长度分隔）重复出现，每项一个 GeoIP；
    GeoIP：field 1 是 country_code（字符串），field 2（长度分隔）
    重复出现，每项一个 CIDR；CIDR：field 1 是 ip 字节，field 2
    是前缀长（varint）。只计数，不展开地址。
    """
    data = path.read_bytes()
    cats: dict[str, list[tuple[bytes, int]]] = {}
    for field, wire, value in iter_fields(data):
        if field != 1 or wire != 2:
            raise ValueError(f"geoip.dat 顶层字段异常: field={field} wire={wire}")
        code = None
        cidrs: list[tuple[bytes, int]] = []
        for f2, _w2, v2 in iter_fields(value):
            if f2 == 1:
                code = v2.decode("utf-8")
            elif f2 == 2:
                ip = None
                prefix = None
                for f3, _w3, v3 in iter_fields(v2):
                    if f3 == 1:
                        ip = v3
                    elif f3 == 2:
                        prefix = v3
                if ip is None or prefix is None:
                    raise ValueError("geoip.dat 里有缺字段的 CIDR 条目")
                cidrs.append((ip, prefix))
        if code is None:
            raise ValueError("geoip.dat 里有缺 country_code 的分类")
        cats[code.lower()] = cidrs
    if not cats:
        raise ValueError(f"geoip.dat 解析出 0 个分类: {path}")
    return cats


def collect_used_categories(repo: Path) -> tuple[set[str], set[str]]:
    """复用 verify_cores.collect_categories（构建内校验，见模块 docstring）。"""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from verify_cores import collect_categories
    return collect_categories(repo)


def count_categories(repo: Path, geoip_dat: Path,
                     geosite_dat: Path) -> dict[str, dict[str, int]]:
    """当前使用分类各自的条目数：{"geosite": {...}, "geoip": {...}}。"""
    geosite_cats, geoip_cats = collect_used_categories(repo)
    geosite = parse_geosite(geosite_dat)
    geoip = parse_geoip(geoip_dat)
    counts: dict[str, dict[str, int]] = {"geosite": {}, "geoip": {}}
    for name in sorted(geosite_cats):
        if name not in geosite:
            raise ValueError(f"geosite.dat 里没有使用中的分类: {name}")
        counts["geosite"][name] = len(geosite[name])
    for name in sorted(geoip_cats):
        if name not in geoip:
            raise ValueError(f"geoip.dat 里没有使用中的分类: {name}")
        counts["geoip"][name] = len(geoip[name])
    return counts


def domain_set(geosite_dat: Path) -> dict[str, set[str]]:
    """geosite 各分类的域名集合（Domain/Full 型条目，Regex 不计）。"""
    cats = parse_geosite(geosite_dat)
    out: dict[str, set[str]] = {}
    for name, entries in cats.items():
        out[name] = {v for t, v in entries if t in (2, 3)}
    return out


def compare(prev_manifest: Path, current_counts: dict,
            prev_geosite_dat: Path | None, geosite_dat: Path | None,
            threshold: float) -> int:
    """按阈值比对上一版条目数。返回 0（通过/仅警告）或 1（失败）。"""
    if not prev_manifest.is_file():
        print(f"警告: 上一版 manifest 缺失（{prev_manifest}），"
              "没有可比对的条目数，本次不做缩水比对、不阻塞。")
        return 0
    prev = json.loads(prev_manifest.read_text(encoding="utf-8"))
    prev_counts = prev.get("category_counts")
    if not prev_counts:
        print("警告: 上一版 manifest 里没有 category_counts 字段"
              "（旧版 Release），本次不做缩水比对、不阻塞。")
        return 0
    old_domains = None
    new_domains = None
    if prev_geosite_dat and prev_geosite_dat.is_file() \
            and geosite_dat and geosite_dat.is_file():
        old_domains = domain_set(prev_geosite_dat)
        new_domains = domain_set(geosite_dat)
    failures: list[str] = []
    for kind in ("geosite", "geoip"):
        for name, old in sorted(prev_counts.get(kind, {}).items()):
            new = current_counts.get(kind, {}).get(name)
            if new is None:
                failures.append(
                    f"{kind}:{name}: 分类消失（上一版 {old} 条，本版无此分类）")
                print(f"失败: {kind}:{name} 分类消失，上一版 {old} 条")
                continue
            if old == 0:
                continue
            shrink = (old - new) / old * 100
            if shrink > threshold:
                msg = (f"{kind}:{name}: 缩水 {shrink:.1f}%（{old} → {new} 条），"
                       f"超过阈值 {threshold}%")
                print(f"失败: {msg}")
                if kind == "geosite" and old_domains is not None \
                        and new_domains is not None:
                    lost = sorted(old_domains.get(name, set())
                                  - new_domains.get(name, set()))
                    print(f"  抽查丢失域名（{len(lost)} 个，最多列 "
                          f"{MAX_LOST_SAMPLE} 个）: "
                          + ", ".join(lost[:MAX_LOST_SAMPLE]))
                elif kind == "geoip":
                    print(f"  geoip 类只打印条目数差：少了 {old - new} 条 CIDR")
                else:
                    print("  （未提供上一版 geosite.dat，无法列出丢失域名）")
                failures.append(msg)
            elif shrink > 0:
                print(f"警告: {kind}:{name} 缩水 {shrink:.1f}%（{old} → {new} 条），"
                      f"在阈值 {threshold}% 以内，只警告、不失败")
            else:
                print(f"提示: {kind}:{name} {old} → {new} 条"
                      f"（{'扩张' if new > old else '不变'}，不限）")
    for kind in ("geosite", "geoip"):
        for name in sorted(current_counts.get(kind, {})):
            if name not in prev_counts.get(kind, {}):
                print(f"提示: 新增使用分类 {kind}:{name} "
                      f"（{current_counts[kind][name]} 条）")
    if failures:
        print(f"check_category_counts.py: {len(failures)} 个分类缩水超阈值")
        return 1
    print("check_category_counts.py: 比对通过（缩水均在阈值以内或无缩水）")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="分类条目数实质守卫")
    parser.add_argument("--repo", default=str(ROOT))
    parser.add_argument("--geoip-dat", required=True)
    parser.add_argument("--geosite-dat", required=True)
    parser.add_argument("--write-counts", default=None,
                        help="把当前条目数写到该 JSON 文件")
    parser.add_argument("--compare", nargs=2, default=None, metavar=("PREV_MANIFEST", "CURRENT_COUNTS"),
                        help="比对上一版 manifest 与当前条目数 JSON")
    parser.add_argument("--prev-geosite-dat", default=None,
                        help="上一版 geosite.dat（用于列出丢失域名抽查）")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD,
                        help=f"缩水阈值百分比（默认 {DEFAULT_THRESHOLD}）")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    geoip_dat = Path(args.geoip_dat)
    geosite_dat = Path(args.geosite_dat)
    try:
        if args.compare is not None:
            prev_manifest = Path(args.compare[0])
            current = json.loads(Path(args.compare[1]).read_text(encoding="utf-8"))
            return compare(prev_manifest, current,
                           Path(args.prev_geosite_dat)
                           if args.prev_geosite_dat else None,
                           geosite_dat, args.threshold)
        counts = count_categories(repo, geoip_dat, geosite_dat)
        if args.write_counts:
            out = Path(args.write_counts)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(counts, indent=2, sort_keys=True) + "\n",
                           encoding="utf-8")
            print(f"条目数已写到 {out}")
        print(json.dumps(counts, indent=2, sort_keys=True))
        return 0
    except ValueError as exc:
        fail(str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
