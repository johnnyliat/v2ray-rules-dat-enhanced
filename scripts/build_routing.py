#!/usr/bin/env python3
"""从 custom-direct.txt / custom-proxy.txt / custom-block.txt 生成 v2rayN 路由 JSON。

唯一源头是仓库根目录的三个 custom 文件；v2rayN/*.json 全部由
本脚本生成，禁止手改。生成是确定性的：同一份输入两次运行
输出逐字节相同。手动拦截（custom-block.txt）非空时，在三套路由里
都插在广告拦截之后、局域网规则之前；空文件时不出现该规则。

DNS 也由本脚本生成（dns_v2ray_normal.json、dns_singbox_normal.json、
tun_singbox_dns.json），手动直连/代理域名同步进 DNS 分流：手动代理
域名先走远程 DNS（排在国内规则之前，否则 ip.cn 这类在 geosite:cn
里的域名会被国内 DNS 本地解析、造成泄露），手动直连域名追加进
国内规则。TUN 与普通模式共用同一份 sing-box DNS。DNS 生成不改变
三套路由 JSON，所以不触发模板升版；改 custom 文件后 DNS 跟着变，
不用再手改 DNS 文件。

分流（白名单，首条命中即执行；域名规则在前、IP 规则在后）：
  域名在前是为了少解析：IPOnDemand 走到 IP 规则时才解析域名，
  IP 规则放前面会对每个域名都触发一次解析，哪怕后面的域名规则
  本来就能直接判定。IP 规则后移不影响 IP 直访（域名规则全跳过），
  解析到私有 IP 的内网域名会在 geoip:private 那条命中直连。
  1 广告拦截 -> 2 局域网域名直连 -> 3 手动直连
  -> 4 中国公共 DNS 域名直连 -> 5 游戏下载与国内游戏直连
  -> 6 国内域名 UDP443 直连 -> 7 境外 UDP443 拦截
  -> 8 手动代理 -> 9 Google 全部代理 -> 10 AI 全部代理
  -> 11 国外游戏代理 -> 12 国内域名直连 -> 13 .cn 直连
  -> 14 Apple 中国节点直连 -> 15 境外域名代理
  -> 16 局域网 IP 直连 -> 17 中国公共 DNS IP 直连
  -> 18 国内 IP 直连（IPOnDemand：走到 IP 规则时才解析）
  -> 19 未知 UDP443 拦截 -> 20 其余全部代理
  （手动拦截非空时插在广告拦截之后，共 21 条。）

  注意：游戏分流（2026-12-28 li 拍板）分三层——游戏下载与
  国内游戏直连（geosite:category-game-platforms-download +
  geosite:category-games-cn + geosite:category-games-!cn@cn，
  排在境外 UDP443 拦截之前，下载与国内游戏 QUIC 直连放行）、
  国外游戏代理（geosite:category-games-!cn，排在 geosite:cn
  之前）。两个关键点：①下载必须先于国外游戏代理命中，下载
  CDN 域名同时也在 category-games-!cn 里（如
  download.epicgames.com、cache*.steamcontent.com），顺序反了
  几十 GB 下载就全走代理烧流量；②category-games-!cn 里有
  37 条 @cn 条目（csgo.com.cn、bluearchive-cn.com、Steam
  中国下载节点等国外游戏的中国端点，2026-12-28 解析
  geosite.dat 核实），不先用 @cn 过滤直连，国服会被误判
  代理。DNS 同理：游戏直连分类走国内 DNS 且排在国外游戏
  远程 DNS 之前，否则下载 CDN 被远程解析到境外节点、直连
  下载反而变慢。游戏本体连服务器多为 IP 直连、不走域名，
  这套规则管商店/登录/更新/下载，管不了游戏内延迟。

  注意：UDP443 只拦要走代理的，直连的放行（2026-12-14 li 拍板）。
  旧设计是第 2 条全拒 UDP443（与 v2rayN 官方默认一致），本意是防
  境外 QUIC 走代理不可靠、逼它回落 TCP；但对国内流量是纯副作用：
  咸鱼（goofish.com）等阿里系网站大量用 QUIC，TUN 模式下 QUIC 包
  被直接丢掉，浏览器要等一轮超时才回落 TCP，首次加载明显变慢。
  2026-12-28 形式修正：原选择性拦截是带域名名单的 block 规则，
  v2rayN 翻译 sing-box 配置时把 block 域名规则生成 DNS
  NXDOMAIN 拦截、丢掉 UDP/端口条件，sing-box TUN（旧版 TUN
  保护默认开）下全部境外域名解析被杀、国内正常（li 真机日志
  实锤）。现改成国内域名 UDP443 直连放行 + 无域名名单 UDP443
  拦截，block 规则不带域名不生成 DNS 误杀。原则不变：直连
  可以走 UDP、代理不走 UDP443。已知代价：同时在 geosite:cn
  与境外分类的域名 QUIC 直连放行（TCP 仍按原判定）、未知域名
  QUIC 拦下回落 TCP。凡 block 规则带域名名单必须警惕此翻译
  行为，广告拦截的 NXDOMAIN 是预期效果、其余不得带域名。

  注意：AI 全部代理（geosite:category-ai-!cn，238 个域名：
  ChatGPT、Claude、Codex、Gemini、Grok、Perplexity、Copilot、
  Cursor 等全部境外 AI 服务）必须排在 geosite:cn 之前，理由与
  Google 相同：防上游把 AI 域名划进直连名单造成出口撕裂
  （类比 Google 字体事件）。这不是假设：kimi.ai、moonshot.ai、
  qwen.ai、qwenlm.ai、minimax.io、qoder.com 这 6 个中国 AI 公司
  的国际版域名现在就在 geosite:cn 里，靠这条翻成代理
  （2026-12-14 li 已批准：国际版走代理拿完整版，不加手动直连
  例外）。国内 AI（DeepSeek、Kimi 国内版、豆包、通义、文心等）
  不在 category-ai-!cn 里，继续直连，不受影响。

  注意：Google 代理规则必须排在 geosite:cn 之前。geosite:cn
  里本身就有 Google 域名（2026-12-11 解析 Loyalsoldier
  geosite.dat 核实：google-cn 的 112 条里 109 条同时也是
  geosite:cn 的 Full 条目，如 fonts.gstatic.com、ssl.gstatic.com、
  update.googleapis.com），只把 google-cn 从直连里拿掉不够，
  它还会命中 geosite:cn 走直连。Google 代理提前到 cn 之前，
  才能保证所有 Google 域名都走代理、出口统一（2026-12-10
  li 的 Gemini 图标字体加载失败就是这个撕裂：Gemini 页面走
  代理、fonts.gstatic.com 走直连，一次访问两个国家出口）。
  Google 在中国没有服务器、直连走 GFW 极不稳定，所以全走代理；
  Apple 中国节点（apple-cn）保留直连：苹果在中国有真实基建
  （云上贵州 GCBD），apple-cn 的条目是苹果指定的中国端点，
  直连稳定，改代理反而更慢、还可能影响区服判断。

  注意：不要改回 IPIfNonMatch。2026-12-09 两次实测都证伪了它：
  原生 Xray 配置 + 最后一条无条件兜底下，IPIfNonMatch 第一轮就命中
  兜底，geoip:cn 成死规则；Linux 版 v2rayN 7.25.6 实机 A/B 也证实，
  未收录国内 IP 域名在 IPIfNonMatch 下走代理（错）、IPOnDemand 下
  走直连（对），7.25.6 生成的配置兜底仍是 port 0-65535 普通规则，
  没有变成 ip 0.0.0.0/0（归一化是 master 才有的行为）。定案不切。

模板版本规则：v2rayN 导入路由模板时，同版本前缀已存在就直接跳过、
  导入后 Url 被清空、再导是追加不是覆盖。所以路由规则一改，版本号
  必须跟着升，否则客户端收不到改动；改手动规则后要在 v2rayN 里重新
  导入一次，并删掉旧版本（如 Pro-v3-智能分流）的路由项。
  升版是自动的，不用人手改常量：本脚本拿生成内容和磁盘上已提交
  的文件比对——template.json 的路由项内容，和三套路由 JSON 文件
  本身，两处都要比（只比路由项不够：改手动规则只改路由文件，
  路由项里只有备注与地址，内容根本不变）；两处都相同沿用已提交
  版本号，任一处不同数字自动加一（Pro-v4→Pro-v5）。
  同一份内容跑两次不会重复升版（幂等）；版本号格式保持 Pro-v+数字，
  因为 v2rayN 按版本前缀判跳过（导入后显示名 = 版本 + "-" + 备注，
  如 Pro-v5-智能分流）。TEMPLATE_VERSION 常量只是兜底：
  读不到已提交文件、或版本号格式不对时才用它。
  旧格式 CNvN 只在衔接时认一次：已提交版本是 CNv5 且内容变了，
  转成 Pro-v5 不加一（改名是格式变化、不是路由规则变化）；
  已提交版本已是 Pro-vN 格式时，内容变了才加一。

  注意：template.json 里故意不写 domainStrategy4Singbox。这个字段
  是 v2.1 按第三份复审建议加的，只核实了“字段会被 v2rayN 读取”，
  没核查 sing-box 的合法取值——这是 v2.1 的错。sing-box 的合法
  domain strategy 只有 prefer_ipv4 / prefer_ipv6 / ipv4_only /
  ipv6_only，"AsIs" 与 "IPOnDemand" 是 Xray / v2rayN 的概念，
  不是 sing-box 的值。v2rayN 的 SingboxRoutingService.cs 在全局
  DomainStrategy == IPOnDemand 时插一条 resolve 规则，其 strategy
  取当前路由项的 DomainStrategy4Singbox（非空即用）；填了 "AsIs"
  就生成 {"action": "resolve", "strategy": "AsIs"}，sing-box 直接
  FATAL（unknown domain strategy: AsIs），核心死亡、代理全断。
  删键后该字段在 v2rayN 里是 NULL，resolve 规则变回裸的
  {"action": "resolve"}，IPOnDemand 预解析照常工作——Linux 版
  v2rayN 7.25.6 实机已证实（2026-12-09 复测）。

校验（任一项失败即退出非零，CI 构建随之失败）：
  - 手动规则在 whitelist.json 里原样出现且顺序正确；
  - 直连、代理、拦截三套手动规则之间无重叠、无重复；
  - 不含 geosite:category-games@cn（@cn 不得翻代理为直连）；
  - geosite:adobe 不得进直连/代理规则（li 的规则是 adobe 拦截，
    不是直连；block 规则里的 adobe 条目本身就是拦截，放行）；
  - 手动拦截规则与 custom-block.txt 一致，空文件时不出现该规则；
  - outboundTag 只允许 proxy / direct / block（小写）。
"""

