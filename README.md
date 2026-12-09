<h1 align="center">v2rayN 增强规则 · 国内外分流与 DNS 模板</h1>

<p align="center">
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml"><img alt="每日构建" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml/badge.svg"></a>
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml"><img alt="每周健康检查" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml/badge.svg"></a>
</p>

基于 Loyalsoldier 上游数据维护的 v2rayN 规则仓库：**国内域名直连，境外域名代理；未知域名走到 IP 规则时才解析，按解析出的 IP 再判一次直连或代理。** 单仓库同时提供 Geo 数据、sing-box 规则集与路由模板，Xray 与 sing-box 双内核共用同一套规则；GitHub Actions 每天检查上游更新，真实核心检查通过才发布。

## 分流与 DNS 路径

```mermaid
flowchart TD
    A[应用请求域名] --> B{命中广告 / UDP 443?}
    B -->|是| C[REJECT]
    B -->|否| D{命中域名规则?}
    D -->|直连| E[DIRECT]
    D -->|代理| F[PROXY]
    D -->|未命中| G["走到 IP 规则时才解析域名<br/>IPOnDemand"]
    G --> H{解析出的 IP}
    H -->|中国 IP| E
    H -->|非中国 IP / 无法解析| I[PROXY 兜底]
    classDef direct fill:#e6f3ed,stroke:#4b9674,color:#173b2c
    classDef proxy fill:#e9eff9,stroke:#6487b6,color:#1d3656
    classDef reject fill:#f8eaea,stroke:#bb7777,color:#662b2b
    class E direct
    class F,I proxy
    class C reject
```

> 图中表示规则决策路径，不代表已证实未知域名在 GEOIP 判断后一定会重新进行一次国内或 VPS DNS 查询。解析、回退、连接建立和远端解析的具体行为还受 v2rayN、核心版本及代理协议影响。

## 填写地址

| 用途 | 说明 |
|---|---|
| Geo 文件来源 | Xray 的 `geoip.dat` / `geosite.dat`，从最新 Release 下载 |
| sing-box ruleset 文件来源 | sing-box 的 `.srs` 分类，从 `release` 分支下载 |
| 路由规则集来源 | 三套路由的入口 `template.json` |

Geo 文件来源：

```text
https://github.com/johnnyliat/v2ray-rules-dat-enhanced/releases/latest/download/{0}.dat
```

sing-box ruleset 文件来源：

```text
https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/release/sing-box/rule-set-{0}/{1}.srs
```

路由规则集来源：

```text
https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/main/v2rayN/template.json
```

三个地址在同一个仓库，但不是同一个 URL：v2rayN 对三项的下载格式有不同约定，Geo 用 `{0}` 占位符，sing-box 用 `{0}` 和 `{1}`，路由规则用 JSON 入口。

v2rayN 里没有“DNS 模板来源”这个框，只有上面三个来源字段；DNS 模板不是填地址生效的，见下文“为什么要改 DNS”。

### 使用

1. 打开 v2rayN「设置 → 参数设置 → v2rayN 设置」，按上面三个框填好地址，分别点更新；把「自动更新 Geo 文件的间隔」设为 24（小时）。
2. 打开「路由设置」，用「从订阅 URL 导入规则」导入路由规则集，导入后选「绕过大陆」为主规则（另有「全局代理」「仅被墙代理」可选）。
3. 路由设置顶部的「域名解析策略」：绕过大陆用 `IPOnDemand`；全局代理与仅被墙代理用 `AsIs`（模板里已这样写，导入后不用再改）。
4. DNS 用简易 DNS（默认，见下文），不用启用自定义 DNS。
5. 内核用 Xray 时走 `geoip.dat` / `geosite.dat`；开 TUN 用 sing-box 时走 `.srs`，以后切到 sing-box 也不用换仓库。
6. 选好节点，打开连接开关；开 TUN 时在 v2rayN 里启用 TUN 模式。

本仓库只提供规则与模板，节点自备。

## 版本说明

当前为 v2.1（2026-12-09），在 v2 基础上改：

