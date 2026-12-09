<h1 align="center">v2rayN 增强规则 · 国内外分流与 DNS 模板</h1>

<p align="center">
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml"><img alt="每日构建" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml/badge.svg"></a>
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml"><img alt="每周健康检查" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml/badge.svg"></a>
</p>

<p align="center">一个仓库同时提供 Geo 数据、sing-box 规则集与路由模板：国内域名直连，境外域名代理；未知域名走到 IP 规则时才解析，按解析出的 IP 再判一次直连或代理。Xray 与 sing-box 双内核共用同一套规则。</p>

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

路由模板当前版本 `CNv4`。

## 使用步骤

1. 按上面三个框填好地址，分别点更新；把「自动更新 Geo 文件的间隔」设为 `24`（小时）。
2. 打开「路由设置」，用「从订阅 URL 导入规则」导入路由规则集，导入后选「绕过大陆」为主规则（另有「全局代理」「仅被墙代理」可选）。
3. 路由设置顶部的「域名解析策略」：绕过大陆用 `IPOnDemand`；全局代理与仅被墙代理用 `AsIs`。
4. DNS 用简易 DNS（默认），不用启用自定义 DNS。
5. 内核用 Xray 时走 `geoip.dat` / `geosite.dat`；开 TUN 用 sing-box 时走 `.srs`，以后切到 sing-box 也不用换仓库。
6. 选好节点，打开连接开关；开 TUN 时在 v2rayN 里启用 TUN 模式。

本仓库只提供规则与模板，节点自备。

## DNS 与测漏

代理连接走了 VPS，不代表分流前的域名查询也走了 VPS：未命中域名规则的请求要靠 IP 规则判定，判定前须先解析域名；这一步若用本地 DNS，即使最后走代理，查询也已发给本地解析器。

默认用简易 DNS。简易 DNS 按当前路由规则自动生成 DNS 分流：直连规则里的域名用国内 DNS 解析，代理规则里的域名用远程 DNS 经代理查询；兜底是代理时，未知域名也走远程 DNS。

仓库里的五个 DNS 文件（`v2ray.json`、`sing_box.json`、`dns_v2ray_normal.json`、`dns_singbox_normal.json`、`tun_singbox_dns.json`）只作手动粘贴备用，需要自定义 DNS 时在 v2rayN 的 DNS 设置里手动导入；默认走简易 DNS 即可。手动模板的分流与简易 DNS 一致：国内分类（`geosite:cn`、`geosite:tld-cn`、`geosite:apple-cn`、`geosite:google-cn`）走国内 DNS（`223.5.5.5` / `119.29.29.29`，`expectIPs: geoip:cn`），境外分类（`geosite:geolocation-!cn`）走远程 DoH（`1.1.1.1` / `dns.google`，`expectIPs: geoip:!cn`），广告分类返回 `127.0.0.1`；sing-box 模板的远程 DNS 是经代理的 Cloudflare DoH，本地 DNS 是 `223.5.5.5`，兜底走远程。

### DNS 泄漏检测

启用后分别打开下面三个站测一次，Wi-Fi、蜂窝网络及更换出口后各测一次。原理：页面用没人访问过的随机子域名，客户端必须现场查询它的 IP，网站借此记下真正执行查询的 DNS 服务器。

| 网站 | 网址 |
|---|---|
| BrowserLeaks | https://browserleaks.com/dns |
| ipleak.net | https://ipleak.net |
| DNS Leak Test | https://www.dnsleaktest.com |

**通过标准**：以没有泄露到本机网络为准。三个站列出的 DNS 服务器应为远程 DNS 提供商或国内 DNS，不应出现本地运营商、路由器地址；服务器分属多个国家属正常（任播就近回答），只要没有出现你自己所在的国家。三个站结果一致，说明测试查询走了预期路径；但这只能证明测试查询，不能证明每个代理目标都由 VPS 解析。

## 规则优先级

规则先命中先执行。白名单「绕过大陆」共 14 条，域名规则在前、IP 规则在后：走到 IP 规则时才解析域名，能由域名规则判定的连接不再解析；直接访问 IP 时前面的域名规则全跳过，IP 规则照样命中。

