<h1 align="center">v2rayN 增强规则 · 国内外分流</h1>

<p align="center">
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml"><img alt="每日构建" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml/badge.svg"></a>
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml"><img alt="每周健康检查" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml/badge.svg"></a>
</p>

<p align="center">一个仓库同时提供 Geo 数据、sing-box 规则集与路由模板：国内域名直连，境外域名代理；未知域名走到 IP 规则时才解析，按解析出的 IP 再判一次直连或代理。Xray 和 sing-box 双内核共用同一套规则。</p>

## 分流与 DNS 路径

```mermaid
flowchart LR
    A["应用请求域名"] --> B{"命中已有规则？"}
    B -->|"拦截"| C["广告 / UDP 443：拒绝连接"]
    B -->|"直连"| D["国内 DNS / 直连"]
    B -->|"代理"| E["代理连接，目标解析由代理链路处理"]
    B -->|"未命中"| F["经代理访问境外 DoH，取 IP"]
    F --> G{"GEOIP 判断"}
    G -->|"中国 IP"| D
    G -->|"其他"| E
```

## 与默认路由对比

本项目是在 v2rayN 默认路由的基础上做优化补充，不是换一套分流逻辑。下面是日常用的「绕过大陆」那套，对比的是 v2rayN 自带的默认规则。

| 方面 | v2rayN 默认 | 本仓库 |
|---|---|---|
| 广告拦截 | 没有 | 第 1 条拦截 `geosite:category-ads-all` |
| 未知域名 | 不解析、不按 IP 判，不在名单里的直接走兜底代理，不在 `geosite:cn` 里的国内域名也走代理 | 域名规则都没命中，才经代理 DoH 解析，按 IP 再判一次：中国 IP 直连，其他代理 |
| 规则顺序 | `geoip:cn` 在 `geosite:cn` 前面 | 域名规则全部在前、IP 规则在后，域名在名单里直接判，不用先解析 |
| `.cn` 域名 | 没有单独规则，靠 `geosite:cn` | `geosite:tld-cn`：所有 `.cn` 后缀直连 |
| 苹果 / 谷歌国内域名 | 没有单独规则，`google.cn` 走 `geosite:google` 去代理 | `geosite:apple-cn`、`geosite:google-cn` 排在境外代理前面，直连 |
| 境外域名 | 只有 `geosite:google` 单独走代理，其他靠兜底 | `geosite:geolocation-!cn`：全部境外域名走代理 |
| 没动的部分 | 局域网直连、中国公共 DNS、UDP 443 拦截、Google 走代理 | 原文保留，一字没改 |

