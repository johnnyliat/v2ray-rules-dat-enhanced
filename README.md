<h1 align="center">v2rayN 增强规则 · 国内外分流与 DNS 模板</h1>

<p align="center">
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml"><img alt="每日构建" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml/badge.svg"></a>
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml"><img alt="每周健康检查" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml/badge.svg"></a>
</p>

<p align="center">一个仓库同时提供 Geo 数据、sing-box 规则集与路由模板：国内域名直连，境外域名代理；没收录的域名走到 IP 规则时才解析，按解析出的 IP 再判一次直连或代理。Xray 和 sing-box 共用同一套规则。</p>

## 特点

- **三个地址填一次就能用**：Geo 文件、sing-box 规则集、路由模板都从这一个仓库拉取。
- **每天跟上游同步**：数据来自 Loyalsoldier/v2ray-rules-dat，上游有变化才发新版，没变化就跳过。
- **发布前先检查**：用真实的 Xray 和 sing-box 核心验配置，锚点、分流、分类数量都对上才发布。
- **双内核同一份数据**：同时提供 `.dat` 和 `.srs`，Xray 与 sing-box 不用换仓库。
- **自己的规则写在仓库里**：直连、代理、拦截规则放在仓库文件里维护，不怕在客户端里改完被覆盖。

## 选择版本

| 预设 | 域名解析策略 | 兜底出口 | 规则数 | 适用 |
|---|---|---|---|---|
| 绕过大陆 | `IPOnDemand` | 代理 | 14 条 | 日常使用：国内直连、境外代理、未知域名按 IP 再判 |
| 全局代理 | `AsIs` | 代理 | 4 条 | 除广告拦截与局域网直连外，全部走代理 |
| 仅被墙代理 | `AsIs` | 直连 | 12 条 | 只有被墙域名与部分境外服务走代理，其余直连 |

## 填写地址

v2rayN「设置 → 参数设置 → v2rayN 设置」里只有下面三个来源框，没有 DNS 模板来源框。

Geo 文件来源：

```text
https://github.com/johnnyliat/v2ray-rules-dat-enhanced/releases/latest/download/{0}.dat
```

`{0}` 是 `geoip` 或 `geosite`，从最新 Release 下载。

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

1. 按上面三个框填好地址，分别点更新；把「自动更新 Geo 文件的间隔」设为 `24`（小时）。
2. 打开「路由设置」，点「一键导入规则集」，会多出三套路由：`CNv4-绕过大陆`、`CNv4-全局代理`、`CNv4-仅被墙代理`。日常选绕过大陆。
3. 路由设置顶部的「域名解析策略」：绕过大陆用 `IPOnDemand`；全局代理与仅被墙代理用 `AsIs`。
4. DNS 用简易 DNS（默认），不用启用自定义 DNS。
5. 内核用 Xray 时走 `geoip.dat` / `geosite.dat`；开 TUN 用 sing-box 时走 `.srs`，以后切到 sing-box 也不用换仓库。
6. 选好节点，打开连接开关；开 TUN 时在 v2rayN 里启用 TUN 模式。

本仓库只提供规则与模板，节点自备。

## 规则优先级

规则先命中先执行。白名单「绕过大陆」共 14 条，域名规则在前、IP 规则在后：能由域名规则判定的连接不再解析；直接访问 IP 时前面的域名规则全跳过，IP 规则照样命中。

| 优先级 | 动作 | 规则 |
|---:|---|---|
| 1 | 拦截 | `geosite:category-ads-all`（广告拦截） |
| 2 | 拦截 | UDP 443（禁 QUIC） |
| 3 | 直连 | 局域网域名 `geosite:private` |
| 4 | 直连 | 手动直连（`custom-direct.txt`，13 条） |
| 5 | 代理 | 手动代理（`custom-proxy.txt`，6 条） |
| 6 | 直连 | 中国公共 DNS 域名（`alidns.com`、`doh.pub`、`dot.pub`、`360.cn`、`onedns.net`） |
| 7 | 直连 | `geosite:cn`（国内域名） |
| 8 | 直连 | `geosite:tld-cn`（`.cn` 域名） |
| 9 | 直连 | `geosite:apple-cn`、`geosite:google-cn`（排在境外代理前面） |
| 10 | 代理 | `geosite:google`、`geosite:geolocation-!cn`（境外域名） |
| 11 | 直连 | 局域网 IP `geoip:private` |
| 12 | 直连 | 中国公共 DNS 的 IP（35 个） |
| 13 | 直连 | `geoip:cn`（未知域名解析后按 IP 判断） |
| 14 | 代理 | 其余全部（端口 `0-65535`） |

