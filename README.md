<h1 align="center">v2rayN 增强规则 · 国内外分流</h1>

<p align="center">
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml"><img alt="每日构建" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml/badge.svg"></a>
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml"><img alt="每周健康检查" src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml/badge.svg"></a>
</p>

<p align="center">
  填三个地址，直接接管 v2rayN 的分流规则与双内核数据。<br/>
  国内直连、境外代理、广告拦截，未知域名走代理 DoH 解析后按 IP 二次分流；Xray 与 sing-box 共用同一套规则，每天自动同步更新。
</p>

---

## 为什么用这个仓库？

v2rayN 自带的默认「绕过大陆」规则比较基础，日常用有几个痛点：没有广告拦截、`geoip` 规则排在 `geosite` 前面（用 `IPOnDemand` 时会导致域名提前解析）、缺少 `.cn` 和苹果/谷歌国内域名直连，而且默认策略下冷门国内网站很容易被误送去代理。

这个仓库在**保留 v2rayN 原版基础规则（局域网、国内公共 DNS、UDP 443 阻断）**的前提下，做了针对性增强：

| 对比项 | v2rayN 默认规则 | 本仓库（绕过大陆） |
|---|---|---|
| **广告拦截** | 无 | 第 1 条直接拦截 `geosite:category-ads-all` |
| **规则顺序** | `geoip:cn` 在 `geosite:cn` 前 | **域名规则全部在前，IP 规则在后**，命中名单直接放行，不触发多余解析 |
| **国内域名补全** | 仅靠 `geosite:cn` | 补齐 `.cn` 后缀（`tld-cn`）及 `apple-cn`、`google-cn` 直连 |
| **境外域名** | 仅 `geosite:google` 显式代理，其余靠兜底 | `geosite:geolocation-!cn` 全量显式代理 |
| **未知域名** | 不解析或直接落入兜底代理 | 域名未命中时才经**代理 DoH** 解析，按 IP 再判：`geoip:cn` 直连，其余代理 |
| **双内核支持** | 需自行折腾转换 | 同时提供 `.dat`（Xray）和 `.srs`（sing-box），开 TUN 或切内核免换源 |

> 附带提供「全局代理」与「仅被墙代理」两套预设，均已加上广告拦截。

---

## 快速上手（3 分钟配好）

打开 **v2rayN → 设置 → 参数设置 → v2rayN 设置**，把下面三个地址填进对应的来源框：

1. **Geo 文件来源**（Xray 用 `.dat`）：
   ```text
   https://github.com/johnnyliat/v2ray-rules-dat-enhanced/releases/latest/download/{0}.dat
   ```
2. **sing-box ruleset 文件来源**（sing-box / TUN 模式用 `.srs`）：
   ```text
   https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/release/sing-box/rule-set-{0}/{1}.srs
   ```
3. **路由规则集来源**：
   ```text
   https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/main/v2rayN/template.json
   ```

**接着按顺序点完这 4 步：**
1. 把「自动更新 Geo 文件的间隔」设为 `24`（小时），然后点一下检查更新，把数据拉下来。
2. 打开 **路由设置 → 一键导入规则集**，会多出三套规则（日常选 **`绕过大陆`** 即可）。
3. 检查路由页顶部的 **「域名解析策略」**：
   - Xray 用户：模板已配好 `IPOnDemand`，直接用。
   - **sing-box / TUN 用户**：请手动把全局下拉框也设为 **`IPOnDemand`**，否则未知域名不会走 IP 二次分流（注意：开启后 sing-box 会在路由最前面插入全局解析，所有域名包括已知代理域名都会先本地解析一次，首包会稍慢，这是 v2rayN 的机制限制）。
   - 切到「仅被墙代理」时，全局可以改回 `AsIs`，不用再解析。
4. 选好节点，打开代理开关，开用。

---

## 三套路由预设

| 预设名称 | 解析策略 | 兜底出口 | 规则数 | 适用场景 |
|---|---|:---:|:---:|---|
| **绕过大陆** | `IPOnDemand` | 代理 | 14 | **日常主力**：国内直连、境外代理、未知域名按 IP 再判 |
| **全局代理** | `AsIs` | 代理 | 4 | 除广告拦截与局域网外，全部走代理（含 UDP 443 / QUIC） |
| **仅被墙代理** | `AsIs` | 直连 | 12 | 仅被墙域名与主流海外服务走代理，其余全部直连 |

> **小提示**：路由模板（`template.json`）本身不会随 Geo 自动重导。以后如果模板规则有大版本升级，再点一次「一键导入规则集」并删掉旧版条目即可；日常规则数据（`.dat` / `.srs`）每天都会自动同步。

---

## 分流原理与 DNS 说明

```mermaid
flowchart LR
    A["应用发起域名请求"] --> B{"命中前置域名规则？"}
    B -->|"广告 / UDP 443"| C["直接拦截"]
    B -->|"国内 / 局域网 / 手动直连"| D["本地 DNS 解析 → 直连"]
    B -->|"境外 / 手动代理"| E["交给代理节点远端解析 → 代理"]
    B -->|"均未命中（未知域名）"| F["经代理 DoH 解析获取 IP"]
    F --> G{"GEOIP 判断"}
    G -->|"属于中国 IP"| D
    G -->|"非中国 IP"| E
```

