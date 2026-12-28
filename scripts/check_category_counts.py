#!/usr/bin/env python3
"""O3 实质守卫：统计 dat 里使用分类（动态收集）的条目数，写出或与上一版比对。

查实质、不只查数量：manifest 记的是从 dat 里解析出来的各分类
条目数，构建时和上一版 manifest 逐项比对；任一分类缩水时，
逐条算丢失的域名/CIDR，丢掉的条目里被新版其他分类承接的不算
丢失，只有真正无人承接的超过上限才失败，失败时打印无人承接
的清单；缩水但全部被承接的只警告、不失败；扩张只打印提示、
不拦。无人承接的判定是双条件的：既要超过绝对上限（默认 10 条），
也要超过旧版条目数的相对比例（默认 0.1%）——大分类（如 cn
十万条）的常规上游清理（几十条、占比极小）只警告、不失败，
小分类丢几条占比就大，仍会被绝对上限拦住。上一版 dat 缺失时
无法做覆盖核对，退回旧的数量规则（缩水超阈值即失败，
fail-closed），并注明原因。

geosite 解析复用 crosscheck_upstream.parse_geosite 与 Cover；
geoip 是这里自己写的最小解析（GeoIPList 里每个条目计 CIDR 条数）。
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
    [--prev-geosite-dat ./prev/geosite.dat] \\
    [--prev-geoip-dat ./prev/geoip.dat] [--threshold 20] \\
    [--max-uncovered 10]
"""

import argparse
import ipaddress
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crosscheck_upstream import Cover, iter_fields, parse_geosite  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_THRESHOLD = 20.0
MAX_UNCOVERED_LOST = 10
MAX_UNCOVERED_RATIO = 0.001
MAX_UNCOVERED_PRINT = 100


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
    geosite, geoip, _variants = collect_categories(repo)
    return geosite, geoip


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
        if counts["geosite"][name] == 0:
            raise ValueError(f"geosite:{name} 在 dat 里条目数为 0，"
                             "使用中的分类不能为空")
    for name in sorted(geoip_cats):
        if name not in geoip:
            raise ValueError(f"geoip.dat 里没有使用中的分类: {name}")
        counts["geoip"][name] = len(geoip[name])
        if counts["geoip"][name] == 0:
            raise ValueError(f"geoip:{name} 在 dat 里条目数为 0，"
                             "使用中的分类不能为空")
    return counts


def domain_set(geosite_dat: Path) -> dict[str, set[str]]:
    """geosite 各分类的域名集合（Domain/Full 型条目，Regex 不计）。"""
    cats = parse_geosite(geosite_dat)
    out: dict[str, set[str]] = {}
    for name, entries in cats.items():
        out[name] = {v for t, v in entries if t in (2, 3)}
    return out


def uncovered_geosite_lost(lost: set[str], new_cats) -> list[str]:
    """丢失域名里无人承接的：新版全部 geosite 分类的并集都覆盖不到。

    覆盖按域名串本身判（Full 精确 / Domain 后缀 / Plain 子串，
    见 Cover）；Regex 型条目不参与覆盖判断。注意近似之处：
    旧版 Domain 型条目在新版只剩 Full 时，域名本身算被承接，
    它的子域名承接与否不在此列——dat 里只列域名串，子域名
    无法逐条枚举，只能按串判。
    """
    entries = [e for cat in new_cats.values() for e in cat]
    cover = Cover(entries)
    return sorted(d for d in lost if not cover.covered(d))


def uncovered_geoip_lost(lost: set[tuple[bytes, int]],
                         new_cats) -> list[str]:
    """丢失 CIDR 里无人承接的：没有新版任一 CIDR 是它的超网。

    新版 CIDR 展开成 ipaddress 网络（含 IPv4 与 IPv6），丢失的
    CIDR 被任一新网络包含（supernet_of，含相等）即算承接。
    只和同版本的网络比：IPv4 与 IPv6 混用 supernet_of 会抛
    TypeError，须先按 version 过滤。
    """
    new_nets = []
    for cidrs in new_cats.values():
        for ip, prefix in cidrs:
            new_nets.append(ipaddress.ip_network((ip, prefix),
                                                 strict=False))
    uncovered: list[str] = []
    for ip, prefix in sorted(lost):
        net = ipaddress.ip_network((ip, prefix), strict=False)
        if not any(n.supernet_of(net) for n in new_nets
                   if n.version == net.version):
            uncovered.append(str(net))
    return uncovered


