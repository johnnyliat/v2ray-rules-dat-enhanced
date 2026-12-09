#!/usr/bin/env python3
"""v2 核心校验：路由/DNS 引用的全部分类 + 真实 Xray/sing-box 检查。

在发布 Release / 推 release 分支之前运行，任一失败即退出非零，
CI 构建随之失败，旧版保留。

查三件事，缺一不可：
  1. SRS 完整性：从路由 JSON 与 DNS JSON 里动态收集全部
     geosite:/geoip: 分类（不手写清单，改规则也不会漏检），
     逐个核对对应的 .srs 文件在转换产物里存在且以 SRS 魔数
     （53 52 53 01）开头。随后是 A5 产出 dat 解包断言：
     使用分类在 dat 里存在且条目数 > 0、关键域名在预期
     分类里、dat 与 SRS 分类集合按基底一致。
  2. Xray：用 whitelist.json 的规则 + dns_v2ray_normal.json 拼一个
     最小测试配置（SOCKS 入站，proxy/direct/block 三个出站，
     geo 文件用刚下载的 dat），跑 `xray run -test` 必须通过。
  3. sing-box：用 whitelist.json 翻译的路由规则 + 新格式 DNS
     （dns_singbox_normal.json）拼最小配置，跑
     `sing-box check -c` 必须通过；再实际启动一次
     （`sing-box run`，等到 "sing-box started" 后停掉），因为
     check 查不出启动时才报的错——实测发现 sing-box 1.14 会在
     启动时拒绝把 DNS 查询 detour 到空的 direct 出站
     （FATAL），而 check 对同一份配置放行。

翻译注意（sing-box 规则内多字段是 AND、同一字段内是 OR）：
  Xray 一条规则里的 domain 列表是 OR；翻成 sing-box 时，
  geosite: 条目进 rule_set、domain: 条目进 domain，两类混在
  一条规则里必须拆成两条同出站规则，否则会变成 AND 而误判。
  ip 列表同理：geoip: 进 rule_set、纯 IP 进 ip_cidr。

测试配置里的 proxy 出站用 dummy socks（127.0.0.1:9，无真实节点）：
  只是为了让配置能启动——空的 direct 出站会被 sing-box 1.14
  在启动 DNS transport 时拒绝。direct 出站保持空 direct，
  以便覆盖“仓库 DNS 片段在空 direct 出站下也能启动”这一情形。

用法：
  python3 scripts/verify_cores.py \
    --srs-dir ./tmp/sing-box --asset-dir ./publish \
    --xray ./tools/xray --singbox ./tools/sing-box

路径默认相对仓库根目录。--skip-xray / --skip-singbox 只供本地
排障，CI 里禁止跳过。
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
# A5 产出 dat 解包断言用的解析器：geosite 复用 crosscheck_upstream，
# geoip 复用 check_category_counts 的最小解析（构建内校验）。
from check_category_counts import parse_geoip  # noqa: E402
from crosscheck_upstream import Cover, parse_geosite  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRS_MAGIC = b"SRS\x01"

# A5 关键域名夹具（写死为测试夹具）：断言它们在预期的分类里。
# baidu.com 在 geosite:cn 里、google.com 在 geolocation-!cn 里，
# 是 2026-12-09 解析 Loyalsoldier geosite.dat 核实过的事实，
# 不是按常识编的；dat 换了上游版本后若不再成立，断言会如实失败。
KEY_DOMAIN_FIXTURES = (
    ("baidu.com", "cn"),
    ("google.com", "geolocation-!cn"),
)

XRAY_VERSION = "26.11.9"
SINGBOX_VERSION = "1.14.8"

ROUTING_FILES = ("whitelist.json", "global.json", "blacklist.json")
SINGBOX_DNS_FILES = ("dns_singbox_normal.json", "tun_singbox_dns.json")


def fail(msg: str) -> None:
    print(f"verify_cores.py: 失败: {msg}", file=sys.stderr)


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001 - 任何读/解析失败都是校验失败
        raise ValueError(f"读 {path} 失败: {exc}") from exc


def collect_categories(repo: Path) -> tuple[set[str], set[str]]:
    """返回 (geosite 分类名, geoip 分类名)，名字不含 geosite:/geoip: 前缀。"""
    geosite: set[str] = set()
    geoip: set[str] = set()
    v2rayn = repo / "v2rayN"

    def add_domain_entry(entry: str) -> None:
        if entry.startswith("geosite:"):
            geosite.add(entry[len("geosite:"):].split("@")[0])
        # domain: / regex: / keyword: 等不是分类，跳过

    def add_ip_entry(entry: str) -> None:
        if entry.startswith("geoip:"):
            name = entry[len("geoip:"):].split("@")[0]
            if not name.startswith("!"):  # geoip:!cn 是否定，不是分类文件
                geoip.add(name)
        # 纯 IP / CIDR 不是分类，跳过

    for name in ROUTING_FILES:
        rules = load_json(v2rayn / name)
        if not isinstance(rules, list):
            raise ValueError(f"{name}: 顶层不是数组")
        for rule in rules:
            for entry in rule.get("domain", []):
                add_domain_entry(entry)
            for entry in rule.get("ip", []):
                add_ip_entry(entry)

    # Xray DNS：domains 里的 geosite: 也要核对；expectIPs 里的
    # geoip:!cn 是否定，add_ip_entry 已排除。
    dns_xray = load_json(v2rayn / "dns_v2ray_normal.json")
    for server in dns_xray.get("servers", []):
        if isinstance(server, dict):
            for entry in server.get("domains", []):
                add_domain_entry(entry)
            for entry in server.get("expectIPs", []):
                add_ip_entry(entry)

    # sing-box DNS：rule_set 里已经是文件词干，直接收。
    srs_stems: set[str] = set()
    for name in SINGBOX_DNS_FILES:
        dns_sb = load_json(v2rayn / name)
        for rule in dns_sb.get("rules", []):
            for stem in rule.get("rule_set", []):
                srs_stems.add(stem)
    for stem in srs_stems:
        if stem.startswith("geosite-"):
            geosite.add(stem[len("geosite-"):])
        elif stem.startswith("geoip-"):
            geoip.add(stem[len("geoip-"):])
        else:
            raise ValueError(f"sing-box DNS rule_set 词干无法识别: {stem!r}")

    if not geosite and not geoip:
        raise ValueError("一个分类都没收集到，收集逻辑可能已失效")
    return geosite, geoip


def check_srs(repo: Path, srs_dir: Path, geosite: set[str], geoip: set[str]) -> dict[str, Path]:
    """核对每个分类的 .srs 存在且魔数正确；返回 {词干: 绝对路径}。"""
    stems: dict[str, Path] = {}
    checked = 0
    for name in sorted(geosite):
        stems[f"geosite-{name}"] = srs_dir / "rule-set-geosite" / f"geosite-{name}.srs"
    for name in sorted(geoip):
        stems[f"geoip-{name}"] = srs_dir / "rule-set-geoip" / f"geoip-{name}.srs"
    for stem, path in sorted(stems.items()):
        checked += 1
        if not path.is_file():
            raise ValueError(f"缺失 SRS 文件: {stem}（应为 {path}）")
        if path.read_bytes()[:4] != SRS_MAGIC:
            raise ValueError(f"SRS 文件魔数不对: {stem}（{path}）")
    print(f"SRS 完整性: {checked} 个分类全部存在且魔数正确 "
          f"（geosite {len(geosite)} 个，geoip {len(geoip)} 个）")
    return {stem: path.resolve() for stem, path in stems.items()}


def check_dat_assertions(asset_dir: Path, srs_dir: Path,
                         geosite: set[str], geoip: set[str]) -> None:
    """A5 产出 dat 解包断言（构建内校验，SRS 完整性检查之后跑）。

    断言四件事：
      1. 使用分类在 dat 里存在且条目数 > 0；
      2. 关键域名在预期分类里（写死的测试夹具，见
         KEY_DOMAIN_FIXTURES 注释）；
      3. dat 里的每个分类都有对应的 SRS 词干；
      4. 每个 SRS 词干的基底（去 @属性后缀）都是 dat 里的分类。
    第 3、4 条按“基底”比对，不按逐字相等：geodat2srs 会对带 @属性
    的条目多产一批 `@属性` 变体 SRS（如 geosite-geolocation-cn@cn），
    实测线上 release 分支有 464 个这类变体，逐字相等会被误杀——
    这是 2026-12-09 拿已发布分支文件清单对照新 dat 发现的。
    """
    geosite_cats = parse_geosite(asset_dir / "geosite.dat")
    geoip_cats = parse_geoip(asset_dir / "geoip.dat")
    for name in sorted(geosite):
        if name not in geosite_cats or not geosite_cats[name]:
            raise ValueError(f"A5: geosite.dat 里没有使用中的分类 "
                             f"或条目数为 0: {name}")
    for name in sorted(geoip):
        if name not in geoip_cats or not geoip_cats[name]:
            raise ValueError(f"A5: geoip.dat 里没有使用中的分类 "
                             f"或条目数为 0: {name}")
    print(f"A5: 使用分类在 dat 里存在且条目数 > 0 "
          f"（geosite {len(geosite)} 个，geoip {len(geoip)} 个）")
    if "cn" not in geoip_cats or not geoip_cats["cn"]:
        raise ValueError("A5: geoip.dat 里没有 geoip:cn 或条目数为 0")
    print(f"A5: geoip:cn 存在，{len(geoip_cats['cn'])} 条 CIDR")

    for domain, cat in KEY_DOMAIN_FIXTURES:
        cat_cover = Cover(geosite_cats.get(cat, []))
        if not cat_cover.covered(domain):
            raise ValueError(f"A5: 关键域名 {domain} 不在 geosite:{cat} 里")
    print(f"A5: 关键域名夹具通过 "
          f"（{', '.join(f'{d} 在 {c} 里' for d, c in KEY_DOMAIN_FIXTURES)}）")

    def srs_stems(kind: str) -> set[str]:
        sub = srs_dir / f"rule-set-{kind}"
        prefix = f"{kind}-"
        stems = set()
        for path in sub.glob(f"{prefix}*.srs"):
            stems.add(path.name[len(prefix):-len(".srs")])
        return stems

    for kind, dat_cats in (("geosite", geosite_cats), ("geoip", geoip_cats)):
        stems = srs_stems(kind)
        missing = sorted(set(dat_cats) - stems)
        if missing:
            raise ValueError(f"A5: dat 里有、SRS 缺失的 {kind} 分类: "
                             f"{missing[:20]}"
                             f"（共 {len(missing)} 个）")
        orphan_base = sorted({s.split("@")[0] for s in stems} - set(dat_cats))
        if orphan_base:
            raise ValueError(f"A5: SRS 里有、dat 里没有的 {kind} 分类基底: "
                             f"{orphan_base[:20]}"
                             f"（共 {len(orphan_base)} 个）")
        variants = sum(1 for s in stems if "@" in s)
        print(f"A5: dat 与 SRS 分类集合一致（{kind}：dat {len(dat_cats)} 个分类"
              f"都有对应 SRS，SRS {len(stems)} 个词干基底都在 dat 里，"
              f"其中 @属性变体 {variants} 个）")


def build_xray_config(repo: Path, work_dir: Path) -> Path:
    """用 whitelist.json + dns_v2ray_normal.json 拼最小 Xray 测试配置。"""
    rules = load_json(repo / "v2rayN" / "whitelist.json")
    dns = load_json(repo / "v2rayN" / "dns_v2ray_normal.json")
    xray_rules = []
    for rule in rules:
        item = {"outboundTag": rule["outboundTag"]}
        for key in ("domain", "ip", "port", "network"):
            if key in rule:
                item[key] = rule[key]
        xray_rules.append(item)
    config = {
        "log": {"loglevel": "warning"},
        "inbounds": [
            {
                "port": 11080,
                "listen": "127.0.0.1",
                "protocol": "socks",
                "settings": {"udp": True},
            }
        ],
        "outbounds": [
            {"tag": "proxy", "protocol": "freedom"},
            {"tag": "direct", "protocol": "freedom"},
            {"tag": "block", "protocol": "blackhole"},
        ],
        "routing": {"domainStrategy": "IPOnDemand", "rules": xray_rules},
        "dns": dns,
    }
    path = work_dir / "xray-test.json"
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def build_singbox_config(repo: Path, work_dir: Path, srs_paths: dict[str, Path]) -> Path:
    """用 whitelist.json 翻译的路由 + 新格式 DNS 拼最小 sing-box 配置。"""
    rules = load_json(repo / "v2rayN" / "whitelist.json")
    dns = load_json(repo / "v2rayN" / "dns_singbox_normal.json")

    sb_rules = []
    for rule in rules:
        outbound = rule["outboundTag"]
        action = "reject" if outbound == "block" else "route"
        base: dict = {}
        if "port" in rule:
            port = rule["port"]
            # "0-65535" -> port_range，"443" -> port
            if "-" in str(port):
                lo, hi = str(port).split("-", 1)
                base["port_range"] = [f"{lo}:{hi}"]
            else:
                base["port"] = int(port)
        if "network" in rule:
            nets = [n.strip() for n in str(rule["network"]).split(",")]
            base["network"] = nets[0] if len(nets) == 1 else nets
        domains = [e[len("domain:"):] for e in rule.get("domain", [])
                   if e.startswith("domain:")]
        geosites = [e[len("geosite:"):].split("@")[0] for e in rule.get("domain", [])
                    if e.startswith("geosite:")]
        geoips = [e[len("geoip:"):].split("@")[0] for e in rule.get("ip", [])
                  if e.startswith("geoip:")]
        plain_ips = [e for e in rule.get("ip", []) if not e.startswith("geoip:")]

        # 同一字段内 OR、不同字段间 AND：混用必须拆条，否则误判。
        variants: list[dict] = []
        if domains:
            variants.append({"domain": domains})
        if geosites:
            variants.append({"rule_set": [f"geosite-{g}" for g in geosites]})
        if geoips:
            variants.append({"rule_set": [f"geoip-{g}" for g in geoips]})
        if plain_ips:
            variants.append({"ip_cidr": plain_ips})
        if not variants:
            variants.append({})
        for variant in variants:
            item = dict(variant)
            item.update(base)
            if action == "reject":
                item["action"] = "reject"
            else:
                item["outbound"] = outbound
            sb_rules.append(item)

    # DNS 规则引用的 rule_set 也必须在 route.rule_set 里定义。
    dns_stems: set[str] = set()
    for rule in dns.get("rules", []):
        dns_stems.update(rule.get("rule_set", []))
    needed = {f"geosite-{g}" for g in
              [e[len("geosite:"):].split("@")[0] for r in rules for e in r.get("domain", [])
               if e.startswith("geosite:")]}
    needed |= {f"geoip-{g}" for g in
               [e[len("geoip:"):].split("@")[0] for r in rules for e in r.get("ip", [])
                if e.startswith("geoip:")]}
    needed |= dns_stems
    rule_sets = []
    for stem in sorted(needed):
        if stem not in srs_paths:
            raise ValueError(f"sing-box 路由需要 rule_set {stem}，但 SRS 校验未覆盖它")
        rule_sets.append({
            "type": "local",
            "tag": stem,
            "format": "binary",
            "path": str(srs_paths[stem]),
        })

    # sing-box 1.14 起强制要求：出站拨号解析域名必须有 default_domain_resolver
    #（或逐出站 domain_resolver），否则 check 直接 FATAL。测试配置里用 local；
    # 仓库的 DNS 片段本身不含 route 层，v2rayN 生成完整配置时由它负责该字段。
    config = {
        # 日志用 info：smoke 启动靠日志里的 "sing-box started" 判断，
        # warn 级别会把这行压掉。
        "log": {"level": "info"},
        "inbounds": [
            {"type": "mixed", "tag": "mixed-in", "listen": "127.0.0.1",
             "listen_port": 11081}
        ],
        "outbounds": [
            # proxy 用 dummy socks（见模块 docstring）：空 direct 出站
            # 会被 sing-box 1.14 在启动 DNS transport 时拒绝。
            {"type": "socks", "tag": "proxy", "server": "127.0.0.1",
             "server_port": 9, "version": "5"},
            {"type": "direct", "tag": "direct"},
            {"type": "block", "tag": "block"},
        ],
        "route": {"rule_set": rule_sets, "rules": sb_rules, "final": "proxy",
                  "default_domain_resolver": "local"},
        "dns": dns,
    }
    path = work_dir / "singbox-test.json"
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def run(cmd: list[str], env: dict | None, label: str) -> None:
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=120)
    tail = (proc.stdout + proc.stderr).strip().splitlines()[-5:]
    if proc.returncode != 0:
        raise ValueError(f"{label} 失败（退出码 {proc.returncode}）:\n" + "\n".join(tail))
    print(f"{label}: 通过")
    for line in tail:
        if line.strip():
            print(f"  {line.strip()}")


def smoke_start_singbox(sb_bin: Path, cfg: Path, work_dir: Path, version: str) -> None:
    """实际启动 sing-box 再停掉：check 查不出启动时才报的错。

    等日志出现 "sing-box started" 即算通过，随后停掉进程；
    20 秒内没出现、或进程提前退出、或日志出现 FATAL，均算失败。
    """
    import time

    log_path = work_dir / "singbox-smoke.log"
    with open(log_path, "w", encoding="utf-8") as log:
        proc = subprocess.Popen([str(sb_bin), "run", "-c", str(cfg)],
                                stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.time() + 20
            while time.time() < deadline:
                if proc.poll() is not None:
                    raise ValueError(
                        f"sing-box {version} 启动失败，提前退出（退出码 {proc.returncode}），"
                        f"见 {log_path}")
                if "sing-box started" in log_path.read_text(encoding="utf-8",
                                                             errors="replace"):
                    print(f"sing-box {version} run 启动: 通过（sing-box started）")
                    return
                time.sleep(0.5)
            raise ValueError(f"sing-box {version} 启动超时，20 秒内未出现 "
                             f"sing-box started，见 {log_path}")
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=10)


def main() -> int:
    parser = argparse.ArgumentParser(description="校验 SRS 完整性与真实核心配置")
    parser.add_argument("--repo", default=str(ROOT))
    parser.add_argument("--srs-dir", default="tmp/sing-box")
    parser.add_argument("--asset-dir", default="publish")
    parser.add_argument("--xray", default="tools/xray")
    parser.add_argument("--singbox", default="tools/sing-box")
    parser.add_argument("--work-dir", default="tmp/verify")
    parser.add_argument("--skip-xray", action="store_true")
    parser.add_argument("--skip-singbox", action="store_true")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    srs_dir = (repo / args.srs_dir).resolve() if not Path(args.srs_dir).is_absolute() \
        else Path(args.srs_dir)
    asset_dir = (repo / args.asset_dir).resolve() if not Path(args.asset_dir).is_absolute() \
        else Path(args.asset_dir)
    work_dir = (repo / args.work_dir).resolve() if not Path(args.work_dir).is_absolute() \
        else Path(args.work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    try:
        for needed in (asset_dir / "geoip.dat", asset_dir / "geosite.dat"):
            if not needed.is_file():
                raise ValueError(f"缺失 Geo 文件: {needed}（先下载上游 dat）")

        geosite, geoip = collect_categories(repo)
        print(f"收集到分类: geosite {sorted(geosite)}")
        print(f"收集到分类: geoip {sorted(geoip)}")
        srs_paths = check_srs(repo, srs_dir, geosite, geoip)
        check_dat_assertions(asset_dir, srs_dir, geosite, geoip)

        if not args.skip_xray:
            xray_bin = Path(args.xray)
            if not xray_bin.is_file():
                raise ValueError(f"找不到 Xray 可执行文件: {xray_bin}")
            cfg = build_xray_config(repo, work_dir)
            import os
            env = dict(os.environ)
            env["XRAY_LOCATION_ASSET"] = str(asset_dir)
            out = subprocess.run(
                [str(xray_bin), "run", "-test", "-c", str(cfg)],
                env=env, capture_output=True, text=True, timeout=120)
            if out.returncode != 0 or "Configuration OK" not in (out.stdout + out.stderr):
                raise ValueError("Xray run -test 失败:\n" +
                                 (out.stdout + out.stderr).strip()[-2000:])
            print(f"Xray {XRAY_VERSION} run -test: 通过（Configuration OK）")

        if not args.skip_singbox:
            sb_bin = Path(args.singbox)
            if not sb_bin.is_file():
                raise ValueError(f"找不到 sing-box 可执行文件: {sb_bin}")
            cfg = build_singbox_config(repo, work_dir, srs_paths)
            run([str(sb_bin), "check", "-c", str(cfg)], None,
                f"sing-box {SINGBOX_VERSION} check")
            smoke_start_singbox(sb_bin, cfg, work_dir, SINGBOX_VERSION)

        print("verify_cores.py: 全部通过")
        return 0
    except ValueError as exc:
        fail(str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