| 优先级 | 动作 | 规则 |
|---:|---|---|
| 1 | 拦截 | `geosite:category-ads-all`（广告拦截） |
| 2 | 拦截 | UDP 443（禁 QUIC） |
| 3 | 直连 | 局域网域名 `geosite:private` |
| 4 | 直连 | 手动直连（`custom-direct.txt`，13 条：`domain:taobao.com`、`domain:linuxdo.org`、`domain:miuirom.org`、`geosite:ifast`、`domain:nxonearth.com`、`domain:bestcf.fxxk.dedyn.io`，另有 7 条交叉验证采纳域名，见下） |
| 5 | 代理 | 手动代理（`custom-proxy.txt`，6 条：`domain:skk.moe`、`domain:ip.cn`、`geosite:meta`、`geosite:binance`、`domain:chatnode.nf.video`、`domain:nn.ci`） |
| 6 | 直连 | 中国公共 DNS 域名（`domain:alidns.com`、`domain:doh.pub`、`domain:dot.pub`、`domain:360.cn`、`domain:onedns.net`，共 5 个） |
| 7 | 直连 | `geosite:cn`（国内域名直连） |
| 8 | 直连 | `geosite:tld-cn`（`.cn` 域名直连） |
| 9 | 直连 | `geosite:apple-cn`、`geosite:google-cn`（排在境外代理前面） |
| 10 | 代理 | `geosite:google`、`geosite:geolocation-!cn`（境外域名代理） |
| 11 | 直连 | 局域网 IP `geoip:private` |
| 12 | 直连 | 中国公共 DNS 的 IP（`223.5.5.5` 等 35 个，按 v2rayN 官方 V4 白名单原文） |
| 13 | 直连 | `geoip:cn`（未知域名解析后按 IP 判断） |
| 14 | 代理 | 其余全部（端口 `0-65535`） |

另两套路由：

| 规则集 | 内容 |
|---|---|
| 全局代理（4 条） | 广告拦截、局域网域名直连、局域网 IP 直连，其余全部代理 |
| 仅被墙代理（12 条） | `bittorrent` 直连、广告拦截、`api.ip.sb` 代理、`domain:googleapis.cn` 与 `domain:gstatic.com` 代理、阻断 UDP 443、局域网 IP 与局域网域名直连、境外公共 DNS 的 IP（60 个）与域名（8 个）代理、`geoip:facebook` / `geoip:fastly` / `geoip:google` / `geoip:netflix` / `geoip:telegram` / `geoip:twitter` 代理、`geosite:gfw` 与 `geosite:greatfire` 代理，其余全部直连 |

手动直连与手动代理的唯一源头是仓库里的 `custom-direct.txt` 与 `custom-proxy.txt`，只改这两个文件，提交后由 `scripts/build_routing.py` 重新生成路由文件。不要在 v2rayN 界面里改手动规则，拉取模板时会覆盖。手动规则不推翻排在它前面的规则；最终结果以客户端实际第一条命中规则为准。

`custom-direct.txt` 里的 7 条交叉验证采纳域名（逐个打开首页确认为正常国内站才收录）：`domain:chaipip.com`、`domain:lizhi.io`、`domain:longbridgehk.com`、`domain:chinaplay.store`、`domain:letitfly.me`、`domain:galaxymacau.com`、`domain:lebo.top`。

## 为什么比官方好

| 对照 | 官方做法 | 本仓库 |
|---|---|---|
| 数据来源 | v2rayN 自带规则只覆盖内置白名单 / 黑名单；Loyalsoldier 只产 `dat`，不管路由模板与 sing-box | 单仓库同时给 Geo、`srs` 与路由模板，三个地址填一次就能用 |
| 更新 | 内置规则随客户端版本走，不跟上游每日数据 | 每天同步 Loyalsoldier 上游数据，有变化才发布 |
| 未知域名 | 预设的探测方式下，未收录的国内 IP 域名在实测中走代理（`geoip:cn` 未生效） | 用 `IPOnDemand`：走到 IP 规则时才解析，按解析出的 IP 再判一次 |
| 手动规则 | 在客户端界面里改，拉取模板会被覆盖 | 只改仓库里的 `custom-direct.txt` / `custom-proxy.txt`，构建重新生成路由文件 |
| 中国公共 DNS | 官方白名单样本里有 35 个 IP，本仓库照原文收录 | 35 个 IP 直连，不用每次手动加 |
| 双内核 | Xray 与 sing-box 各用各的规则来源 | 同一套规则同时生成 `dat` 与 `.srs`，Xray 与 sing-box 一起校验 |

## 自动更新与检查

[`build.yml`](.github/workflows/build.yml) 每天**北京时间 09:07** 计划执行，支持手动触发，也在 `custom-*.txt`、`scripts/**`、`v2rayN/**` 或工作流本身推送到 main 时触发；GitHub Actions 定时任务可能延后。同一时间只跑一个构建。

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