### 关于 DNS 与防泄露
- **不用启用自定义 DNS**：保持 v2rayN 默认的「简易 DNS」即可。在「DNS 基础设置」里填好直连 DNS（如 `223.5.5.5` / `119.29.29.29`）和远程 DoH（如 `https://cloudflare-dns.com/dns-query`），直连走国内、代理和未知域名走远程 DoH（经代理出站）。
- 仓库 `v2rayN/` 目录下的几个 DNS JSON 仅为极客手动折腾「自定义 DNS」时留的备用参考，**普通用户无需理会**（如手动粘贴 sing-box 版自定义 DNS，需先在界面里填好出站 DNS 解析器，否则 sing-box 1.14 会报错）。
- **测漏自检**：连上代理后打开 [BrowserLeaks](https://browserleaks.com/dns)、[ipleak.net](https://ipleak.net) 或 [DNS Leak Test](https://www.dnsleaktest.com)，只要结果里不出现你本地的宽带运营商或路由器 IP 即为正常。

### 规则匹配顺序（绕过大陆 14 条）
规则从上到下依次匹配，先命中先执行：

1. **拦截**：`geosite:category-ads-all`（广告） → 阻断 UDP 443（禁 QUIC）
2. **直连（域名）**：`geosite:private`（局域网） → 手动直连 → 中国公共 DNS 域名 → `geosite:cn` → `geosite:tld-cn`（`.cn`） → `geosite:apple-cn`、`geosite:google-cn`
3. **代理（域名）**：手动代理（插在手动直连后） → `geosite:google`、`geosite:geolocation-!cn`
4. **直连（IP）**：`geoip:private` → 中国公共 DNS（35 个 IP） → **`geoip:cn`**（未知域名走到这里才触发解析）
5. **兜底**：其余全部走代理（`0-65535` TCP/UDP）

---

## 使用边界（实话实说）

没有任何分流规则能做到 100% 绝对完美，以下情况属于正常机制边界：
- **冷门域名 CDN 偏差**：未知域名通过境外 DoH 解析出中国 IP 后走直连，但境外 DoH 返回的 IP 未必是你当前宽带最快的国内 CDN 节点。
- **断网/节点挂掉**：代理不可用时，已知直连域名不受影响，但未知域名会因为代理 DoH 连不上而无法打开。
- **App 内置 DoH**：浏览器或部分 App 如果自带独立 DoH 绕过系统代理，客户端规则管不到。

---

## 技术架构与自动化构建（给折腾党看）

这个仓库的规则和产物全部由代码生成和 CI 自动验证，不靠肉眼和手动打包：

```mermaid
flowchart LR
    A["Loyalsoldier 上游 dat"] --> B["SHA256 校验 & 交叉比对"]
    B --> C{"内容或源码有变化？"}
    C -->|"无变化"| D["跳过发布"]
    C -->|"有变化"| E["build_routing.py 生成路由 JSON"]
    E --> F["geodat2srs 转换 .srs"]
    F --> G["真实 Xray + sing-box 双核心校验"]
    G --> H["锚点实测 & 分类缩水守卫"]
    H --> I["推 release 分支 & 发 Release（保留近 10 版）"]
```

- **构建频率**：`.github/workflows/build.yml` 每天 **09:07（北京时间）** 定时运行，上游有更新才发版，无变化自动跳过；只保留最近 10 个 Release，防止仓库臃肿。
- **发布前门禁**：
  - **双核心实测**：下载锁定版本的真实 `Xray` 与 `sing-box` 二进制（校验官方 `.dgst` / SHA256），跑通三套路由配置检查、`sing-box` 实际启动冒烟测试，以及具体域名/IP 的路由锚点断言（`tests/anchors.json`）。
  - **防上游翻车**：`check_category_counts.py` 逐条核对被减条目是否仍由新版覆盖承接，真正无人承接的丢失超过 10 条才拦；使用中的分类归零或消失即失败；扩张只提示。
  - **外部交叉验证**：每次构建拉取 `v2fly`、`felixonmars`、`ACL4SSR` 三张表对比缺口，输出至 [`crosscheck-report.md`](crosscheck-report.md) 供人工参考，不盲目自动合并。
- **持续巡检**：`health.yml` 每周一 10:00 用零依赖脚本 `verify_release.py` 对线上所有下载链接、`manifest.json` 和核心可用性做独立复核；`keepalive.yml` 防止仓库长期无提交导致定时任务被 GitHub 停用。

### 仓库结构速览

| 路径 | 说明 |
|---|---|
| `v2rayN/template.json`、`whitelist.json`、`global.json`、`blacklist.json` | 路由模板与三套预设（由脚本生成，勿手改） |
| `custom-direct.txt`、`custom-proxy.txt`、`custom-block.txt` | 手动增补规则的唯一源头，改完自动重编并递增模板版本 |
| `scripts/` | 路由生成、核心校验、锚点测试、防缩水守卫与独立验证脚本 |
| `sources.txt` | 构建依赖的全部上游地址白名单 |

<details>
<summary>上游数据来源与许可证</summary>

- **Geo 数据**：[Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat)（GPL-3.0），整合了 v2fly/domain-list-community、felixonmars/dnsmasq-china-list、gfwlist、AdGuard/EasyList、MaxMind GeoLite2、IPIP.net、gaoyifan/china-operator-ip 等。
- **转换与模板参考**：[runetfreedom/geodat2srs](https://github.com/runetfreedom/geodat2srs)（GPL-3.0）、[2dust/v2rayN](https://github.com/2dust/v2rayN)（GPL-3.0）。
- **本仓库原创脚本与文档**：基于 [MIT License](LICENSE) 开源；衍生 `.dat` / `.srs` 数据仍遵循上游各自许可证。

</details>
