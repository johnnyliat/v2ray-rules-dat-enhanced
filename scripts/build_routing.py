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

  注意：不要改回 IPIfNonMatch。2026-12-09 两次实测都证伪了它：
  原生 Xray 配置 + 最后一条无条件兜底下，IPIfNonMatch 第一轮就命中
  兜底，geoip:cn 成死规则；Linux 版 v2rayN 7.25.6 实机 A/B 也证实，
  未收录国内 IP 域名在 IPIfNonMatch 下走代理（错）、IPOnDemand 下
  走直连（对），7.25.6 生成的配置兜底仍是 port 0-65535 普通规则，
  没有变成 ip 0.0.0.0/0（归一化是 master 才有的行为）。定案不切。

模板版本规则：v2rayN 导入路由模板时，同版本前缀已存在就直接跳过、
  导入后 Url 被清空、再导是追加不是覆盖。所以 TEMPLATE_VERSION
  每次改路由规则必须升一版（当前 CNv2），否则客户端收不到改动；
  改手动规则后要在 v2rayN 里重新导入一次，并删掉旧版本
  （如 CNv1-绕过大陆）的路由项。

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
# 禁用内容分两种查法：category-games@cn 是完整分类名，子串查就够了；
# adobe 只能精确匹配——li 的规则是 adobe 拦截不是直连，禁的是
# geosite:adobe / domain:adobe 这类精确条目；子串一刀切会误杀
# domain:adobe.com 这种含 adobe 的正常域名。
FORBIDDEN_SUBSTRINGS = ("category-games@cn",)
FORBIDDEN_EXACT = {"geosite:adobe", "domain:adobe"}

# 路由模板版本：每次改路由规则必须升一版，见模块 docstring。
TEMPLATE_VERSION = "CNv2"
REPO = "johnnyliat/v2ray-rules-dat-enhanced"
TEMPLATE_ITEMS = [
    {
        "remarks": "绕过大陆",
        "file": "whitelist.json",
        "domainStrategy": "IPOnDemand",
        "domainStrategy4Singbox": "IPOnDemand",
        "finalOutboundTag": "proxy",
    },
    {
        "remarks": "全局代理",
        "file": "global.json",
        "domainStrategy": "AsIs",
        "domainStrategy4Singbox": "AsIs",
        "finalOutboundTag": "proxy",
    },
    {
        "remarks": "仅被墙代理",
        "file": "blacklist.json",
        "domainStrategy": "AsIs",
        "domainStrategy4Singbox": "AsIs",
        "finalOutboundTag": "direct",
    },
]

# 中国公共 DNS 的 IP 与域名：直连，写死在脚本里（不是手动规则，
# 是从 v2rayN 官方 V4 白名单 sample（2dust/v2rayN
# v2rayN/ServiceLib/Sample/custom_routing_white）原文逐字抄录的
# 35 个 IP，顺序与原文一致；域名 5 个同源）。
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
    "2400:da00::6666",
    "114.114.114.114",
    "114.114.115.115",
    "114.114.114.119",
    "114.114.115.119",
    "114.114.114.110",
    "114.114.115.110",
    "180.184.1.1",
    "180.184.2.2",
    "101.226.4.6",
    "218.30.118.6",
    "123.125.81.6",
    "140.207.198.6",
    "1.2.4.8",
    "210.2.4.8",
    "52.80.66.66",
    "117.50.22.22",
    "2400:7fc0:849e:200::4",
    "2404:c2c0:85d8:901::4",
    "117.50.10.10",
    "52.80.52.52",
    "2400:7fc0:849e:200::8",
    "2404:c2c0:85d8:901::8",
    "117.50.60.30",
    "52.80.60.30",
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
    for rule in rules:
        for key in ("domain", "ip"):
            for entry in rule.get(key, []):
                if entry in FORBIDDEN_EXACT:
                    raise ValueError(f"{name}: 含禁用条目 {entry!r}")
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


def build_template() -> dict:
    """生成 v2rayN/template.json：三套路由的入口 + 版本号。

    domainStrategy / domainStrategy4Singbox 驼峰键名能被 v2rayN
    正确解析（JsonUtils.PropertyNameCaseInsensitive = true）。
    全局代理与仅被墙代理用 AsIs：这两种模式不需要解析域名，
    只有绕过大陆用 IPOnDemand 探针。finalOutboundTag 写明兜底：
    v2rayN 导入时会把最后一条无条件兜底规则归一化成它，
    写死在这里与导入后的结果一致。
    """
    items = []
    for spec in TEMPLATE_ITEMS:
        items.append({
            "domainStrategy": spec["domainStrategy"],
            "domainStrategy4Singbox": spec["domainStrategy4Singbox"],
            "finalOutboundTag": spec["finalOutboundTag"],
            "remarks": spec["remarks"],
            "url": ("https://raw.githubusercontent.com/"
                    f"{REPO}/main/v2rayN/{spec['file']}"),
        })
    return {"routingItems": items, "version": TEMPLATE_VERSION}


def verify_template(template: dict) -> None:
    if template.get("version") != TEMPLATE_VERSION:
        raise ValueError(
            f"template.json: 版本不是 {TEMPLATE_VERSION}: {template.get('version')!r}")
    items = template.get("routingItems")
    if not isinstance(items, list) or len(items) != len(TEMPLATE_ITEMS):
        raise ValueError("template.json: routingItems 数量不对")
    for spec, item in zip(TEMPLATE_ITEMS, items):
        for key in ("domainStrategy", "domainStrategy4Singbox",
                    "finalOutboundTag", "remarks"):
            if item.get(key) != spec[key]:
                raise ValueError(
                    f"template.json: {spec['remarks']} 的 {key} 不对: {item.get(key)!r}")
        want_url = ("https://raw.githubusercontent.com/"
                    f"{REPO}/main/v2rayN/{spec['file']}")
        if item.get("url") != want_url:
            raise ValueError(
                f"template.json: {spec['remarks']} 的 url 不对: {item.get('url')!r}")
        if item.get("domainStrategy") not in ("IPOnDemand", "IPIfNonMatch", "AsIs"):
            raise ValueError(
                f"template.json: {spec['remarks']} 的 domainStrategy 非法")
        if item.get("domainStrategy4Singbox") not in (
                "IPOnDemand", "IPIfNonMatch", "AsIs"):
            raise ValueError(
                f"template.json: {spec['remarks']} 的 domainStrategy4Singbox 非法")
        if item.get("finalOutboundTag") not in ("proxy", "direct", "block"):
            raise ValueError(
                f"template.json: {spec['remarks']} 的 finalOutboundTag 非法")


def dump(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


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
    template = build_template()
    verify_template(template)
    (V2RAYN / "template.json").write_text(dump(template), encoding="utf-8")
    print(f"template.json: 版本 {TEMPLATE_VERSION}，{len(template['routingItems'])} 个路由项")
    print("build_routing.py: 生成并校验通过")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as exc:
        print(f"build_routing.py: 失败: {exc}", file=sys.stderr)
        sys.exit(1)