构建检查包括：上游 dat 的 SHA256 校验；Xray 压缩包用官方 `.dgst` 文件校验；路由 JSON 由脚本重新生成，变化自动提交回 main；从路由与 DNS 文件里动态收集的全部 21 个分类（13 个 geosite：`apple-cn`、`binance`、`category-ads-all`、`cn`、`geolocation-!cn`、`gfw`、`google`、`google-cn`、`greatfire`、`ifast`、`meta`、`private`、`tld-cn`；8 个 geoip：`cn`、`facebook`、`fastly`、`google`、`netflix`、`private`、`telegram`、`twitter`）逐个核对 `.srs` 存在且魔数正确；用生成的路由 + DNS 拼最小配置跑 Xray 26.11.9 的 `xray run -test` 与 sing-box 1.14.8 的 `sing-box check`，再实际启动一次 sing-box；任一分类条目数比上一版缩水超过 20% 即失败。任一失败即不发布，仓库保留上一版。**自动检查验证的是配置与产物，不是 Windows 真机与真实网络下的端到端抓包结果。**

`manifest.json` 同时记录上游 `geoip.dat` / `geosite.dat` 的 SHA256（`source_hash`）与路由 + DNS 内容 + 工具版本的 SHA256（`build_hash`），两者都没变才跳过发布。每月另有一次 keep-alive：main 分支超过 45 天无提交就推一个空提交，防止 GitHub 在仓库 60 天无活动后停用定时任务。每周一另有健康检查（[`health.yml`](.github/workflows/health.yml)，北京时间 10:00）：全部公开地址可达、全部 v2rayN JSON 合法、最新 Release 与 release 分支的 manifest 版本一致，并用独立验证器只读线上已发布产物重新解析 dat、核对分类与哈希。

### 更新边界

- Geo 文件与 sing-box SRS 由 v2rayN 原生定时更新：把「自动更新 Geo 文件的间隔」设为 24 小时。
- **路由模板没有自动重新导入机制**：手动规则变了才需要重新导入一次。模板版本号随路由规则升版（当前 `CNv4`），否则 v2rayN 会因同版本已存在而跳过重导；导入是追加不是覆盖，导入新版后在路由设置里删掉旧版本的路由项。
- 简易 DNS 是默认；仓库里的五个 DNS 文件只是手动粘贴备份，没有第四个来源框。

### 交叉验证

每次构建还做一次上游交叉验证：v2fly、felixonmars、ACL4SSR 三张外部国内域名表对照本次下载的 `geosite:cn` / `tld-cn`，缺口与手动规则覆盖检查写进 [`crosscheck-report.md`](crosscheck-report.md)。最新一次验证缺口共 134 个（v2fly 22、felixonmars 27、ACL4SSR 85，三表重叠为 0），其中 7 个已采纳进 `custom-direct.txt`（见规则优先级一节）。缺口只报告、不自动采纳，是否收录由维护者逐条定；下载或解析失败则不发布。构建依赖的全部上游地址见 [`sources.txt`](sources.txt)，缺失即构建失败。

版本升级：Xray、sing-box、geodat2srs 的版本号写死在 [`build.yml`](.github/workflows/build.yml) 开头的三个 `env` 值，升级就是改值推送，同时改 `sources.txt` 里对应的内核包地址；CI 用新版内核重跑全部检查，通过才发布。

## 自定义分类（分支原型，未进主线）

把交叉验证的缺口域名编译进已发布的 `geosite.dat` 已有分类（直连进 `geosite:cn`、代理进 `geolocation-!cn`、广告进 `category-ads-all`，不新建分类名）的做法目前只是分支原型，不在主线发布里。原型在 Xray 与 sing-box 真机上验证通过：用官方 GeoSiteList schema 做 protobuf 合并（Route B）的结果优于从源码整体编译（Route A）。是否进主线，等维护者决定。主线目前的补集做法仍是：缺口只出报告，采纳的域名进 `custom-direct.txt` 的手动规则。

## 使用边界

本项目侧重**降低不必要的 DNS 暴露与误分流**，不宣称零泄漏或零误判：