默认规则见 v2rayN 官方 sample（[ServiceLib/Sample/custom_routing_white](https://github.com/2dust/v2rayN/blob/master/v2rayN/ServiceLib/Sample/custom_routing_white)）。全局代理与仅被墙代理同样加了广告拦截。

## 特点

- **三个地址填一次就能用**：Geo 文件、sing-box 规则集、路由模板都从这一个仓库拉取。
- **每天跟上游同步**：Geo 数据取自 Loyalsoldier/v2ray-rules-dat，它本身就是 MaxMind、IPIP、v2fly、felixonmars、gfwlist 等多家来源融合后的结果；上游有变化才发新版，没变化就跳过。
- **发布前先检查**：用真实的 Xray 和 sing-box 核心验配置，三套路由各验，锚点、分流、分类数量都对上才发布。
- **双内核同一份数据**：同时提供 `.dat` 和 `.srs`，Xray 与 sing-box 不用换仓库。

## 三个路由版本

三个路由版本，和官方提供的三套一样，选一套用就行。

| 预设 | 域名解析策略 | 兜底 | 条数 | 适用 |
|---|--- |:---:|:---:|---|
| 绕过大陆 | `IPOnDemand` | 代理 | 14 | 日常使用：国内直连、境外代理、未知域名按 IP 再判 |
| 全局代理 | `AsIs` | 代理 | 4 | 除广告拦截与局域网直连外，全部走代理 |
| 仅被墙代理 | `AsIs` | 直连 | 12 | 只有被墙域名与部分境外服务走代理，其余直连 |

- **绕过大陆**：日常用。相对官方加了广告拦截，域名规则提到 IP 规则前面，补了 `tld-cn` 与苹果/谷歌国内域名直连，境外域名用 `geolocation-!cn` 全代理；未知域名按 IP 再判。
- **全局代理**：想让全部流量走代理时用。相对官方加了一条广告拦截，UDP 443 不再阻断（全部走代理，QUIC 也走代理）。
- **仅被墙代理**：日常主要用国内服务、偶尔访问被墙网站时用。相对官方只加了一条广告拦截，其余一样。

## 填写地址

v2rayN「设置 → 参数设置 → v2rayN 设置」里有三个来源框，分别填下面三个地址。

Geo 文件来源：

```text
https://github.com/johnnyliat/v2ray-rules-dat-enhanced/releases/latest/download/{0}.dat
```

`{0}` 是 `geoip` 或 `geosite`，从最新 Release 下载 `geoip.dat` / `geosite.dat`。

sing-box ruleset 文件来源：

```text
https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/release/sing-box/rule-set-{0}/{1}.srs
```

`{0}` 是 `geoip` 或 `geosite`，`{1}` 是分类词干（如 `geoip-cn`、`geosite-cn`），从 `release` 分支下载。

路由规则集来源：

```text
https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/main/v2rayN/template.json
```

## 使用步骤

1. 先填地址：上面三个框分别填好，点更新；再把「自动更新 Geo 文件的间隔」设为 `24`（小时），Geo 和 sing-box 规则集就每天自己更新。
2. 再导路由：打开「路由设置」，点「一键导入规则集」，会多出三套路由：`CNv5-绕过大陆`、`CNv5-全局代理`、`CNv5-仅被墙代理`。日常选绕过大陆。
3. 检查解析策略：路由设置顶部的「域名解析策略」，选绕过大陆用 `IPOnDemand`，选另外两套用 `AsIs`。绕过大陆靠它判断未知域名，另外两套不需要解析域名。
4. DNS 不用动：默认就是简易 DNS，不用启用自定义 DNS。
5. 选好节点，打开连接开关就能用。开 TUN 时在 v2rayN 里启用 TUN 模式，用的就是仓库里的 `.srs`；以后想整个切到 sing-box，也不用换仓库。

## DNS 与测漏

代理走了 VPS，不代表查域名也走了 VPS。域名在规则里没命中，要靠 IP 再判一次，判之前得先解析；这一步要是用了本地 DNS，查询就已经发出去了。

默认用简易 DNS：v2rayN「DNS 设置」里的「DNS 基础设置」那一页，填好直连 DNS、远程 DNS、Bootstrap DNS 就行。直连的域名用国内 DNS，代理的域名用远程 DNS 经代理查。

仓库里的五个 DNS 文件是给「v2ray 自定义 DNS」「sing-box 自定义 DNS」两个标签页手动粘贴备用的，默认用不到。粘贴 sing-box 那份之前，先在界面里把出站 DNS 解析器填好，不然 sing-box 1.14 会报错。

### DNS 泄漏检测

连上代理后，三个站各测一次，换 Wi-Fi、换蜂窝网络、换出口后也各测一次：

| 网站 | 网址 |
|---|---|
| BrowserLeaks | https://browserleaks.com/dns |
| ipleak.net | https://ipleak.net |
| DNS Leak Test | https://www.dnsleaktest.com |

通过标准：三个站列出的 DNS 服务器里，不能出现本地运营商、路由器地址，也不能出现你自己所在的国家；服务器分属多个国家是正常的（任播就近回答）。三个站结果一致就行。但这只能证明测试查询走了预期路径，不能证明每个代理目标都由 VPS 解析。

## 规则优先级

规则从上到下，先命中先执行。白名单「绕过大陆」共 14 条，域名规则在前、IP 规则在后：域名在名单里就直接判，不用解析；只有不在名单里的域名，才走到 IP 规则去解析、按 IP 再判。直接访问 IP 时前面的域名规则全跳过，IP 规则照样命中。

1. 拦截 `geosite:category-ads-all`（广告）
2. 拦截 UDP 443（禁 QUIC）
3. 直连局域网域名 `geosite:private`
4. 直连中国公共 DNS 域名（`alidns.com`、`doh.pub`、`dot.pub`、`360.cn`、`onedns.net`，共 5 个）
5. 直连 `geosite:cn`（国内域名）
6. 直连 `geosite:tld-cn`（`.cn` 域名）
7. 直连 `geosite:apple-cn`、`geosite:google-cn`（排在境外代理前面）
8. 代理 `geosite:google`、`geosite:geolocation-!cn`（境外域名）
9. 直连局域网 IP `geoip:private`
10. 直连中国公共 DNS 的 IP（`223.5.5.5` 等 35 个）
11. 直连 `geoip:cn`（未知域名解析后按 IP 判断）
12. 代理其余全部（端口 `0-65535`）

另有 2 条维护者手动维护的直连、代理域名，排在第 3 条（局域网域名）之后，全套共 14 条。

- **全局代理（4 条）**：广告拦截、局域网域名直连、局域网 IP 直连，其余全部代理。
- **仅被墙代理（12 条）**：bittorrent 直连、广告拦截、`api.ip.sb` 与 Google 代理、境外公共 DNS（IP 与域名）代理、geoip（facebook、fastly、google、netflix、telegram、twitter）代理、gfw 与 greatfire 代理，其余全部直连。

## 自动更新与检查

`build.yml` 每天**北京时间 09:07** 跑一次，也支持手动触发；同一时间只跑一个构建。

| 来源 | 是否自动更新 |
|---|---|
| Geo 文件 | 是，设好 24 小时间隔后 v2rayN 定时更新 |
| sing-box SRS | 是，随 Geo 一起更新 |
| 路由模板 | 否，模板版本升了要手动再点一次「一键导入规则集」 |

```mermaid
flowchart LR
    A["上游<br/>Loyalsoldier<br/>v2ray-rules-dat"] --> B["下载 dat<br/>SHA256 校验"]
    B --> C["重新生成<br/>路由 JSON"]
    C --> D{"哈希比对<br/>与上一版"}
    D -->|都没变| E["跳过发布"]
    D -->|有变化| F["转 sing-box<br/>SRS"]
    F --> G["真实核心检查<br/>Xray / sing-box"]
    G --> H["先推 release 分支<br/>验 manifest 一致"]
    H --> I["通过才发<br/>Release"]
    I --> J["只保留最近<br/>10 个 Release"]
    J --> K["Release 成功后<br/>提交路由 JSON<br/>与报告回 main"]
```

构建要过这些检查才发布：上游 dat 的 SHA256、sing-box 包的 SHA256、Xray 官方 `.dgst`、三套路由的真实核心配置检查与锚点、分类守卫；任一失败就不发布。分类守卫按实质算：丢失的域名被新版其他分类承接的不算丢，真正无人承接的超 10 条才失败；任一使用中分类条目数为 0 即失败。

`manifest.json` 记录每版的上游 dat 哈希、构建指纹、上游 Release tag；上游哈希与构建指纹都没变才跳过发布。每月一次 keep-alive（防 GitHub 停用定时任务），每周一 10:00 一次健康检查（`health.yml`），用独立验证器只读线上已发布产物重新核对。

### 更新边界

- 路由模板不会自己重新导入：版本号变了（比如 `CNv5` 升到 `CNv6`）要手动再点一次「一键导入规则集」。导入是追加不是覆盖，每点一次多一套，导入新版后删掉旧版那套。

### 交叉验证

每次构建还做一次上游交叉验证（三张外部国内域名表对照 `geosite:cn` / `tld-cn`），缺口只报告、不自动采纳，详情见 [`crosscheck-report.md`](crosscheck-report.md)。构建依赖的全部上游地址见 [`sources.txt`](sources.txt)。

想升级 Xray、sing-box、geodat2srs：改 [`build.yml`](.github/workflows/build.yml) 开头的 `env` 值和 `sources.txt` 里对应的地址，推送后 CI 会用新版重跑全部检查，通过才发布。

## 使用边界

本项目是在 v2rayN 默认路由的基础上做优化补充：分流更准、DNS 尽量不走本地、再加一层广告拦截。不宣称零泄漏或零误判：

- **未知域名**：按代理 DoH 解析出的 IP 再判，直连时不一定重新走国内 DNS 拿 IP，代理时也不一定再查一次；中国 IP 不一定代表中国服务，境外 DoH 给的 IP 也不一定是国内最快的 CDN；以实际命中规则为准。
- **代理断了**：未知域名可能打不开，已经判直连的不受影响；没有“失败自动换出口”这回事。
- **浏览器、App 自己带的 DoH**：和系统 DNS 有自己的路子，客户端配置管不住全部行为。
- **sing-box**：想让未知域名按 IP 分流，要把路由设置顶部的全局「域名解析策略」也设成 `IPOnDemand`——模板里的 `IPOnDemand` 只管 Xray，不管 sing-box；不改全局，未知国内域名在 sing-box 下会走代理。设成 `AsIs` 时 sing-box 不解析域名，`geoip:cn` 判不了。注意：全局设成 `IPOnDemand` 后，sing-box 会在路由最前面插一条全局解析，所有域名（包括已知的代理域名）都会先本地解析一次，首包会慢一点；这是 v2rayN 的做法，没法只对未知域名解析。

## 文件说明

| 文件 | 用途 |
|---|---|
| `v2rayN/template.json` | 路由规则集索引（绕过大陆 / 全局代理 / 仅被墙代理） |
| `v2rayN/whitelist.json`、`global.json`、`blacklist.json` | 三套路由规则（由脚本生成） |
| `v2rayN/v2ray.json`、`sing_box.json`、`dns_v2ray_normal.json`、`dns_singbox_normal.json`、`tun_singbox_dns.json` | DNS 模板（手动粘贴备用） |
| `custom-direct.txt`、`custom-proxy.txt`、`custom-block.txt` | 手动规则源头 |
| `sources.txt` | 构建依赖的上游地址清单 |
| `scripts/` | 生成与校验脚本 |
| `crosscheck-report.md` | 交叉验证报告（每次构建重新生成） |
| `manifest.json` | 每版构建的版本清单 |
| `docs/ARCHITECTURE.md` | 架构说明 |
| `.github/workflows/build.yml`、`health.yml`、`keepalive.yml` | 每日构建、每周健康检查、每月保活 |
| `LICENSE` | 许可证 |

另外，仓库里还有维护者自己手动维护的直连、代理、拦截域名。

## 上游与版权

| 来源 | 许可证 | 用途 |
|---|---|---|
| [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat) | GPL-3.0 | `geoip.dat` / `geosite.dat`，每日构建的输入 |
| [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community) | MIT | `geosite:cn`、`geosite:tld-cn`、`geosite:geolocation-!cn` 等 |
| [felixonmars/dnsmasq-china-list](https://github.com/felixonmars/dnsmasq-china-list) | WTFPL-2.0 | `geosite:cn`、`geosite:apple-cn`、`geosite:google-cn` |
| [gfwlist/gfwlist](https://github.com/gfwlist/gfwlist) | LGPL-2.1 | `geosite:gfw` |
| [EasyList / EasyListChina](https://easylist.to) | GPL-3.0 / CC BY-SA 3.0 | `geosite:category-ads-all` |
| [AdGuard DNS Filter](https://github.com/AdguardTeam/AdguardFilters) | GPL-3.0 | `geosite:category-ads-all` |
| [Peter Lowe / adservers](https://pgl.yoyo.org/adservers) | 未声明 | `geosite:category-ads-all` |
| [Dan Pollock / hosts](https://someonewhocares.org/hosts) | 未声明 | `geosite:category-ads-all` |
| [crazy-max / WindowsSpyBlocker](https://github.com/crazy-max/WindowsSpyBlocker) | MIT | `geosite:category-ads-all`（Windows 系统域名） |
| [MaxMind GeoLite2 Country](https://www.maxmind.com) | CC BY-SA 4.0 | `geoip` 各国分类 |
| [IPIP.net](https://www.ipip.net) | 未核实 | `geoip:cn` 的 IPv4 增强数据 |
| [gaoyifan / china-operator-ip](https://github.com/gaoyifan/china-operator-ip) | MIT | `geoip:cn` 的 IPv4 / IPv6 增强数据 |
| [2dust / v2rayN](https://github.com/2dust/v2rayN) | GPL-3.0 | 客户端、模板格式、三个来源框 |
| [Loyalsoldier / domain-list-custom](https://github.com/Loyalsoldier/domain-list-custom) | MIT | `geosite.dat` 编译工具 |
| [runetfreedom / geodat2srs](https://github.com/runetfreedom/geodat2srs) | GPL-3.0 | `dat` 转 sing-box `.srs` |
| [runetfreedom / russia-v2ray-rules-dat](https://github.com/runetfreedom/russia-v2ray-rules-dat) | GPL-3.0 | `dat` + `srs` 单仓结构参考 |
| [runetfreedom / russia-v2ray-custom-routing-list](https://github.com/runetfreedom/russia-v2ray-custom-routing-list) | 未核实 | 路由模板结构参考 |
| [Chocolate4U / Iran-v2ray-rules](https://github.com/Chocolate4U/Iran-v2ray-rules) | GPL-3.0 | DNS 模板指针格式参考 |
| [johnan0528 / v2ray-rules-dat-1](https://github.com/johnan0528/v2ray-rules-dat-1) | GPL-3.0 | 白名单 / 黑名单 / DNS 结构参考 |

本仓库作者原创的构建、校验脚本及文档依据 [MIT License](LICENSE) 发布。上游 `geoip.dat` / `geosite.dat` 及其衍生 `.srs` 的版权与再分发条件仍以上游项目为准，不因收录于本仓库而自动变成 MIT 许可；使用或二次分发时请保留必要署名并自行核对上游许可要求。「未声明」「未核实」表示在该项目主页与 LICENSE 文件里没有找到可确认的许可证信息，不是没有许可证。