- **模板版本升到 CNv2**：路由规则有改动，版本号必须跟着升，否则 v2rayN 会因同版本已存在而跳过重导。v2 的路由改了但版本号还停在 CNv1，是个错误，v2.1 纠正。以后每次改路由规则就升一版（`scripts/build_routing.py` 里的 `TEMPLATE_VERSION` 常量，生成 `template.json` 时自动写入）。
- **三个路由项补齐字段**：每项都写明 `domainStrategy`、`domainStrategy4Singbox` 与 `finalOutboundTag`（绕过大陆 `IPOnDemand` / 兜底 proxy；全局代理与仅被墙代理 `AsIs`，兜底分别为 proxy 与 direct）。
- **中国公共 DNS 的 IP 补到官方 35 个**：按 v2rayN 官方 V4 白名单原文逐字抄录，之前只有 10 个。
- **DNS 改推简易 DNS 为默认**：v2rayN 没有 DNS 模板来源框，见下文。
- **运维**：构建支持 push 触发、单构建并发控制、只保留最近 10 个 Release、每月 keep-alive（防 60 天无活动停用定时任务）；custom 改了，构建自动重新生成路由 JSON 并提交回 main，不再让构建失败拖停 Geo 更新。

v2（2026-12-09）：

- **域名规则在前、IP 规则在后**：白名单里 `geoip:private` 等 IP 规则从第 3 条移到第 11 条之后，见下文分流顺序。关于 `IPIfNonMatch` 的说明要纠正：2026-12-09 实测证伪的是“原生 Xray 配置 + 最后一条无条件兜底”这个组合（第一轮就命中，`geoip:cn` 成死规则）；但 v2rayN 导入时会把兜底规则归一化成 FinalOutboundTag，`IPIfNonMatch` 下兜底变 `ip 0.0.0.0/0`，所以在 v2rayN 生成的配置里它可能成立。切换与否等 Linux 实机看生成的配置再定，不要只凭那次实测就下结论。
- **DNS 兜底改走代理的 DoH**：Xray 兜底不再是明文 `8.8.8.8`；sing-box 的 remote 从 UDP 改为带 `Host` 与 TLS `server_name` 的 HTTPS DoH。
- **版本全部锁死**：geodat2srs 锁定 commit `368e4b324bb4b8c90da93d1b8429bd0af337dfda`，校验用 Xray 26.11.9、sing-box 1.14.8。
- **构建检查**：见下文自动更新与检查。

## 为什么要改 DNS

代理连接走了 VPS，不代表分流前的域名查询也走了 VPS：未命中域名规则的请求要靠 IP 规则判定，判定前须先解析域名；这一步若用本地 DNS，即使最后走代理，查询也已发给本地解析器。

**默认用简易 DNS，不启用自定义 DNS。** v2rayN 的简易 DNS 会按当前路由规则自动生成 DNS 分流：直连规则里的域名用国内 DNS 解析，代理规则里的域名用远程 DNS 经代理查询，兜底是代理时未知域名也走远程 DNS，国内 DNS 看不到它们。设置如下：

| 项 | 建议值 |
|---|---|
| 直连 DNS | `223.5.5.5` |
| 远程 DNS | `https://cloudflare-dns.com/dns-query` |
| Bootstrap DNS | `223.5.5.5` |
| 校验相应地区域名 IP | `geoip:cn` |
| 阻止 SVCB 和 HTTPS 查询 | 保持开启 |
| FakeIP | 关闭 |

简易 DNS 能覆盖本仓库的常规需求；下面给出的 DNS 模板是备用的手动粘贴内容，不是填地址生效的——v2rayN 里没有“DNS 模板来源”这个框，`v2ray.json` / `sing_box.json` 指针与 `dns_*.json` 只在俄罗斯、伊朗的区域预设里由程序写死地址拉取，本仓库不在预设里，所以填目录地址不会生效。需要自定义 DNS 时，在 v2rayN 的 DNS 设置里手动导入或粘贴下面模板的内容。

本仓库保留上游规则覆盖，重点调整三种路径：