另两套路由：

| 规则集 | 内容 |
|---|---|
| 全局代理（4 条） | 广告拦截、局域网域名直连、局域网 IP 直连，其余全部代理 |
| 仅被墙代理（12 条） | `bittorrent` 直连、广告拦截、`api.ip.sb` 代理、Google 相关域名代理、阻断 UDP 443、局域网直连、境外公共 DNS 的 IP 与域名代理、`geoip:facebook` / `fastly` / `google` / `netflix` / `telegram` / `twitter` 代理、`geosite:gfw` 与 `geosite:greatfire` 代理，其余全部直连 |

## 自定义规则

改仓库根目录的三个文件，一行一条：

| 文件 | 作用 |
|---|---|
| `custom-direct.txt` | 强制直连 |
| `custom-proxy.txt` | 强制代理 |
| `custom-block.txt` | 拦截（目前为空） |

```text
domain:example.com
geosite:category-name
```

`domain:` 匹配这个域名和它的所有子域名，`geosite:` 引用 geosite 里现成的分类。提交后构建会自动重新生成三套路由，模板版本号随路由规则升版。不要在 v2rayN 界面里改手动规则，拉取模板时会覆盖。

`custom-direct.txt` 里有 7 条是逐个打开首页确认过的国内站（`chaipip.com`、`lizhi.io`、`longbridgehk.com`、`chinaplay.store`、`letitfly.me`、`galaxymacau.com`、`lebo.top`），属于维护者个人直连偏好，按自己需要增删。

## DNS 与测漏

默认用简易 DNS：它按当前路由规则自动分流，直连规则里的域名用国内 DNS 解析，代理规则里的域名用远程 DNS 经代理查询。仓库里的五个 DNS 文件（`v2ray.json`、`sing_box.json`、`dns_v2ray_normal.json`、`dns_singbox_normal.json`、`tun_singbox_dns.json`）只是手动粘贴备用，默认用不到。

### DNS 泄漏检测

连上代理后，三个站各测一次，Wi-Fi、蜂窝网络及更换出口后也各测一次：

| 网站 | 网址 |
|---|---|
| BrowserLeaks | https://browserleaks.com/dns |
| ipleak.net | https://ipleak.net |
| DNS Leak Test | https://www.dnsleaktest.com |

通过标准：三个站列出的 DNS 服务器里不应出现本地运营商或路由器地址；服务器分属多个国家属正常（任播就近回答），只要没有出现你自己所在的国家。三个站结果一致，说明测试查询走了预期路径；但这只能证明测试查询，不能证明每个代理目标都由 VPS 解析。

浏览器的“安全 DNS（DoH）”建议关掉，不然浏览器会自己查 DNS，不经过 v2rayN。

## 自动更新与检查

| 来源 | 是否自动更新 |
|---|---|
| Geo 文件 | 是，设好 24 小时间隔后 v2rayN 定时更新 |
| sing-box SRS | 是，随 Geo 一起更新 |
| 路由模板 | 否，只负责导入；模板版本升了要手动再点一次「一键导入规则集」 |

[`build.yml`](.github/workflows/build.yml) 每天**北京时间 09:07** 计划执行，也支持手动触发；同一时间只跑一个构建。流程：

```mermaid
flowchart TD
    A[上游 Loyalsoldier v2ray-rules-dat] --> B[下载 dat + SHA256 校验]
    B --> C[重新生成路由 JSON]
    C --> D{上游哈希与 build_hash<br/>与上一版比对}
    D -->|都没变| E[跳过发布，保留上一版]
    D -->|有变化| F[转 sing-box SRS]
    F --> G[真实核心检查<br/>Xray run -test / sing-box check]
    G --> H[先推 release 分支<br/>验 manifest 一致]
    H --> I[通过才发 Release]
    I --> J[只保留最近 10 个 Release]
```

构建检查包括上游 dat 的 SHA256 校验、Xray 官方 `.dgst` 校验、真实核心配置检查、路由锚点与分类数量守卫；任一检查失败即不发布。每月另有一次 keep-alive，防止 GitHub 在仓库 60 天无活动后停用定时任务；每周一另有健康检查（[`health.yml`](.github/workflows/health.yml)，北京时间 10:00），用独立验证器只读线上已发布产物重新核对。