- **未知域名**：通过代理 DoH 得到用于 `geoip:cn` 判断的 IP，不保证直连时一定重新走国内 DNS，也不保证代理时一定进行第二次 VPS DNS 查询。
- **CDN 与地理判断**：境外 DoH 取得的 IP 不一定是国内网络延迟最低的 CDN；中国 IP 不一定代表中国服务，反之亦然；以实际命中规则为准。
- **代理断开**：代理完全不可用时，未知域名可能打不开；已命中直连规则的不受影响。当前配置没有承诺所有失败都自动切换出口。
- **系统与浏览器自带 DoH**：代理节点域名的解析、客户端自带 DoH、App 自行发起的 DNS、Private Relay 等有各自路径；客户端配置不能单独约束全部行为。
- **sing-box 的条件**：模板里不再写 `domainStrategy4Singbox` 字段；sing-box 下未知域名按 IP 分流的条件是 v2rayN 全局「域名解析策略」设为 `IPOnDemand`（绕过大陆预设本身的 `domainStrategy` 已是 `IPOnDemand`）；全局设为 `AsIs` 时 sing-box 不解析域名，`geoip:cn` 判断失效。
- **未在真机上验证的部分**：v2rayN 界面导入、TUN 模式、真节点流量，这三项留待真机验证；构建时的真实核心检查不能替代它们。

如果你重视某个服务的固定出口（例如银行登录或支付），优先检查手动规则和第三方依赖域名；DNS 测试站的国家不能单独作为判断依据。

## 文件说明

| 文件 | 用途 |
|---|---|
| `v2rayN/template.json` | 路由规则集索引（绕过大陆 / 全局代理 / 仅被墙代理，版本 `CNv4`，由脚本生成） |
| `v2rayN/whitelist.json`、`global.json`、`blacklist.json` | 三套路由规则（由脚本生成，不要手改） |
| `v2rayN/v2ray.json`、`sing_box.json`、`dns_v2ray_normal.json`、`dns_singbox_normal.json`、`tun_singbox_dns.json` | DNS 模板（手动粘贴备用，默认走简易 DNS） |
| `custom-direct.txt`、`custom-proxy.txt`、`custom-block.txt` | 手动规则源头（`custom-block.txt` 目前为空） |
| `sources.txt` | 构建依赖的全部上游地址清单，缺失即构建失败 |
| `scripts/build_routing.py` | 路由与模板生成、校验脚本 |
| `scripts/verify_cores.py` | SRS 完整性 + 真实 Xray/sing-box 配置校验 |
| `scripts/build_hash.py` | 计算 build_hash（路由 + DNS 内容 + 工具版本） |
| `scripts/crosscheck_upstream.py` | 上游交叉验证与手动规则覆盖检查 |
| `scripts/check_category_counts.py` | 分类条目数实质守卫（缩水超 20% 即失败） |
| `scripts/check_anchors.py` | 锚点断言（域名 → 期望出口） |
| `scripts/verify_release.py` | 独立验证器（只读线上已发布产物） |
| `crosscheck-report.md` | 交叉验证报告（每次构建重新生成） |
| `manifest.json` | 每版构建的版本清单（Release 资产与 release 分支各一份） |
| `docs/ARCHITECTURE.md` | 架构说明：输入、融合、生成、校验、发布 |
| `.github/workflows/build.yml`、`health.yml`、`keepalive.yml` | 每日构建、每周健康检查与每月保活 |
| `LICENSE` | 许可证（本仓库自有代码与文档） |

## 常见问题

**为什么国内网站有时走代理？** 可能没有命中明确直连规则，或境外 DoH 返回了非中国 CDN IP；也可能被更早的代理规则命中。先看 v2rayN 的规则命中记录与日志。

**去广告导致 App 无法登录怎么办？** 先确认是不是广告拦截所致：把白名单第 1 条 `geosite:category-ads-all` 临时排除对照，或切到「仅被墙代理」对照。再核对 v2rayN 的 REJECT 命中日志。

**代理断开后会自动直连吗？** 不会。当前配置没有承诺所有失败都自动切换出口；代理完全不可用时，未知域名可能打不开，已命中直连规则的不受影响。

**重新导入路由模板后，为什么多了一套旧规则？** v2rayN 导入是追加不是覆盖，旧版本的路由项不会自动消失；导入新版本后，在路由设置里删掉旧版本的项。同版本已存在时 v2rayN 会直接跳过导入，改了路由要等仓库升版本号（当前 `CNv4`）再导。

**sing-box 下未知域名没有按 IP 分流？** 先看 v2rayN 全局「域名解析策略」是否设为 `IPOnDemand`（绕过大陆预设本身的 `domainStrategy` 已是 `IPOnDemand`）；全局设为 `AsIs` 时 sing-box 不解析域名，`geoip:cn` 判断失效。