| 请求 | 分流方式 | DNS 设计 |
|---|---|---|
| 命中 DIRECT 的国内域名 | 直接连接 | 使用阿里、腾讯的 DNS |
| 命中 PROXY 的境外域名 | 代理连接 | 尽量避免为分流在本地预解析；目标解析还取决于代理协议及服务端 |
| 未命中明确规则 | 走到 IP 规则时才解析，交给 `geoip:cn` 判断 | 中国 IP 直连；非中国 IP 或无法解析进入兜底代理 |

关键配置如下（以仓库文件为准）：

Xray（`v2rayN/dns_v2ray_normal.json`）：

```json
{
  "hosts": {
    "dns.alidns.com": "223.5.5.5",
    "dns.google": "8.8.8.8",
    "dns.pub": "119.29.29.29",
    "geosite:category-ads-all": "127.0.0.1"
  },
  "servers": [
    {"address": "https://1.1.1.1/dns-query", "domains": ["geosite:geolocation-!cn"], "expectIPs": ["geoip:!cn"]},
    {"address": "https://dns.google/dns-query", "domains": ["geosite:geolocation-!cn"], "expectIPs": ["geoip:!cn"]},
    {"address": "223.5.5.5", "domains": ["geosite:cn", "geosite:tld-cn", "geosite:apple-cn", "geosite:google-cn"], "expectIPs": ["geoip:cn"], "skipFallback": true},
    {"address": "119.29.29.29", "domains": ["geosite:cn", "geosite:tld-cn", "geosite:apple-cn", "geosite:google-cn"], "expectIPs": ["geoip:cn"], "skipFallback": true},
    {"address": "https://1.1.1.1/dns-query"},
    {"address": "https://dns.google/dns-query"}
  ]
}
```

sing-box 境外 DNS（`v2rayN/dns_singbox_normal.json`，`tun_singbox_dns.json` 内容相同）：

```json
{
  "type": "https",
  "tag": "remote",
  "server": "1.1.1.1",
  "server_port": 443,
  "path": "/dns-query",
  "headers": {"Host": "cloudflare-dns.com"},
  "tls": {"enabled": true, "server_name": "cloudflare-dns.com"},
  "detour": "proxy"
}
```

- **未知域名经代理 DoH 预解析**：兜底是无域名限制的 `https://1.1.1.1/dns-query` 与 `https://dns.google/dns-query`，不再用明文 `8.8.8.8`；`geoip:cn` 保留 IP 判断能力。
- **国内使用阿里与腾讯**：`223.5.5.5` 与 `119.29.29.29` 只用于 `geosite:cn`、`tld-cn`、`apple-cn`、`google-cn`，要求返回中国 IP 且不回退（`skipFallback: true`）。保留明文 UDP 是因为国内查询本来就要走国内解析商，改成国内 DoH 不能减少暴露给解析商的内容；DoH 防止普通链路明文窥探，但解析服务商仍能看到查询内容。
- **DoH 不是全链路加密**：兜底 DoH 走代理，但实际出口以客户端日志为准；不能仅凭配置文件证明每次查询都走了代理。
- **`hosts` 里的 `dns.google=8.8.8.8` 只是 DoH 的 bootstrap**：用于解析 `dns.google` 这个主机名本身，不是 DNS 兜底。
- **sing-box 用 IP 连 DoH 必须带 Host 与 TLS server_name**：`server` 写的是 `1.1.1.1`，没有 `Host: cloudflare-dns.com` 与 `tls.server_name`，TLS 校验很可能失败。
- **sing-box 的 local 不写 `detour`**：不写即为直连。实测发现 sing-box 1.14 会在启动时拒绝把 DNS 查询 detour 到空的 direct 出站（FATAL，而 `sing-box check` 对同一份配置放行），写上 `detour: direct` 反而可能启动失败；构建校验除 `check` 外还会实际启动一次 sing-box。
- **sing-box 1.14 的要求**：完整配置必须有 `route.default_domain_resolver`（或逐出站 `domain_resolver`），否则 `check` 直接失败；仓库的 DNS 片段本身不含 route 层，该字段由 v2rayN 生成完整配置时负责，构建校验的测试配置里已按此要求填写。
- **`v2ray.json` 与 `sing_box.json` 里的 `domainDNSAddress: 8.8.8.8`** 是 v2rayN 指针字段，用来解析代理节点自身的域名，不属于路由 DNS，v2 未动；改成 `1.1.1.1` 明文没有改进，该字段也不支持填 DoH，留待以后评估。
- **上面模板只在手动粘贴时用**：仓库里的五个 DNS 文件（`v2ray.json`、`sing_box.json`、`dns_v2ray_normal.json`、`dns_singbox_normal.json`、`tun_singbox_dns.json`）不通过填写地址生效；默认走简易 DNS 即可。