每次构建还做一次上游交叉验证（三张外部国内域名表对照 `geosite:cn` / `tld-cn`），缺口只报告、不自动采纳，详情见 [`crosscheck-report.md`](crosscheck-report.md)。构建依赖的全部上游地址见 [`sources.txt`](sources.txt)。

## 使用边界

- **未知域名是近似判断**：按解析出的 IP 判直连或代理，CDN、DNS 出口与 IP 归属都会影响结果，个别网站用自定义规则修正。
- **代理断开不会自动直连**：已命中直连规则的不受影响，未知域名可能打不开。
- **系统与浏览器自带 DoH 有各自路径**：客户端配置不能单独约束全部行为，见 DNS 一节。
- **sing-box 的条件**：模板里不写 `domainStrategy4Singbox` 字段；sing-box 下未知域名按 IP 分流，要求 v2rayN 全局「域名解析策略」设为 `IPOnDemand`，设为 `AsIs` 时 `geoip:cn` 判断失效。
- **还没在真机上验证的部分**：v2rayN 界面导入、TUN 模式、真节点流量，留待真机验证；构建时的真实核心检查不能替代它们。

## 文件说明

| 文件 | 用途 |
|---|---|
| `v2rayN/template.json` | 路由规则集索引（绕过大陆 / 全局代理 / 仅被墙代理，由脚本生成） |
| `v2rayN/whitelist.json`、`global.json`、`blacklist.json` | 三套路由规则（由脚本生成，不要手改） |
| `v2rayN/v2ray.json`、`sing_box.json`、`dns_v2ray_normal.json`、`dns_singbox_normal.json`、`tun_singbox_dns.json` | DNS 模板（手动粘贴备用，默认走简易 DNS） |
| `custom-direct.txt`、`custom-proxy.txt`、`custom-block.txt` | 手动规则源头 |
| `sources.txt` | 构建依赖的全部上游地址清单，缺失即构建失败 |
| `scripts/` | 生成与校验脚本（路由生成、真实核心检查、锚点、分类守卫、独立验证器） |
| `crosscheck-report.md` | 交叉验证报告（每次构建重新生成） |
| `manifest.json` | 每版构建的版本清单（Release 资产与 release 分支各一份） |
| `docs/ARCHITECTURE.md` | 架构说明：输入、融合、生成、校验、发布 |
| `.github/workflows/build.yml`、`health.yml`、`keepalive.yml` | 每日构建、每周健康检查与每月保活 |
| `LICENSE` | 许可证（本仓库自有代码与文档） |

## 常见问题

**国内网站走了代理？** 可能没有命中明确直连规则，或境外 DoH 返回了非中国 CDN IP；也可能被更早的代理规则命中。先看 v2rayN 的规则命中记录与日志，确认后加进 `custom-direct.txt`。

**App 打不开、登不上？** 可能被广告规则误伤：把白名单第 1 条 `geosite:category-ads-all` 临时排除对照，或切到「仅被墙代理」对照，再核对 v2rayN 的 REJECT 命中日志。

**节点用 Hysteria2、TUIC 这类 UDP 协议，要不要关 UDP 443 拦截？** 不用。UDP 443 这条只拦浏览器和应用去网站的 QUIC，节点自己连服务器不走路由规则；想让网站走 HTTP/3 再关这条。

**代理断开后会自动直连吗？** 不会。已命中直连规则的不受影响，未知域名可能打不开。

**重新导入路由模板后，为什么多了一套旧规则？** v2rayN 导入是追加不是覆盖，「一键导入规则集」每点一次就多一套，同版本也不会跳过；导入新版后，在路由设置里删掉旧版本的项。版本号（当前 `CNv4`）是用来区分新旧的，路由变了它会跟着升版。

**sing-box 下未知域名没有按 IP 分流？** 先看 v2rayN 全局「域名解析策略」是否设为 `IPOnDemand`；全局设为 `AsIs` 时 sing-box 不解析域名，`geoip:cn` 判断失效。

**Geo / SRS 更新了，路由模板要不要重导？** 不用。只有手动规则或路由结构变了（模板版本号升了）才需要重新导入一次。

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
