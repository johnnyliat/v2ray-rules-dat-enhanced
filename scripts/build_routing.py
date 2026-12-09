#!/usr/bin/env python3
"""从 custom-direct.txt / custom-proxy.txt 生成 v2rayN 路由 JSON。

唯一源头是仓库根目录的两个 custom 文件；v2rayN/*.json 全部由
本脚本生成，禁止手改。生成是确定性的：同一份输入两次运行
输出逐字节相同。

分流（白名单，首条命中即执行；域名规则在前、IP 规则在后）：
  域名在前是为了少解析：IPOnDemand 走到 IP 规则时才解析域名，
  IP 规则放前面会对每个域名都触发一次解析，哪怕后面的域名规则
  本来就能直接判定。IP 规则后移不影响 IP 直访（域名规则全跳过），
  解析到私有 IP 的内网域名会在 geoip:private 那条命中直连。
  1 广告拦截 -> 2 阻断 UDP 443 -> 3 局域网域名直连
  -> 4 手动直连 -> 5 手动代理 -> 6 中国公共 DNS 域名直连
  -> 7 国内域名直连 -> 8 .cn 直连 -> 9 Apple/Google 中国节点直连
  -> 10 境外域名代理 -> 11 局域网 IP 直连 -> 12 中国公共 DNS IP 直连
  -> 13 国内 IP 直连（IPOnDemand：走到 IP 规则时才解析）
  -> 14 其余全部代理

  注意：不要改回 IPIfNonMatch。2026-12-09 已实测证伪：IPIfNonMatch
  配最后一条无条件兜底时第一轮就命中，geoip:cn 成死规则
  （自造未收录域名指向国内 IP 被误判代理）；除非去掉兜底规则重构，
  否则不要再回头测它。

校验（任一项失败即退出非零，CI 构建随之失败）：
  - 手动规则在 whitelist.json 里原样出现且顺序正确；
  - 直连与代理手动规则无重叠、无重复；
  - 不含 geosite:category-games@cn（@cn 不得翻代理为直连）；
  - 不含 geosite:adobe（li 的规则是 adobe 拦截，不是直连）；
  - outboundTag 只允许 proxy / direct / block（小写）。
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2RAYN = ROOT / "v2rayN"

ALLOWED_TAGS = {"proxy", "direct", "block"}
FORBIDDEN_SUBSTRINGS = ("category-games@cn", "adobe")

# 中国公共 DNS 的 IP 与域名：直连，写死在脚本里（不是手动规则，
# 是从 li 原 V4 白名单逐条抄录的固定内容）。
CN_DNS_IPS = [
    "223.5.5.5",
    "223.6.6.6",
    "2400:3200::1",
    "2400:3200:baba::1",
    "119.29.29.29",
    "1.12.12.12",
    "120.53.53.53",
    "2402:4e00::",
    "2402:4e00:1::",
    "180.76.76.76",
]
CN_DNS_DOMAINS = [
    "domain:alidns.com",
    "domain:doh.pub",
    "domain:dot.pub",
    "domain:360.cn",
    "domain:onedns.net",
]


def rule(tag, remarks, **fields):
    item = {"outboundTag": tag, "enabled": True, "remarks": remarks}
    item.update(fields)
    return item


def read_custom(path: Path) -> list[str]:
    entries: list[str] = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if not (line.startswith("domain:") or line.startswith("geosite:")):
            raise ValueError(f"{path.name}:{lineno}: 不支持的格式: {line!r}（只允许 domain: / geosite:）")
        if line in entries:
            raise ValueError(f"{path.name}:{lineno}: 重复条目: {line!r}")
        entries.append(line)
    if not entries:
        raise ValueError(f"{path.name}: 为空，至少需要一条手动规则")
    return entries


def build_whitelist(direct: list[str], proxy: list[str]) -> list[dict]:
    return [
        rule("block", "广告拦截", domain=["geosite:category-ads-all"]),
        rule("block", "阻断UDP443禁QUIC", port="443", network="udp"),
        rule("direct", "局域网域名直连", domain=["geosite:private"]),
        rule("direct", "手动直连", domain=list(direct)),
        rule("proxy", "手动代理", domain=list(proxy)),
        rule("direct", "中国公共DNS直连", domain=list(CN_DNS_DOMAINS)),
        rule("direct", "国内域名直连", domain=["geosite:cn"]),
        rule("direct", ".cn域名直连", domain=["geosite:tld-cn"]),
        rule("direct", "Apple/Google中国节点直连",
             domain=["geosite:apple-cn", "geosite:google-cn"]),
        rule("proxy", "境外域名代理",
             domain=["geosite:google", "geosite:geolocation-!cn"]),
        rule("direct", "局域网IP直连", ip=["geoip:private"]),
        rule("direct", "中国公共DNS IP直连", ip=list(CN_DNS_IPS)),
        rule("direct", "国内IP直连（IPOnDemand：走到 IP 规则时才解析）", ip=["geoip:cn"]),
        rule("proxy", "其余全部代理", port="0-65535", network="tcp,udp"),
    ]


def build_global() -> list[dict]:
    return [
        rule("block", "广告拦截", domain=["geosite:category-ads-all"]),
        rule("direct", "局域网域名直连", domain=["geosite:private"]),
        rule("direct", "局域网IP直连", ip=["geoip:private"]),
        rule("proxy", "其余全部代理", port="0-65535", network="tcp,udp"),
    ]


def build_blacklist() -> list[dict]:
    return [
        rule("proxy", "被墙域名代理", domain=["geosite:gfw", "geosite:greatfire"]),
        rule("block", "广告拦截", domain=["geosite:category-ads-all"]),
        rule("direct", "局域网域名直连", domain=["geosite:private"]),
        rule("proxy", "Telegram代理", ip=["geoip:telegram"]),
        rule("direct", "局域网IP直连", ip=["geoip:private"]),
        rule("direct", "其余全部直连", port="0-65535", network="tcp,udp"),
    ]


def verify(name: str, rules: list[dict], direct: list[str], proxy: list[str]) -> None:
    text = json.dumps(rules, ensure_ascii=False)
    for bad in FORBIDDEN_SUBSTRINGS:
        if bad in text:
            raise ValueError(f"{name}: 含禁用内容 {bad!r}")
    for i, item in enumerate(rules):
        tag = item.get("outboundTag")
        if tag not in ALLOWED_TAGS:
            raise ValueError(f"{name}[{i}]: outboundTag 非法: {tag!r}")
        for key in ("domain", "ip"):
            vals = item.get(key, [])
            if len(vals) != len(set(vals)):
                raise ValueError(f"{name}[{i}]: {key} 有重复条目")
    if name == "whitelist.json":
        manual_direct = next(
            r for r in rules if r["remarks"] == "手动直连")
        manual_proxy = next(
            r for r in rules if r["remarks"] == "手动代理")
        if manual_direct["domain"] != direct:
            raise ValueError("whitelist.json: 手动直连与 custom-direct.txt 不一致")
        if manual_proxy["domain"] != proxy:
            raise ValueError("whitelist.json: 手动代理与 custom-proxy.txt 不一致")
        order = [r["remarks"] for r in rules]
        expected = [
            "广告拦截", "阻断UDP443禁QUIC", "局域网域名直连",
            "手动直连", "手动代理", "中国公共DNS直连",
            "国内域名直连", ".cn域名直连", "Apple/Google中国节点直连",
            "境外域名代理", "局域网IP直连", "中国公共DNS IP直连",
            "国内IP直连（IPOnDemand：走到 IP 规则时才解析）",
            "其余全部代理",
        ]
        if order != expected:
            raise ValueError(f"whitelist.json: 规则顺序不对: {order}")


def dump(rules: list[dict]) -> str:
    return json.dumps(rules, ensure_ascii=False, indent=2) + "\n"


def main() -> int:
    direct = read_custom(ROOT / "custom-direct.txt")
    proxy = read_custom(ROOT / "custom-proxy.txt")
    overlap = set(direct) & set(proxy)
    if overlap:
        raise ValueError(f"手动直连与手动代理冲突: {sorted(overlap)}")

    outputs = {
        "whitelist.json": build_whitelist(direct, proxy),
        "global.json": build_global(),
        "blacklist.json": build_blacklist(),
    }
    for name, rules in outputs.items():
        verify(name, rules, direct, proxy)
        (V2RAYN / name).write_text(dump(rules), encoding="utf-8")
        print(f"{name}: {len(rules)} 条规则，手动直连 {len(direct)} 条，手动代理 {len(proxy)} 条")
    print("build_routing.py: 生成并校验通过")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as exc:
        print(f"build_routing.py: 失败: {exc}", file=sys.stderr)
        sys.exit(1)