## 分流顺序

规则先命中先执行。白名单「绕过大陆」共 14 条：

| 优先级 | 动作 | 规则 |
|---:|---|---|
| 1 | 拦截 | `geosite:category-ads-all`（广告拦截） |
| 2 | 拦截 | UDP 443（禁 QUIC） |
| 3 | 直连 | 局域网域名 `geosite:private` |
| 4 | 直连 | 手动直连（见 `custom-direct.txt`，如 `domain:taobao.com`） |
| 5 | 代理 | 手动代理（见 `custom-proxy.txt`，如 `domain:skk.moe`） |
| 6 | 直连 | 中国公共 DNS 域名（`domain:alidns.com` 等 5 个） |
| 7 | 直连 | `geosite:cn`（国内域名直连） |
| 8 | 直连 | `geosite:tld-cn`（`.cn` 域名直连） |
| 9 | 直连 | `geosite:apple-cn`、`geosite:google-cn`（必须在境外代理之前） |
| 10 | 代理 | `geosite:google`、`geosite:geolocation-!cn`（境外域名代理） |
| 11 | 直连 | 局域网 IP `geoip:private` |
| 12 | 直连 | 中国公共 DNS 的 IP（`223.5.5.5` 等 35 个，按官方 V4 白名单原文） |
| 13 | 直连 | `geoip:cn`（未知域名解析后按 IP 判断） |
| 14 | 代理 | 其余全部（端口 `0-65535`） |

**域名规则在前、IP 规则在后的道理**：`domainStrategy` 为 `IPOnDemand`，走到 IP 规则时才解析域名。IP 规则放前面会对每个域名都触发一次解析，哪怕后面的域名规则本来就能直接判定；后移后，能由域名规则判定的连接不再解析。直接访问 IP 时前面域名规则全跳过，IP 规则照样命中；解析到私有 IP 的内网域名在第 11 条命中直连，仍正确。

另两套路由：

| 规则集 | 内容 |
|---|---|
| 全局代理 | 广告拦截、局域网直连，其余全部代理 |
| 仅被墙代理 | `geosite:gfw`、`geosite:greatfire` 与 `geoip:telegram` 走代理，广告拦截、局域网直连，其余全部直连 |

### 手动规则维护

手动直连与手动代理的唯一源头是仓库里的两个文件：

| 文件 | 内容 |
|---|---|
| `custom-direct.txt` | 手动直连 6 条：`domain:taobao.com`、`domain:linuxdo.org`、`domain:miuirom.org`、`geosite:ifast`、`domain:nxonearth.com`、`domain:bestcf.fxxk.dedyn.io` |
| `custom-proxy.txt` | 手动代理 6 条：`domain:skk.moe`、`domain:ip.cn`、`geosite:meta`、`geosite:binance`、`domain:chatnode.nf.video`、`domain:nn.ci` |

只改这两个文件，提交后由 `scripts/build_routing.py` 重新生成 `v2rayN/whitelist.json` 等路由文件，生成是确定性的；构建时若生成结果与提交文件不一致，CI 会自动提交回 main（提交信息带 `[skip ci]`，不会触发新的构建），不用手动重新生成，也不用担心一次忘记生成就拖停 Geo 更新。不要在 v2rayN 界面里改，拉取模板时会覆盖；仓库里的 custom 文件才是不会丢的源头。