def compare(prev_manifest: Path, current_counts: dict,
            prev_geosite_dat: Path | None, geosite_dat: Path | None,
            threshold: float, prev_geoip_dat: Path | None = None,
            geoip_dat: Path | None = None,
            max_uncovered: int = MAX_UNCOVERED_LOST,
            max_uncovered_ratio: float = MAX_UNCOVERED_RATIO) -> int:
    """按覆盖核对 + 数量阈值比对上一版。返回 0（通过/仅警告）或 1（失败）。"""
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
    old_domains = new_domains = None
    old_geoip = new_geoip = None
    if prev_geosite_dat and prev_geosite_dat.is_file() \
            and geosite_dat and geosite_dat.is_file():
        old_domains = domain_set(prev_geosite_dat)
        new_domains = domain_set(geosite_dat)
    if prev_geoip_dat and prev_geoip_dat.is_file() \
            and geoip_dat and geoip_dat.is_file():
        old_geoip = parse_geoip(prev_geoip_dat)
        new_geoip = parse_geoip(geoip_dat)
    failures: list[str] = []
    # 新版 dat 的分类缓存（懒加载）：用于区分“上游真丢分类”与
    # “路由主动移除”。只有在某分类本版 counts 缺失时才解析。
    new_dat_cache: dict[str, dict | None] = {}

    def new_dat_count(kind: str, name: str) -> int | None:
        """新版 dat 里该分类的条目数；dat 不可用或无此分类时返回 None。"""
        if kind not in new_dat_cache:
            dat_path = geosite_dat if kind == "geosite" else geoip_dat
            parsed = None
            if dat_path is not None and dat_path.is_file():
                try:
                    parsed = (parse_geosite(dat_path) if kind == "geosite"
                              else parse_geoip(dat_path))
                except Exception:
                    parsed = None
            new_dat_cache[kind] = parsed
        parsed = new_dat_cache[kind]
        if parsed is None or name not in parsed:
            return None
        return len(parsed[name])

    for kind in ("geosite", "geoip"):
        for name, old in sorted(prev_counts.get(kind, {}).items()):
            new = current_counts.get(kind, {}).get(name)
            if new is None:
                # 本版 counts 里没有：先区分是“上游 dat 真丢了”还是
                # “路由主动移除了”。新版 dat 里还有且条目数 > 0 时，
                # 是路由主动移除（例如 google-cn 从直连规则拿掉），
                # 只提示、不阻塞；只有新版 dat 里真的没它（或 0 条）
                # 才算分类消失。dat 不可用时 fail-closed，走原失败分支。
                new_count = new_dat_count(kind, name)
                if new_count is not None and new_count > 0:
                    print(f"提示: {kind}:{name} 已从路由移除"
                          f"（上一版 {old} 条，新版 dat 里仍有 {new_count} 条），"
                          "主动移除，不阻塞")
                    continue
                failures.append(
                    f"{kind}:{name}: 分类消失（上一版 {old} 条，本版无此分类）")
                print(f"失败: {kind}:{name} 分类消失，上一版 {old} 条")
                continue
            if old == 0:
                continue
            shrink = (old - new) / old * 100
            if shrink <= 0:
                print(f"提示: {kind}:{name} {old} → {new} 条"
                      f"（{'扩张' if new > old else '不变'}，不限）")
                continue
            # 缩水：先做覆盖核对，能核对时数量阈值不再单独拦。
            can_cover = (old_domains is not None and new_domains is not None
                         if kind == "geosite"
                         else old_geoip is not None and new_geoip is not None)
            if can_cover:
                if kind == "geosite":
                    lost = (old_domains.get(name, set())
                            - new_domains.get(name, set()))
                    new_cats = parse_geosite(geosite_dat)
                    uncovered = uncovered_geosite_lost(lost, new_cats)
                    old_base = len(old_domains.get(name, set()))
                else:
                    lost = (set(old_geoip.get(name, []))
                            - set(new_geoip.get(name, [])))
                    uncovered = uncovered_geoip_lost(lost, new_geoip)
                    old_base = len(old_geoip.get(name, []))
                # 实质判定须同时满足两个条件才失败：无人承接数超过
                # 绝对上限，且占旧版的比例超过相对上限。大分类的
                # 常规上游清理（如 cn 十万条里清掉几十条垃圾域名，
                # 占比 0.06%）只警告、不失败；小分类丢几条占比就大，
                # 仍会被拦住。绝对上限与相对比例缺一不可。
                uncovered_ratio = (len(uncovered) / old_base
                                   if old_base else 0.0)
                if (len(uncovered) > max_uncovered
                        and uncovered_ratio > max_uncovered_ratio):
                    msg = (f"{kind}:{name}: 缩水 {shrink:.1f}%（{old} → {new} 条），"
                           f"丢失 {len(lost)} 条，其中无人承接 {len(uncovered)} 条，"
                           f"超过上限 {max_uncovered} 条"
                           f"（占旧版 {uncovered_ratio:.2%}，超过相对上限 "
                           f"{max_uncovered_ratio:.2%}）")
                    print(f"失败: {msg}")
                    shown = uncovered[:MAX_UNCOVERED_PRINT]
                    print("  无人承接的清单"
                          f"（共 {len(uncovered)} 条，先列 {len(shown)} 条）: "
                          + ", ".join(shown))
                    failures.append(msg)
                else:
                    print(f"警告: {kind}:{name} 缩水 {shrink:.1f}%（{old} → {new} 条），"
                          f"丢失 {len(lost)} 条，其中无人承接 {len(uncovered)} 条"
                          f"（占旧版 {uncovered_ratio:.2%}，在容忍量内），"
                          "只警告、不失败")
            else:
                # 上一版 dat 缺失，无法做覆盖核对：退回旧的数量规则。
                msg = (f"{kind}:{name}: 缩水 {shrink:.1f}%（{old} → {new} 条）")
                print(f"注意: 未提供上一版 {kind}.dat，无法做覆盖核对，"
                      "按数量规则判定（fail-closed）")
                if shrink > threshold:
                    print(f"失败: {msg}，超过阈值 {threshold}%")
                    failures.append(msg + f"，超过阈值 {threshold}%")
                else:
                    print(f"警告: {msg}，在阈值 {threshold}% 以内，"
                          "只警告、不失败")
    for kind in ("geosite", "geoip"):
        for name in sorted(current_counts.get(kind, {})):
            if name not in prev_counts.get(kind, {}):
                print(f"提示: 新增使用分类 {kind}:{name} "
                      f"（{current_counts[kind][name]} 条）")
    if failures:
        print(f"check_category_counts.py: {len(failures)} 个分类未通过实质检查")
        return 1
    print("check_category_counts.py: 比对通过"
          "（缩水均被新版承接或在阈值以内）")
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
                        help="上一版 geosite.dat（用于覆盖核对）")
    parser.add_argument("--prev-geoip-dat", default=None,
                        help="上一版 geoip.dat（用于覆盖核对）")
    parser.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD,
                        help=f"缩水阈值百分比（默认 {DEFAULT_THRESHOLD}；"
                             "仅在无法做覆盖核对时用）")
    parser.add_argument("--max-uncovered", type=int,
                        default=MAX_UNCOVERED_LOST,
                        help=f"无人承接丢失上限条数（默认 {MAX_UNCOVERED_LOST}）")
    parser.add_argument("--max-uncovered-ratio", type=float,
                        default=MAX_UNCOVERED_RATIO,
                        help=f"无人承接丢失占旧版比例上限（默认 {MAX_UNCOVERED_RATIO}；"
                             "须与 --max-uncovered 同时超过才失败）")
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
                           geosite_dat, args.threshold,
                           Path(args.prev_geoip_dat)
                           if args.prev_geoip_dat else None,
                           geoip_dat, args.max_uncovered,
                           args.max_uncovered_ratio)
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