import hashlib
import json
import re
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

# 路由模板版本兜底值：只有读不到已提交的 template.json、或其
# 版本号格式不是 Pro-v+数字也不是旧格式 CN+数字时才用。正常情况
# 版本号按内容自动升版，见 resolve_template_version()。
TEMPLATE_VERSION = "Pro-v5"
VERSION_RE = re.compile(r"^Pro-v(\d+)$")
# 旧格式：2026-12-10 改名前用的 CNvN。已提交版本是旧格式时，
# 只转格式不加一（CNv5→Pro-v5）；改名是一次性衔接，之后不再出现。
OLD_VERSION_RE = re.compile(r"^CNv(\d+)$")
REPO = "johnnyliat/v2ray-rules-dat-enhanced"
TEMPLATE_ITEMS = [
    {
        "remarks": "智能分流",
        "file": "whitelist.json",
        "domainStrategy": "IPOnDemand",
        "finalOutboundTag": "proxy",
    },
    {
        "remarks": "全局代理",
        "file": "global.json",
        "domainStrategy": "AsIs",
        "finalOutboundTag": "proxy",
    },
    {
        "remarks": "仅代理被墙",
        "file": "blacklist.json",
        "domainStrategy": "AsIs",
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

# 境外公共 DNS 的 IP 与域名：黑名单里走代理，写死在脚本里（不是手动规则，
# 是从 v2rayN 官方黑名单 sample（2dust/v2rayCustomRoutingList
# custom_routing_rules_blacklist）原文逐字抄录的 60 个 IP 与 8 个域名，
# 顺序与原文一致）。
# 来源：https://raw.githubusercontent.com/2dust/v2rayCustomRoutingList/master/custom_routing_rules_blacklist
FOREIGN_DNS_IPS = [
    "1.1.1.1",
    "1.0.0.1",
    "2606:4700:4700::1111",
    "2606:4700:4700::1001",
    "1.1.1.2",
    "1.0.0.2",
    "2606:4700:4700::1112",
    "2606:4700:4700::1002",
    "1.1.1.3",
    "1.0.0.3",
    "2606:4700:4700::1113",
    "2606:4700:4700::1003",
    "8.8.8.8",
    "8.8.4.4",
    "2001:4860:4860::8888",
    "2001:4860:4860::8844",
    "94.140.14.14",
    "94.140.15.15",
    "2a10:50c0::ad1:ff",
    "2a10:50c0::ad2:ff",
    "94.140.14.15",
    "94.140.15.16",
    "2a10:50c0::bad1:ff",
    "2a10:50c0::bad2:ff",
    "94.140.14.140",
    "94.140.14.141",
    "2a10:50c0::1:ff",
    "2a10:50c0::2:ff",
    "208.67.222.222",
    "208.67.220.220",
    "2620:119:35::35",
    "2620:119:53::53",
    "208.67.222.123",
    "208.67.220.123",
    "2620:119:35::123",
    "2620:119:53::123",
    "9.9.9.9",
    "149.112.112.112",
    "2620:fe::9",
    "2620:fe::fe",
    "9.9.9.11",
    "149.112.112.11",
    "2620:fe::11",
    "2620:fe::fe:11",
    "9.9.9.10",
    "149.112.112.10",
    "2620:fe::10",
    "2620:fe::fe:10",
    "77.88.8.8",
    "77.88.8.1",
    "2a02:6b8::feed:0ff",
    "2a02:6b8:0:1::feed:0ff",
    "77.88.8.88",
    "77.88.8.2",
    "2a02:6b8::feed:bad",
    "2a02:6b8:0:1::feed:bad",
    "77.88.8.7",
    "77.88.8.3",
    "2a02:6b8::feed:a11",
    "2a02:6b8:0:1::feed:a11",
]
FOREIGN_DNS_DOMAINS = [
    "domain:cloudflare-dns.com",
    "domain:one.one.one.one",
    "domain:dns.google",
    "domain:adguard-dns.com",
    "domain:opendns.com",
    "domain:umbrella.com",
    "domain:quad9.net",
    "domain:yandex.net",
]


# Xray DNS（dns_v2ray_normal.json）的固定部分：hosts 与各条 DNS
# 服务器地址。手动规则由 build_dns_v2ray() 拼进去，文件本身
# 由本脚本生成、禁止手改。国内规则的 expectIPs 与 skipFallback
# 沿用手写版原文（国内 DNS 223.5.5.5 / 119.29.29.29，
# 解析出非中国 IP 时不回落）。
DNS_XRAY_HOSTS = {
    "dns.alidns.com": "223.5.5.5",
    "dns.google": "8.8.8.8",
    "dns.pub": "119.29.29.29",
    "geosite:category-ads-all": "127.0.0.1",
}
DNS_XRAY_REMOTE = [
    "https://1.1.1.1/dns-query",
    "https://dns.google/dns-query",
]
DNS_XRAY_DOMESTIC_ADDRS = ["223.5.5.5", "119.29.29.29"]
DNS_XRAY_DOMESTIC_GEOSITE = [
    "geosite:cn",
    "geosite:tld-cn",
    "geosite:apple-cn",
]

# sing-box DNS（dns_singbox_normal.json 与 tun_singbox_dns.json，
# 两份内容相同）的固定部分：remote（1.1.1.1 DoH，经 proxy 出站）
# 与 local（223.5.5.5 UDP）。TUN 与普通模式共用同一份 DNS
# （见 build_dns_singbox），没有针对 TUN 的特殊适配。
# 国内本地规则原有的四个 rule_set 词干。
DNS_SINGBOX_SERVERS = [
    {
        "type": "https",
        "tag": "remote",
        "server": "1.1.1.1",
        "server_port": 443,
        "path": "/dns-query",
        "headers": {"Host": "cloudflare-dns.com"},
        "tls": {"enabled": True, "server_name": "cloudflare-dns.com"},
        "detour": "proxy",
    },
    {
        "type": "udp",
        "tag": "local",
        "server": "223.5.5.5",
    },
]
DNS_SINGBOX_DOMESTIC_RULE_SETS = [
    "geosite-cn",
    "geosite-tld-cn",
    "geosite-apple-cn",
]


def rule(tag, remarks, **fields):
    item = {"outboundTag": tag, "enabled": True, "remarks": remarks}
    item.update(fields)
    return item


def read_custom(path: Path, allow_empty: bool = False) -> list[str]:
    """读 custom 文件，返回归一化后的条目。

    归一化（fail-closed）：前缀不区分大小写；domain: 的值转小写、
    去行尾点；geosite: 的分类名转小写；值为空、含空白或非法字符、
    前缀不是 domain:/geosite:、归一化后重复，都直接报错停发。
    空行与 # 注释行跳过。"""
    entries: list[str] = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"{path.name}:{lineno}: 不支持的格式: {line!r}（只允许 domain: / geosite:）")
        prefix, value = line.split(":", 1)
        prefix = prefix.strip().lower()
        value = value.strip()
        if prefix == "domain":
            value = value.lower().rstrip(".")
            if not value or any(c.isspace() for c in value) \
                    or not re.fullmatch(r"[a-z0-9]([a-z0-9.-]*[a-z0-9])?",
                                        value):
                raise ValueError(f"{path.name}:{lineno}: 非法域名: {line!r}")
            line = f"domain:{value}"
        elif prefix == "geosite":
            value = value.lower()
            if not value or any(c.isspace() for c in value) \
                    or not re.fullmatch(r"[a-z0-9_!@.-]+", value):
                raise ValueError(f"{path.name}:{lineno}: 非法分类名: {line!r}")
            line = f"geosite:{value}"
        else:
            raise ValueError(f"{path.name}:{lineno}: 不支持的格式: {line!r}（只允许 domain: / geosite:）")
        if line in entries:
            raise ValueError(f"{path.name}:{lineno}: 重复条目: {line!r}")
        entries.append(line)
    if not entries and not allow_empty:
        raise ValueError(f"{path.name}: 为空，至少需要一条手动规则")
    return entries


def build_whitelist(direct: list[str], proxy: list[str],
                    block: list[str] | None = None) -> list[dict]:
    rules = [
        # BT 直连（2026-12-28 补，与黑名单对齐）：P2P 流量不走
        # 代理，防拖垮 VPS 流量与版权投诉风险。
        rule("direct", "bittorrent直连", protocol=["bittorrent"]),
        rule("block", "广告拦截", domain=["geosite:category-ads-all"]),
    ]
    if block:
        rules.append(rule("block", "手动拦截", domain=list(block)))
    rules += [
        rule("direct", "局域网域名直连", domain=["geosite:private"]),
        rule("direct", "手动直连", domain=list(direct)),
        rule("direct", "中国公共DNS直连", domain=list(CN_DNS_DOMAINS)),
        # 游戏下载与国内游戏直连（2026-12-28 li 拍板）：下载分类
        # 必须排在国外游戏代理之前（下载域名同时也在
        # category-games-!cn 里）；@cn 是国外游戏的中国端点
        # （csgo.com.cn 等 37 条），先直连防误判代理；排在境外
        # UDP443 拦截之前，下载与国内游戏 QUIC 直连放行。
        rule("direct", "游戏下载与国内游戏直连",
             domain=["geosite:category-game-platforms-download",
                     "geosite:category-games-cn",
                     "geosite:category-games-!cn@cn"]),
        # UDP443 选择性拦截（2026-12-14 li 拍板，2026-12-28 改
        # 形式）：只拦要走代理的，直连的放行。原形式是带域名名单
        # 的 block 规则，v2rayN 翻译 sing-box 配置时把 block 域名
        # 规则生成 DNS NXDOMAIN 拦截、丢掉 UDP/端口条件，sing-box
        # TUN（旧版 TUN 保护默认开）下全部境外域名解析被杀
        # （2026-12-28 li 真机日志实锤）。改成两条：先国内域名
        # UDP443 直连放行，再无域名名单的 UDP443 拦截——block
        # 规则不带域名就不会生成 DNS 误杀。已知代价：同时在
        # geosite:cn 与境外分类的域名（如 google-cn）QUIC 直连
        # 放行、TCP 仍走代理；未知域名 QUIC 在此拦下回落 TCP。
        rule("direct", "国内域名UDP443直连", port="443", network="udp",
             domain=["geosite:cn", "geosite:tld-cn",
                     "geosite:apple-cn"]),
        # 局域网 IP 的 UDP443 在拦截前放行；只带端口条件，
        # 普通 TCP 域名不触发 IPOnDemand 提前解析。全协议
        # 局域网 IP 直连在 IP 规则段（见下）。
        rule("direct", "局域网IP UDP443直连", port="443",
             network="udp", ip=["geoip:private"]),
        rule("block", "境外UDP443拦截", port="443", network="udp"),
        rule("proxy", "手动代理", domain=list(proxy)),
        # Google 全部代理必须排在 geosite:cn 之前：geosite:cn 里
        # 本身就有 Google 域名（112 条 google-cn 里 109 条同时也是
        # cn 的 Full 条目），放 cn 后面会被 cn 截胡走直连。
        # 2026-12-10 li 的 Gemini 图标字体加载失败就是这个原因。
        rule("proxy", "Google全部代理", domain=["geosite:google"]),
        # AI 全部代理（geosite:category-ai-!cn）同样必须排在
        # geosite:cn 之前：防上游把 AI 域名划进直连名单造成出口
        # 撕裂（类比 Google 字体事件）。kimi.ai、qwen.ai 等 6 个
        # 中国 AI 国际版域名现就在 cn 里，靠这条翻代理（li 已批准）。
        # 国内 AI 不在该分类里，继续直连。见模块 docstring。
        rule("proxy", "AI全部代理", domain=["geosite:category-ai-!cn"]),
        # 国外游戏代理排在 geosite:cn 之前：hoyoverse.com 等
        # 国外游戏域名同时也在 cn 里，放 cn 后面会被截胡直连；
        # 其中国端点已由前面的 @cn 直连规则先行放行。
        rule("proxy", "国外游戏代理",
             domain=["geosite:category-games-!cn"]),
        rule("direct", "国内域名直连", domain=["geosite:cn"]),
        rule("direct", ".cn域名直连", domain=["geosite:tld-cn"]),
        # 只有 Apple 中国节点直连：google-cn 已拿掉，Google 全部
        # 走代理（见上一条）。apple-cn 保留直连，证据见模块 docstring。
        rule("direct", "Apple中国节点直连",
             domain=["geosite:apple-cn"]),
        rule("proxy", "境外域名代理",
             domain=["geosite:geolocation-!cn"]),
        rule("direct", "局域网IP直连", ip=["geoip:private"]),
        rule("direct", "中国公共DNS IP直连", ip=list(CN_DNS_IPS)),
        rule("direct", "国内IP直连（IPOnDemand：走到 IP 规则时才解析）", ip=["geoip:cn"]),
        rule("proxy", "其余全部代理", port="0-65535", network="tcp,udp"),
    ]
    return rules


def build_global(block: list[str] | None = None) -> list[dict]:
    rules = [
        rule("block", "广告拦截", domain=["geosite:category-ads-all"]),
    ]
    if block:
        rules.append(rule("block", "手动拦截", domain=list(block)))
    rules += [
        rule("direct", "局域网域名直连", domain=["geosite:private"]),
        rule("direct", "局域网IP直连", ip=["geoip:private"]),
        # 全局代理也拦 UDP443（2026-12-14 li 拍板）：代理不走
        # UDP443，QUIC 逼回 TCP 走代理更稳。局域网 QUIC 已在前面
        # 两条直连放行，不受影响。
        rule("block", "阻断UDP443禁QUIC", port="443", network="udp"),
        rule("proxy", "其余全部代理", port="0-65535", network="tcp,udp"),
    ]
    return rules


def build_blacklist(block: list[str] | None = None) -> list[dict]:
    # 顺序以 v2rayN 官方黑名单 sample 为骨架（2dust/v2rayCustomRoutingList
    # custom_routing_rules_blacklist），与原文的不同之处：
    #  - “广告拦截”是 li 的第 1 层，原文没有，保留；
    #  - “手动拦截”插在广告拦截之后、局域网规则之前（与另两套一致）；
    #  - “AI全部代理”是 2026-12-14 新增（见下）；
    #  - UDP443 由全拒改选择性拦截（2026-12-14 li 拍板，见下）。
    # Google 用 geosite:google（官方原文），google.com 走代理；
    # 不要只写 googleapis.cn/gstatic.com，那会漏掉 google.com。
    # 注意：Google 全走代理，google-cn 不再是直连分类。将来若把
    # apple-cn 的直连主张加进黑名单，必须排在 geoip:google
    # 代理之前，否则首条命中就被代理走了。
    rules = [
        rule("direct", "bittorrent直连", protocol=["bittorrent"]),
        rule("block", "广告拦截", domain=["geosite:category-ads-all"]),
    ]
    if block:
        rules.append(rule("block", "手动拦截", domain=list(block)))
    rules += [
        # UDP443 选择性拦截（2026-12-28 改形式，理由见白名单
        # 同名规则注释）：带域名名单的 block 规则会被 v2rayN
        # 翻译成 sing-box DNS NXDOMAIN 误杀境外域名。改成国内
        # 域名 UDP443 直连放行 + 无域名名单 UDP443 拦截。
        rule("direct", "局域网IP直连", ip=["geoip:private"]),
        rule("direct", "局域网域名直连", domain=["geosite:private"]),
        rule("direct", "国内域名UDP443直连", port="443", network="udp",
             domain=["geosite:cn", "geosite:tld-cn",
                     "geosite:apple-cn"]),
        rule("block", "境外UDP443拦截", port="443", network="udp"),
        rule("proxy", "api.ip.sb代理", domain=["api.ip.sb"]),
        rule("proxy", "Google全部代理", domain=["geosite:google"]),
        # AI 全部代理（2026-12-14 新增）：修 ChatGPT 资源域名缺口。
        # chatgpt.com 在 gfw 名单里走代理，但 oaistatic.com、
        # oaiusercontent.com 等静态资源域名不在 gfw 名单里，
        # 旧规则下直连，页面能开、资源加载不出来。
        # geosite:category-ai-!cn 把全部境外 AI 域名一并代理。
        rule("proxy", "AI全部代理", domain=["geosite:category-ai-!cn"]),
        rule("proxy", "境外公共DNS IP代理", ip=list(FOREIGN_DNS_IPS)),
        rule("proxy", "境外公共DNS域名代理", domain=list(FOREIGN_DNS_DOMAINS)),
        rule("proxy", "geoip IP代理", ip=[
            "geoip:facebook",
            "geoip:fastly",
            "geoip:google",
            "geoip:netflix",
            "geoip:telegram",
            "geoip:twitter",
        ]),
        rule("proxy", "被墙域名代理", domain=["geosite:gfw", "geosite:greatfire"]),
        rule("direct", "其余全部直连", port="0-65535", network="tcp,udp"),
    ]
    return rules


def build_dns_v2ray(direct: list[str], proxy: list[str],
                    block: list[str] | None = None) -> dict:
    """生成 Xray DNS（dns_v2ray_normal.json）。

    唯一源头是三个 custom 文件：手动直连/代理域名同步进 DNS
    分流，改 custom 文件后 DNS 跟着变，不用再手改 DNS 文件。
    block 不用：路由已拦，DNS 里没有拦截规则（广告靠 hosts 里
    的 geosite:category-ads-all → 127.0.0.1）。

    服务器顺序（Xray DNS 按顺序先命中先生效）：
      1 手动代理域名走远程 DNS（两条，1.1.1.1 与 dns.google）
      2 Google 与 AI 域名走远程 DNS（geosite:google 与
        geosite:category-ai-!cn 同一组远程 DoH，不加 expectIPs：
        Google 与 AI 全走代理，DNS 也必须走远程，不能让 DNS 还走
        国内而流量走代理——geosite:cn 里本身就有 Google 域名与
        kimi.ai、qwen.ai 等 AI 域名，不先 catch 住就会落到国内
        规则、用 223.5.5.5 本地解析，造成 DNS 与流量不一致）
      3 境外域名（geolocation-!cn）走远程 DNS
      4 国内域名走国内 DNS（223.5.5.5 / 119.29.29.29，
        原有三分类 + 手动直连条目原样追加）
      5 默认兜底（两条远程 DoH）
    手动代理规则必须排在国内规则前面：ip.cn 在 geosite:cn 里，
    不先 catch 住就会落到国内规则、用 223.5.5.5 本地解析，
    而路由是走代理的，造成 DNS 泄露。代理规则不加 expectIPs：
    ip.cn 解析出的是中国 IP，加了会误判回落。
    """
    servers: list[dict] = []
    # 1. 手动代理域名走远程 DNS（proxy 列表原样，含 geosite:meta
    # 与 geosite:binance；不加 expectIPs，见上）。
    for addr in DNS_XRAY_REMOTE:
        servers.append({"address": addr, "domains": list(proxy)})
    # 2. Google 与 AI 域名走远程 DNS：全走代理，DNS 也走远程。
    # 必须排在国内规则之前——geosite:cn 里有 Google 域名与
    # kimi.ai、qwen.ai 等 AI 域名，不先 catch 住就会落到国内
    # 规则、用国内 DNS 解析。
    for addr in DNS_XRAY_REMOTE:
        servers.append({"address": addr,
                        "domains": ["geosite:google",
                                    "geosite:category-ai-!cn"]})
    # 2.5 游戏下载与国内游戏走国内 DNS，必须排在国外游戏远程
    # DNS 之前：下载 CDN 域名同时也在 category-games-!cn 里，
    # 被远程解析会拿到境外 CDN 节点、直连下载反而变慢；手动
    # 直连的游戏下载域名（client-download.steampowered.com 等）
    # 同理，一并在此先行国内解析。
    for addr in DNS_XRAY_DOMESTIC_ADDRS:
        servers.append({
            "address": addr,
            "domains": ["geosite:category-game-platforms-download",
                        "geosite:category-games-cn",
                        "geosite:category-games-!cn@cn"] + list(direct),
            "expectIPs": ["geoip:cn"],
            "skipFallback": True,
        })
    # 2.6 国外游戏走远程 DNS（与路由国外游戏代理一致，排在
    # 国内规则之前防 cn 截胡）。
    for addr in DNS_XRAY_REMOTE:
        servers.append({"address": addr,
                        "domains": ["geosite:category-games-!cn"]})
    # 3. 境外域名走远程 DNS（原有）。
    for addr in DNS_XRAY_REMOTE:
        servers.append({
            "address": addr,
            "domains": ["geosite:geolocation-!cn"],
            "expectIPs": ["geoip:!cn"],
        })
    # 4. 国内域名走国内 DNS：原有三分类 + 手动直连条目原样追加。
    domestic_domains = DNS_XRAY_DOMESTIC_GEOSITE + list(direct)
    for addr in DNS_XRAY_DOMESTIC_ADDRS:
        servers.append({
            "address": addr,
            "domains": domestic_domains,
            "expectIPs": ["geoip:cn"],
            "skipFallback": True,
        })
    # 5. 默认兜底（原有）。
    for addr in DNS_XRAY_REMOTE:
        servers.append({"address": addr})
    return {"hosts": dict(DNS_XRAY_HOSTS), "servers": servers}


def build_dns_singbox(direct: list[str], proxy: list[str],
                      block: list[str] | None = None) -> dict:
    """生成 sing-box DNS（dns_singbox_normal.json 与
    tun_singbox_dns.json，两份内容相同，由同一函数生成）。

    TUN 与普通模式共用同一份 DNS 是有意的：sing_box.json 的
    tunDNS 指向 tun_singbox_dns.json，内容与 normal 相同，
    无须针对 TUN 特殊适配，不要删文件、不要另起一份。
    block 不用：路由已拦，DNS 里没有拦截规则。

    domain: 条目去前缀填裸域名（Xray 的 domain: 是后缀匹配，
    对应 sing-box 的 "domain_suffix"；sing-box 的 "domain" 是
    精确匹配、"domain_suffix" 才是后缀匹配，写错了子域名会漏判
    ——2026-12-10 审计发现旧代码把 domain: 写成 domain，
    www.ip.cn 会命中不了代理规则而落到 geosite-cn 走本地解析）；
    geosite: 条目转成 rule_set 词干（geosite:meta →
    "geosite-meta"）。"domain_suffix" 与 "rule_set" 写在同一条规则里
    是或的关系：geodat2srs 产的 SRS 都是单个默认规则、无 invert，
    按官方文档其字段会合并进外层规则、按 domain 组或逻辑匹配，
    所以 domain_suffix 列表或 rule_set 任一命中即走该条规则——
    ip.cn 只在 domain_suffix 列表里、geosite:meta 只在 rule_set 里，
    两者都能命中远程规则（已用 decompile 逐个核实七个相关 SRS
    均为单条默认规则、无 invert）。

    规则顺序：广告 → 手动代理远程 → Google 与 AI 远程 → 国内本地
    （含手动直连）→ final 远程。手动代理规则必须排在
    geosite-cn 本地规则之前，否则 ip.cn 会先命中本地规则、
    用 223.5.5.5 解析。Google 与 AI 远程规则也必须排在国内本地
    规则之前：geosite:cn 里本身就有 Google 域名与 kimi.ai、
    qwen.ai 等 AI 域名，不先 catch 住就会落到国内本地规则、
    用 223.5.5.5 解析，而路由是走代理的，造成 DNS 与流量不一致。
    """
    proxy_domains = [e[len("domain:"):] for e in proxy
                     if e.startswith("domain:")]
    proxy_rulesets = ["geosite-" + e[len("geosite:"):] for e in proxy
                      if e.startswith("geosite:")]
    direct_domains = [e[len("domain:"):] for e in direct
                      if e.startswith("domain:")]
    direct_rulesets = ["geosite-" + e[len("geosite:"):] for e in direct
                       if e.startswith("geosite:")]
    rules = [
        {
            "rule_set": ["geosite-category-ads-all"],
            "action": "predefined",
            "rcode": "NOERROR",
        },
        {
            "domain_suffix": proxy_domains,
            "rule_set": proxy_rulesets,
            "server": "remote",
        },
        {
            "rule_set": ["geosite-google", "geosite-category-ai-!cn"],
            "server": "remote",
        },
        {
            # 游戏下载与国内游戏本地解析，排在国外游戏远程之前
            # （理由同 Xray DNS）；手动直连域名一并在此先行。
            "rule_set": ["geosite-category-game-platforms-download",
                         "geosite-category-games-cn",
                         "geosite-category-games-!cn@cn"]
                        + direct_rulesets,
            "domain_suffix": direct_domains,
            "server": "local",
        },
        {
            "rule_set": ["geosite-category-games-!cn"],
            "server": "remote",
        },
        {
            # 手动直连已在游戏直连规则先行本地解析，此处不重复。
            "rule_set": DNS_SINGBOX_DOMESTIC_RULE_SETS,
            "server": "local",
        },
    ]
    return {
        "servers": [dict(s) for s in DNS_SINGBOX_SERVERS],
        "rules": rules,
        "final": "remote",
    }


def verify_dns(dns_v2ray: dict, dns_singbox: dict,
               direct: list[str], proxy: list[str]) -> None:
    """DNS 生成自检：任一不符即构建失败。

    - 生成的 DNS JSON 能解析（先序列化再解析一遍）；
    - Xray：手动代理的 domain 条目出现在国内规则之前，且不
      在国内规则的 domains 里；
    - Xray：geosite:google 与 geosite:category-ai-!cn 远程规则在
      国内规则之前，且国内规则里没有 geosite:google-cn
      （Google 与 AI 全走代理，DNS 也走远程；geosite:cn 里本身
      就有 Google 域名与 kimi.ai、qwen.ai 等 AI 域名，不先
      catch 住就会落到国内规则、用国内 DNS 解析）；
    - sing-box：手动代理规则排在 geosite-cn 本地规则之前；
    - sing-box：geosite-google 与 geosite-category-ai-!cn 远程
      规则在国内本地规则之前，且国内本地规则的 rule_set 里
      没有 geosite-google-cn；
    - 手动直连的 domain 条目出现在国内规则里（两份都要查）。
    反向验证靠它：把代理规则顺序调换或删掉，都会在这里被拦下。
    """
    # 能解析：序列化再解析，格式错了直接报错。
    try:
        dns_v2ray = json.loads(json.dumps(dns_v2ray, ensure_ascii=False))
        dns_singbox = json.loads(json.dumps(dns_singbox, ensure_ascii=False))
    except Exception as exc:  # noqa: BLE001 - 解析失败就是自检失败
        raise ValueError(f"DNS JSON 无法解析: {exc}") from exc
    proxy_domains = [e for e in proxy if e.startswith("domain:")]
    direct_domains = [e for e in direct if e.startswith("domain:")]

    servers = dns_v2ray.get("servers")
    if not isinstance(servers, list) or not servers:
        raise ValueError("dns_v2ray_normal.json: servers 为空")
    proxy_set = set(proxy_domains)
    proxy_idx = next(
        (i for i, s in enumerate(servers)
         if isinstance(s, dict) and proxy_set & set(s.get("domains", []))),
        None)
    domestic_idx = next(
        (i for i, s in enumerate(servers)
         if isinstance(s, dict) and "geosite:cn" in s.get("domains", [])),
        None)
    if proxy_idx is None:
        raise ValueError("dns_v2ray_normal.json: 手动代理规则缺失")
    if domestic_idx is None:
        raise ValueError("dns_v2ray_normal.json: 国内规则缺失")
    if proxy_idx >= domestic_idx:
        raise ValueError("dns_v2ray_normal.json: 手动代理规则不在国内规则之前")
    for s in servers[domestic_idx:]:
        if isinstance(s, dict):
            overlap = proxy_set & set(s.get("domains", []))
            if overlap:
                raise ValueError(
                    "dns_v2ray_normal.json: 国内规则含手动代理域名 "
                    f"{sorted(overlap)}")
    # Google 与 AI 远程规则必须在国内规则之前，且国内规则里不能有
    # geosite:google-cn（Google 与 AI 全走代理，DNS 也走远程）。
    for cat in ("geosite:google", "geosite:category-ai-!cn",
                "geosite:category-games-!cn"):
        cat_idx = next(
            (i for i, s in enumerate(servers)
             if isinstance(s, dict) and cat in s.get("domains", [])),
            None)
        if cat_idx is None:
            raise ValueError(f"dns_v2ray_normal.json: {cat} 远程规则缺失")
        if cat_idx >= domestic_idx:
            raise ValueError(
                f"dns_v2ray_normal.json: {cat} 远程规则不在国内规则之前")
    for s in servers[domestic_idx:]:
        if isinstance(s, dict) and "geosite:google-cn" in s.get("domains", []):
            raise ValueError(
                "dns_v2ray_normal.json: 国内规则含 geosite:google-cn")
    domestic_domains = set()
    for s in servers[domestic_idx:]:
        if isinstance(s, dict):
            domestic_domains.update(s.get("domains", []))
    missing = [e for e in direct_domains if e not in domestic_domains]
    if missing:
        raise ValueError(
            f"dns_v2ray_normal.json: 国内规则缺手动直连域名 {missing}")

    rules = dns_singbox.get("rules")
    if not isinstance(rules, list) or not rules:
        raise ValueError("dns_singbox_normal.json: rules 为空")
    proxy_domains_sb = [e[len("domain:"):] for e in proxy_domains]
    direct_domains_sb = [e[len("domain:"):] for e in direct_domains]
    proxy_rule_idx = next(
        (i for i, r in enumerate(rules)
         if isinstance(r, dict)
         and set(proxy_domains_sb) & set(r.get("domain_suffix", []))),
        None)
    domestic_rule_idx = next(
        (i for i, r in enumerate(rules)
         if isinstance(r, dict) and "geosite-cn" in r.get("rule_set", [])),
        None)
    if proxy_rule_idx is None:
        raise ValueError("dns_singbox_normal.json: 手动代理规则缺失")
    if domestic_rule_idx is None:
        raise ValueError("dns_singbox_normal.json: 国内本地规则缺失")
    if proxy_rule_idx >= domestic_rule_idx:
        raise ValueError(
            "dns_singbox_normal.json: 手动代理规则不在国内本地规则之前")
    # Google 与 AI 远程规则必须在国内本地规则之前，且国内本地
    # 规则的 rule_set 里不能有 geosite-google-cn。
    for stem in ("geosite-google", "geosite-category-ai-!cn",
                 "geosite-category-games-!cn"):
        stem_idx = next(
            (i for i, r in enumerate(rules)
             if isinstance(r, dict)
             and stem in r.get("rule_set", [])
             and r.get("server") == "remote"),
            None)
        if stem_idx is None:
            raise ValueError(f"dns_singbox_normal.json: {stem} 远程规则缺失")
        if stem_idx >= domestic_rule_idx:
            raise ValueError(
                f"dns_singbox_normal.json: {stem} 远程规则不在国内本地规则之前")
    domestic_rule = rules[domestic_rule_idx]
    if "geosite-google-cn" in domestic_rule.get("rule_set", []):
        raise ValueError(
            "dns_singbox_normal.json: 国内本地规则含 geosite-google-cn")
    local_domains = set()
    for r in rules:
        if isinstance(r, dict) and r.get("server") == "local":
            local_domains.update(r.get("domain_suffix", []))
    missing_sb = [d for d in direct_domains_sb
                  if d not in local_domains]
    if missing_sb:
        raise ValueError(
            "dns_singbox_normal.json: 国内本地规则缺手动直连域名 "
            f"{missing_sb}")


def verify(name: str, rules: list[dict], direct: list[str], proxy: list[str],
           block: list[str] | None = None) -> None:
    block = block or []
    text = json.dumps(rules, ensure_ascii=False)
    for bad in FORBIDDEN_SUBSTRINGS:
        if bad in text:
            raise ValueError(f"{name}: 含禁用内容 {bad!r}")
    # adobe 精确匹配只查 direct/proxy 规则：li 的规则是“adobe 拦截、
    # 不是直连”，禁的是 adobe 进直连/代理；block 规则里的 adobe 条目
    # 本身就是拦截，放行（否则手动拦截永远加不进 adobe）。
    for rule in rules:
        if rule.get("outboundTag") not in ("direct", "proxy"):
            continue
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
    # 手动拦截规则与 custom-block.txt 一致：非空时有且仅有一条、
    # 内容一致；空文件时三套路由里都不出现这条规则。
    block_rules = [r for r in rules if r["remarks"] == "手动拦截"]
    if block:
        if len(block_rules) != 1 or block_rules[0].get("domain") != block:
            raise ValueError(f"{name}: 手动拦截与 custom-block.txt 不一致")
        if block_rules[0].get("outboundTag") != "block":
            raise ValueError(f"{name}: 手动拦截的 outboundTag 不是 block")
        # 手动拦截必须紧跟广告拦截、排在局域网规则之前。
        remarks = [r["remarks"] for r in rules]
        if remarks.index("手动拦截") != remarks.index("广告拦截") + 1:
            raise ValueError(f"{name}: 手动拦截位置不对，应紧跟广告拦截")
    elif block_rules:
        raise ValueError(f"{name}: custom-block.txt 为空却有手动拦截规则")
    order = [r["remarks"] for r in rules]
    # block 规则带域名名单会被 v2rayN 翻译成 sing-box DNS
    # NXDOMAIN 拦截（丢 UDP/端口条件），只有广告/手动拦截
    # 是预期效果，其余 block 规则禁止带域名（2026-12-28 实锤）。
    for r in rules:
        if r.get("outboundTag") == "block" and r.get("domain") \
                and r["remarks"] not in ("广告拦截", "手动拦截"):
            raise ValueError(
                f"{name}: block 规则 {r['remarks']} 带域名名单，"
                "sing-box TUN 下会生成 DNS NXDOMAIN 误杀")
    unconditional = [r["remarks"] for r in rules
                     if r.get("outboundTag") == "block"
                     and not r.get("domain") and not r.get("ip")
                     and r.get("port") == "443"
                     and r.get("network") == "udp"]
    if len(unconditional) > 1:
        raise ValueError(
            f"{name}: 无条件 UDP443 拦截重复（死规则）: {unconditional}")
    if unconditional:
        block_idx = next(i for i, r in enumerate(rules)
                         if r["remarks"] == unconditional[0])
        udp_private_before = any(
            "geoip:private" in r.get("ip", [])
            and r.get("port") == "443" and r.get("network") == "udp"
            for r in rules[:block_idx])
        for i, r in enumerate(rules):
            if i <= block_idx:
                continue
            if "geosite:private" in r.get("domain", []):
                raise ValueError(
                    f"{name}: 局域网直连 {r['remarks']} 排在"
                    "无条件 UDP443 拦截之后，内网 QUIC 被误拦")
            if "geoip:private" in r.get("ip", []) \
                    and not udp_private_before:
                raise ValueError(
                    f"{name}: 局域网直连 {r['remarks']} 排在"
                    "无条件 UDP443 拦截之后且无 UDP443 前置放行，"
                    "内网 QUIC 被误拦")
    if block:
        order = [o for o in order if o != "手动拦截"]
    if name == "whitelist.json":
        manual_direct = next(
            r for r in rules if r["remarks"] == "手动直连")
        manual_proxy = next(
            r for r in rules if r["remarks"] == "手动代理")
        if manual_direct["domain"] != direct:
            raise ValueError("whitelist.json: 手动直连与 custom-direct.txt 不一致")
        if manual_proxy["domain"] != proxy:
            raise ValueError("whitelist.json: 手动代理与 custom-proxy.txt 不一致")
        expected = [
            "bittorrent直连", "广告拦截",
            "局域网域名直连",
            "手动直连", "中国公共DNS直连",
            "游戏下载与国内游戏直连",
            "国内域名UDP443直连", "局域网IP UDP443直连",
            "境外UDP443拦截", "手动代理", "Google全部代理", "AI全部代理",
            "国外游戏代理",
            "国内域名直连", ".cn域名直连",
            "Apple中国节点直连", "境外域名代理",
            "局域网IP直连", "中国公共DNS IP直连",
            "国内IP直连（IPOnDemand：走到 IP 规则时才解析）",
            "其余全部代理",
        ]
        if order != expected:
            raise ValueError(f"whitelist.json: 规则顺序不对: {order}")
    elif name == "global.json":
        expected = [
            "广告拦截", "局域网域名直连", "局域网IP直连",
            "阻断UDP443禁QUIC", "其余全部代理",
        ]
        if order != expected:
            raise ValueError(f"global.json: 规则顺序不对: {order}")
    elif name == "blacklist.json":
        expected = [
            "bittorrent直连", "广告拦截",
            "局域网IP直连", "局域网域名直连",
            "国内域名UDP443直连", "境外UDP443拦截",
            "api.ip.sb代理", "Google全部代理", "AI全部代理",
            "境外公共DNS IP代理", "境外公共DNS域名代理", "geoip IP代理",
            "被墙域名代理", "其余全部直连",
        ]
        if order != expected:
            raise ValueError(f"blacklist.json: 规则顺序不对: {order}")
        # 境外公共 DNS IP / 域名逐项与官方 sample 原文一致。
        dns_ip = next(r for r in rules if r["remarks"] == "境外公共DNS IP代理")
        if dns_ip.get("ip") != FOREIGN_DNS_IPS:
            raise ValueError("blacklist.json: 境外公共DNS IP 与官方 sample 不一致")
        dns_domain = next(
            r for r in rules if r["remarks"] == "境外公共DNS域名代理")
        if dns_domain.get("domain") != FOREIGN_DNS_DOMAINS:
            raise ValueError("blacklist.json: 境外公共DNS域名与官方 sample 不一致")


def content_hash(data) -> str:
    """任意 JSON 内容的哈希：规范 JSON（排序键、紧凑分隔）。"""
    blob = json.dumps(data, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def resolve_template_version(items: list, outputs: dict) -> str:
    """按内容自动决定模板版本号（见模块 docstring）。

    比对两处已提交内容：template.json 的 routingItems，和三套路由
    JSON 文件本身。注意只比 routingItems 是不够的——改手动规则
    只改 whitelist.json 等文件，routingItems 里只有备注与地址，
    内容根本不变；必须把路由文件内容也算进来，版本号才会跟着升。
    两处都相同 → 沿用已提交版本号（幂等，同一内容跑两次不重复
    升版）；任一处不同 → 数字加一（Pro-v4→Pro-v5）。读不到文件、
    格式不对 → 用 TEMPLATE_VERSION 常量兜底；某套路由文件在磁盘
    上缺失或损坏 → 按“变了”处理（宁可多升一版，不可漏升）。
    旧格式衔接：已提交版本是 CNvN（如改名前的 CNv5）时，只转成
    Pro-vN、不加一；改名是格式变化、不是路由规则变化。
    """
    committed_path = V2RAYN / "template.json"
    try:
        committed = json.loads(committed_path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 - 文件缺失或损坏都走兜底
        return TEMPLATE_VERSION
    old_version = committed.get("version")
    old_items = committed.get("routingItems")
    if not isinstance(old_version, str) or not isinstance(old_items, list):
        return TEMPLATE_VERSION
    changed = content_hash(items) != content_hash(old_items)
    for name, rules in outputs.items():
        try:
            on_disk = json.loads((V2RAYN / name).read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 - 缺失或损坏都按变了处理
            changed = True
            break
        if content_hash(rules) != content_hash(on_disk):
            changed = True
            break
    if not changed:
        return old_version
    match = VERSION_RE.match(old_version)
    if match:
        return f"Pro-v{int(match.group(1)) + 1}"
    old_match = OLD_VERSION_RE.match(old_version)
    if old_match:
        # 旧格式 CNvN 只转格式、不加一（改名是格式变化）。
        return f"Pro-v{int(old_match.group(1))}"
    return TEMPLATE_VERSION


def build_template_items() -> list:
    """生成 template.json 的 routingItems（不含版本号）。"""
    items = []
    for spec in TEMPLATE_ITEMS:
        items.append({
            "domainStrategy": spec["domainStrategy"],
            "finalOutboundTag": spec["finalOutboundTag"],
            "remarks": spec["remarks"],
            "url": ("https://raw.githubusercontent.com/"
                    f"{REPO}/main/v2rayN/{spec['file']}"),
        })
    return items


def build_template(version: str) -> dict:
    """生成 v2rayN/template.json：三套路由的入口 + 按内容定的版本号。

    domainStrategy 驼峰键名能被 v2rayN 正确解析
    （JsonUtils.PropertyNameCaseInsensitive = true）。
    全局代理与仅代理被墙用 AsIs：这两种模式不需要解析域名，
    只有智能分流用 IPOnDemand 探针。finalOutboundTag 写明兜底：
    v2rayN 导入时会把最后一条无条件兜底规则归一化成它，
    写死在这里与导入后的结果一致。

    domainStrategy4Singbox 故意不写（见模块 docstring）：sing-box
    的合法 domain strategy 只有 prefer_ipv4 / prefer_ipv6 /
    ipv4_only / ipv6_only，Xray 风格的 "AsIs" / "IPOnDemand"
    会让 v2rayN 生成的 resolve 规则带非法 strategy，导致
    sing-box 启动即 FATAL。不写该键时 v2rayN 生成裸 resolve 规则，
    全局 IPOnDemand 的预解析照常工作（Linux 7.25.6 实测证实）。
    """
    return {"routingItems": build_template_items(), "version": version}


def verify_template(template: dict, version: str) -> None:
    if template.get("version") != version:
        raise ValueError(
            f"template.json: 版本不是 {version}: {template.get('version')!r}")
    items = template.get("routingItems")
    if not isinstance(items, list) or len(items) != len(TEMPLATE_ITEMS):
        raise ValueError("template.json: routingItems 数量不对")
    for spec, item in zip(TEMPLATE_ITEMS, items):
        for key in ("domainStrategy", "finalOutboundTag", "remarks"):
            if item.get(key) != spec[key]:
                raise ValueError(
                    f"template.json: {spec['remarks']} 的 {key} 不对: {item.get(key)!r}")
        # 防回归：domainStrategy4Singbox 任一路由项非空即失败。
        # sing-box 的合法 domain strategy 只有 prefer_ipv4 /
        # prefer_ipv6 / ipv4_only / ipv6_only，Xray 风格的 "AsIs" /
        # "IPOnDemand" 会让 v2rayN 生成的 resolve 规则带非法 strategy，
        # sing-box 启动即 FATAL（2026-12-09 Linux 7.25.6 实测）。
        # 缺键或空值放行：缺键时 v2rayN 生成裸 resolve 规则，预解析
        # 照常工作，与 V4 内置项（该字段为 NULL）等同。
        d4s = item.get("domainStrategy4Singbox")
        if d4s:
            raise ValueError(
                f"template.json: {spec['remarks']} 的 domainStrategy4Singbox "
                f"非空 {d4s!r}：sing-box 不认 Xray 风格的值，见模块 docstring")
        want_url = ("https://raw.githubusercontent.com/"
                    f"{REPO}/main/v2rayN/{spec['file']}")
        if item.get("url") != want_url:
            raise ValueError(
                f"template.json: {spec['remarks']} 的 url 不对: {item.get('url')!r}")
        if item.get("domainStrategy") not in ("IPOnDemand", "IPIfNonMatch", "AsIs"):
            raise ValueError(
                f"template.json: {spec['remarks']} 的 domainStrategy 非法")
        if item.get("finalOutboundTag") not in ("proxy", "direct", "block"):
            raise ValueError(
                f"template.json: {spec['remarks']} 的 finalOutboundTag 非法")


def dump(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main() -> int:
    direct = read_custom(ROOT / "custom-direct.txt")
    proxy = read_custom(ROOT / "custom-proxy.txt")
    block = read_custom(ROOT / "custom-block.txt", allow_empty=True)
    # 直接 / 代理 / 拦截三者之间有重叠条目是矛盾，构建失败（fail-closed）。
    for a, b, label in ((direct, proxy, "手动直连与手动代理"),
                        (direct, block, "手动直连与手动拦截"),
                        (proxy, block, "手动代理与手动拦截")):
        overlap = set(a) & set(b)
        if overlap:
            raise ValueError(f"{label}冲突: {sorted(overlap)}")

    outputs = {
        "whitelist.json": build_whitelist(direct, proxy, block),
        "global.json": build_global(block),
        "blacklist.json": build_blacklist(block),
    }
    for name, rules in outputs.items():
        verify(name, rules, direct, proxy, block)
    # DNS 由本脚本生成：手动直连/代理域名同步进 DNS 分流
    # （第四份外部审计的问题 2）。DNS 生成不改变三套路由 JSON，
    # 所以不影响模板版本号（resolve_template_version 只比路由
    # 文件与 template.json）。
    dns_v2ray = build_dns_v2ray(direct, proxy, block)
    dns_singbox = build_dns_singbox(direct, proxy, block)
    verify_dns(dns_v2ray, dns_singbox, direct, proxy)
    # 先定版本号、再写文件：定版本要拿生成内容和磁盘上已提交的
    # 路由文件比对，写完再比就没了（磁盘已被新内容覆盖）。
    items = build_template_items()
    version = resolve_template_version(items, outputs)
    for name, rules in outputs.items():
        (V2RAYN / name).write_text(dump(rules), encoding="utf-8")
        print(f"{name}: {len(rules)} 条规则，手动直连 {len(direct)} 条，"
              f"手动代理 {len(proxy)} 条，手动拦截 {len(block)} 条")
    template = build_template(version)
    verify_template(template, version)
    (V2RAYN / "template.json").write_text(dump(template), encoding="utf-8")
    print(f"template.json: 版本 {version}，{len(template['routingItems'])} 个路由项")
    (V2RAYN / "dns_v2ray_normal.json").write_text(
        dump(dns_v2ray), encoding="utf-8")
    (V2RAYN / "dns_singbox_normal.json").write_text(
        dump(dns_singbox), encoding="utf-8")
    # TUN 与普通模式共用同一份 sing-box DNS：sing_box.json 的
    # tunDNS 指向 tun_singbox_dns.json，内容与 normal 相同是
    # 有意的（无须针对 TUN 特殊适配），由同一函数生成、不删文件。
    (V2RAYN / "tun_singbox_dns.json").write_text(
        dump(dns_singbox), encoding="utf-8")
    print("dns_v2ray_normal.json / dns_singbox_normal.json / "
          "tun_singbox_dns.json: 已生成（手动直连/代理域名已同步）")
    print("build_routing.py: 生成并校验通过")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as exc:
        print(f"build_routing.py: 失败: {exc}", file=sys.stderr)
        sys.exit(1)