**路由版本规则**：每次改路由规则，`scripts/build_routing.py` 里的 `TEMPLATE_VERSION` 就升一版（当前 `CNv2`），否则 v2rayN 会因同版本已存在而跳过重导。改手动规则后，在 v2rayN 里重新导入一次路由模板；导入是追加不是覆盖，导入后删掉旧版本（如 `CNv1-绕过大陆`）的路由项，旧项不会自动消失。

手动规则排在广告拦截、UDP 443 阻断与局域网域名之后，**不推翻排在它前面的规则**；最终结果以客户端实际第一条命中规则为准。

## 自动更新与检查

[`build.yml`](.github/workflows/build.yml) 每天 **北京时间 09:07** 计划执行，支持手动触发，也在 `custom-*.txt`、`scripts/**`、`v2rayN/**` 或工作流本身推送到 main 时触发；GitHub Actions 定时任务可能延后。同一时间只跑一个构建（`concurrency: build`，不取消进行中的）。

```mermaid
flowchart TD
    A[上游 Loyalsoldier v2ray-rules-dat] --> B[下载 dat + SHA256 校验]
    B --> C[重新生成路由 JSON]
    C --> D{上游哈希与 build_hash<br/>与上一版比对}
    D -->|都没变| E[跳过发布，保留上一版]
    D -->|有变化| F[转 sing-box SRS]
    F --> G[真实核心检查<br/>Xray run -test / sing-box check]
    G --> H[路由 JSON 有变化则自动提交回 main]
    H --> I[生成 manifest.json]
    I --> J[先推 release 分支<br/>验 manifest 一致]
    J --> K[通过才发 Release]
    K --> L[只保留最近 10 个 Release]
```

构建检查包括：上游 dat 的 SHA256 校验；Xray 压缩包用官方 `.dgst` 文件里的 `SHA2-256` 校验（sing-box 官方未提供校验文件，跳过摘要校验）；路由 JSON 由脚本重新生成，变化自动提交回 main；从路由与 DNS 文件里动态收集的全部 16 个分类（geosite 13 个、geoip 3 个）逐个核对 `.srs` 存在且魔数正确；用生成的路由 + DNS 拼最小配置跑 Xray 26.11.9 的 `xray run -test` 与 sing-box 1.14.8 的 `sing-box check`，再实际启动一次 sing-box。任一失败即不发布，仓库保留上一版。**自动检查验证的是配置与产物，不是 Windows 真机与真实网络下的端到端抓包结果。**

`manifest.json` 同时记录两类哈希：`source_hash` 是上游 `geoip.dat` / `geosite.dat` 的 SHA256；`build_hash` 是路由 + DNS 文件内容与工具版本（geodat2srs 锁定 commit、Xray 与 sing-box 版本）的 SHA256，由 `scripts/build_hash.py` 计算。跳过发布的条件是两者都没变；上游没变但规则、DNS 或工具变了，仍重新构建发布。`manifest.json` 另记构建时间、仓库 commit 与 SRS 文件数（geoip 260 个、geosite 2032 个），Release 资产与 `release` 分支各放一份。

[`health.yml`](.github/workflows/health.yml) 每周一北京时间 10:00 检查全部公开地址可达、全部 JSON 合法，并比对最新 Release 与 `release` 分支的 `manifest.json`（上游哈希与 `build_hash` 都一致才算通过）。

[`keepalive.yml`](.github/workflows/keepalive.yml) 每月 1 号检查 main 分支最后一次提交时间，超过 45 天无提交就推一个空提交（`[skip ci]`，不触发构建），防止 GitHub 在仓库 60 天无活动后停用定时任务；45 天内有提交就什么都不做。

**版本升级**：Xray、sing-box、geodat2srs 的版本是写死的，不是永远不升，而是不让它们在没人注意时自己变。三个版本号只在 [`build.yml`](.github/workflows/build.yml) 开头的 `env` 里（`XRAY_VERSION`、`SINGBOX_VERSION`、`GEODAT2SRS_REF`），升级就是改这三个值、推送一次：CI 会用新版内核重跑全部真实检查（`xray run -test`、`sing-box check`、实际启动、16 个分类核对），通过才发布新 Release，不通过就保留上一版，旧版继续能用。升版前先确认 v2rayN 当前版本支持该内核版本。