**Geo / SRS 更新了，路由模板要不要重导？** 不用。Geo 与 SRS 靠 v2rayN 定时更新；只有手动规则或路由结构变了（模板版本号升了）才需要重新导入一次。

## 上游与版权

本项目保留并使用了多个社区项目的数据与工具。感谢原作者和维护者：

### 数据来源

| 来源 | 维护者 | 主页 | 许可证 | 输出分类 |
|---|---|---|---|---|
| Loyalsoldier / v2ray-rules-dat | Loyalsoldier | https://github.com/Loyalsoldier/v2ray-rules-dat | GPL-3.0 | `geoip.dat` / `geosite.dat`（每日构建的输入） |
| v2fly / domain-list-community | v2fly | https://github.com/v2fly/domain-list-community | MIT | `geosite:cn`、`geosite:tld-cn`、`geosite:geolocation-!cn` 等 |
| felixonmars / dnsmasq-china-list | felixonmars | https://github.com/felixonmars/dnsmasq-china-list | WTFPL-2.0 | `geosite:cn`、`geosite:apple-cn`、`geosite:google-cn` |
| gfwlist / gfwlist | gfwlist | https://github.com/gfwlist/gfwlist | LGPL-2.1 | `geosite:gfw` |
| EasyList / EasyListChina | EasyList | https://easylist.to | GPL-3.0 / CC BY-SA 3.0（双许可） | `geosite:category-ads-all` |
| AdGuard DNS Filter | AdGuard | https://github.com/AdguardTeam/AdguardFilters | GPL-3.0 | `geosite:category-ads-all` |
| Peter Lowe / adservers | Peter Lowe | https://pgl.yoyo.org/adservers | 未声明 | `geosite:category-ads-all` |
| Dan Pollock / hosts | Dan Pollock | https://someonewhocares.org/hosts | 未声明 | `geosite:category-ads-all` |
| crazy-max / WindowsSpyBlocker | crazy-max | https://github.com/crazy-max/WindowsSpyBlocker | MIT | `geosite:category-ads-all`（Windows 系统域名） |
| MaxMind GeoLite2 Country | MaxMind | https://www.maxmind.com | CC BY-SA 4.0 | `geoip` 各国分类，`geoip:cn` 的基础数据 |
| IPIP.net | IPIP.net | https://www.ipip.net | 未核实 | `geoip:cn` 的 IPv4 增强数据 |
| gaoyifan / china-operator-ip | gaoyifan | https://github.com/gaoyifan/china-operator-ip | MIT | `geoip:cn` 的 IPv4 / IPv6 增强数据 |

### 工具与参考

| 来源 | 维护者 | 主页 | 许可证 | 用途 |
|---|---|---|---|---|
| 2dust / v2rayN | 2dust | https://github.com/2dust/v2rayN | GPL-3.0 | 客户端、模板格式、三个来源框 |
| Loyalsoldier / domain-list-custom | Loyalsoldier | https://github.com/Loyalsoldier/domain-list-custom | MIT | `geosite.dat` 编译工具 |
| runetfreedom / geodat2srs | runetfreedom | https://github.com/runetfreedom/geodat2srs | GPL-3.0 | `dat` 转 sing-box `.srs` |
| runetfreedom / russia-v2ray-rules-dat | runetfreedom | https://github.com/runetfreedom/russia-v2ray-rules-dat | GPL-3.0 | `dat` + `srs` 单仓结构参考 |
| runetfreedom / russia-v2ray-custom-routing-list | runetfreedom | https://github.com/runetfreedom/russia-v2ray-custom-routing-list | 未核实 | 路由模板结构参考（`template.json` / `all.json` / `only_blocked.json`） |
| Chocolate4U / Iran-v2ray-rules | Chocolate4U | https://github.com/Chocolate4U/Iran-v2ray-rules | GPL-3.0 | DNS 模板指针格式参考 |
| johnan0528 / v2ray-rules-dat-1 | johnan0528 | https://github.com/johnan0528/v2ray-rules-dat-1 | GPL-3.0 | 白名单 / 黑名单 / DNS 结构参考 |

**许可范围**：本仓库作者原创的构建、校验脚本及文档依据 [MIT License](LICENSE) 发布，版权声明见该文件。上游 `geoip.dat` / `geosite.dat` 及其衍生 `.srs` 的版权与再分发条件仍以上游项目为准，不因收录于本仓库而自动变成 MIT 许可；使用或二次分发时请保留必要署名并自行核对上游许可要求。「未声明」「未核实」表示在该项目主页与 LICENSE 文件里没有找到可确认的许可证信息，不是没有许可证。