## 使用边界

本项目侧重**降低不必要的 DNS 暴露与误分流**，不宣称零泄漏或零误判：

- **未知域名**：通过代理 DoH 得到用于 `geoip:cn` 判断的 IP，不保证直连时一定重新走国内 DNS，也不保证代理时一定进行第二次 VPS DNS 查询。
- **CDN 与地理判断**：境外 DoH 取得的 IP 不一定是国内网络延迟最低的 CDN；中国 IP 不一定代表中国服务，反之亦然；以实际命中规则为准。
- **代理断开**：代理完全不可用时，未知域名可能打不开；已命中直连规则的不受影响。当前配置没有承诺所有失败都自动切换出口。
- **系统与浏览器自带 DoH**：代理节点域名的解析、客户端自带 DoH、App 自行发起的 DNS、Private Relay 等有各自路径；客户端配置不能单独约束全部行为。
- **自动更新的边界**：Geo 文件与 sing-box SRS 由 v2rayN 原生定时更新；**路由模板没有自动重新导入机制**，日常更新集中在 Geo DAT 和 SRS 上，不用动路由；只有手动规则改动后，才需要重新导入一次路由模板，导入后删掉旧版本的路由项（导入是追加，旧项不会自动消失）。路由每次改动升版本号，当前 `CNv2`。客户端实际多久更新一次、以哪个版本为准，尚未在 Windows 真机上证实。
- **sing-box 要生效的条件**：模板里三个路由项都写了 `domainStrategy4Singbox`，但 v2rayN 全局「域名解析策略」也要设对（绕过大陆用 `IPOnDemand`），否则 sing-box 不解析域名，未知域名的 `geoip:cn` 判断失效。sing-box 读的是全局设置加路由项自己的值，两处都要对。
- **未在真机上验证的部分**：v2rayN 界面导入、TUN 模式、真节点流量，这三项留待真机验证；构建时的真实核心检查不能替代它们。

如果你重视某个服务的固定出口（例如银行登录或支付），优先检查手动规则和第三方依赖域名；DNS 测试站的国家不能单独作为判断依据。

## 文件说明

| 文件 | 用途 |
|---|---|
| `v2rayN/template.json` | 路由规则集索引（绕过大陆 / 全局代理 / 仅被墙代理，版本 `CNv2`，由脚本生成） |
| `v2rayN/whitelist.json`、`global.json`、`blacklist.json` | 三套路由规则（由脚本生成，不要手改） |
| `v2rayN/v2ray.json`、`sing_box.json` | DNS 模板指针（手动粘贴备用，不填地址） |
| `v2rayN/dns_v2ray_normal.json`、`dns_singbox_normal.json`、`tun_singbox_dns.json` | DNS 模板（手动粘贴备用，默认走简易 DNS） |
| `custom-direct.txt`、`custom-proxy.txt` | 手动规则源头 |
| `scripts/build_routing.py` | 路由与模板生成、校验脚本 |
| `scripts/verify_cores.py` | SRS 完整性 + 真实 Xray/sing-box 配置校验 |
| `scripts/build_hash.py` | 计算 build_hash（路由 + DNS 内容 + 工具版本） |
| `manifest.json` | 每版构建的版本清单（Release 资产与 release 分支各一份） |
| `.github/workflows/build.yml`、`health.yml`、`keepalive.yml` | 每日构建、每周健康检查与每月保活 |
| `LICENSE` | 许可证（本仓库自有代码与文档） |

**自动生成的路由 JSON 会在下次构建时被脚本覆盖。** 手动分流改 `custom-direct.txt` / `custom-proxy.txt`；其他行为修改应落在构建脚本和相应校验中。

## 常见问题

**为什么国内网站有时走代理？** 可能没有命中明确直连规则，或境外 DoH 返回了非中国 CDN IP；也可能被更早的代理规则命中。先看 v2rayN 的规则命中记录与日志。

**检测到 Cloudflare 就说明 VPS 在解析吗？** 不一定。它只说明测试请求使用了某个解析器；本项目的代理 DoH 也可能产生这样的结果。VPS 端解析需要结合代理日志或抓包确认。

**去广告导致 App 无法登录怎么办？** 先确认是不是广告拦截所致：把白名单第 1 条 `geosite:category-ads-all` 临时排除对照，或切到「仅被墙代理」对照。若仍不行，再核对 v2rayN 的 REJECT 命中日志，确认是否广告规则所致。

**代理断开后会自动直连吗？** 不应把 DNS 回退、路由策略和连接失败重试混为一谈。当前配置没有承诺所有失败都自动切换出口；代理完全不可用时，未知域名可能打不开，已命中直连规则的不受影响。

**路由模板更新后，为什么我在 v2rayN 里改的规则没了？** 路由规则集是从订阅 URL 导入的，重新导入会覆盖本地在 v2rayN 里改的那份。手动规则只改仓库里的 `custom-direct.txt` / `custom-proxy.txt`，不要在 v2rayN 界面里改。

**重新导入路由模板后，为什么多了一套旧规则？** v2rayN 导入是追加不是覆盖，旧版本（如 `CNv1-绕过大陆`）的路由项不会自动消失；导入新版本后，在路由设置里删掉旧版本的项。另外同版本已存在时 v2rayN 会直接跳过导入，改了路由必须等仓库升版本号（当前 `CNv2`）再导。

**检测里出现系统 DNS，是泄露吗？** 看是哪个域名触发的。检测站探针域名应显示服务器端的解析商；单个结果说明不了全部流量，需要结合域名与客户端日志判断。

**为什么填了 DNS 模板地址没生效？** v2rayN 里没有“DNS 模板来源”这个框，只有 Geo、sing-box ruleset、路由规则集三个来源字段；DNS 模板只在俄罗斯、伊朗的区域预设里由程序写死地址拉取。本仓库的 DNS 文件要手动在 DNS 设置里导入或粘贴；默认走简易 DNS 即可，不用填地址。

**sing-box 下未知域名没有按 IP 分流？** 先看两处：模板里的 `domainStrategy4Singbox` 是否已导入（当前模板绕过大陆为 `IPOnDemand`），再看 v2rayN 全局「域名解析策略」是否设为 `IPOnDemand`；全局设为 `AsIs` 时 sing-box 不解析域名，`geoip:cn` 判断失效。

## 上游与版权

本项目保留并使用了多个社区项目的数据与工具。感谢原作者和维护者：

- [Loyalsoldier / v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat)：Geo 数据唯一上游
- [2dust / v2rayN](https://github.com/2dust/v2rayN)：客户端与模板格式
- [runetfreedom / geodat2srs](https://github.com/runetfreedom/geodat2srs)：dat 转 sing-box SRS 工具
- [runetfreedom / russia-v2ray-rules-dat](https://github.com/runetfreedom/russia-v2ray-rules-dat) 与 [runetfreedom / russia-v2ray-custom-routing-list](https://github.com/runetfreedom/russia-v2ray-custom-routing-list)：dat + SRS 单仓与模板结构参考；本仓库把两者合为一个仓库
- [Chocolate4U / Iran-v2ray-rules](https://github.com/Chocolate4U/Iran-v2ray-rules)：DNS 模板指针格式参考
- [johnan0528 / v2ray-rules-dat-1](https://github.com/johnan0528/v2ray-rules-dat-1)：白名单 / 黑名单 / DNS 结构参考

**许可范围**：本仓库作者原创的构建、校验脚本及文档依据 [MIT License](LICENSE) 发布，版权声明见该文件。上游 `geoip.dat` / `geosite.dat` 及其衍生 `.srs` 的版权与再分发条件仍以上游项目为准，不因收录于本仓库而自动变成 MIT 许可；其版权、署名与再分发条件仍以各上游项目的实际许可为准。使用或二次分发时请保留必要署名并自行核对上游许可要求。
