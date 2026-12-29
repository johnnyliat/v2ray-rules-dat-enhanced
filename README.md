<h1 align="center">v2rayN / v2rayNG 增强规则 · 国内外分流</h1>

<p align="center">
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml"><img src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml/badge.svg?branch=main" alt="每日构建"></a>
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml"><img src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml/badge.svg?branch=main" alt="每周健康检查"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="原创代码 MIT"></a>
</p>

<p align="center">
  <strong>我长期自用的一套分流规则：国内直连、境外代理、拦截广告。</strong><br>
  Google 和境外 AI 默认走代理，游戏下载优先直连，域名没收录的网站再按 IP 判断。<br>
  电脑版 v2rayN 支持 Xray 和 sing-box，安卓版 v2rayNG 可直接复制导入，分流数据每日自动更新。
</p>

<p align="center">
  <a href="#desktop">电脑版 v2rayN</a> ·
  <a href="#android">安卓版 v2rayNG</a> ·
  <a href="#routing">规则对比与选择</a> ·
  <a href="#update">规则怎么更新</a> ·
  <a href="#faq">常见问题</a> ·
  <a href="#custom">Fork 定制</a>
</p>

---

<a id="desktop"></a>

## 电脑版 v2rayN 快速上手

打开 **v2rayN → 设置 → 参数设置 → v2rayN 设置**，找到下面三项，把地址分别复制进去。`{0}`、`{1}` 原样保留，不用自己填数字。

前两个地址用来下载域名和 IP 名单，第三个用来导入路由规则。**三个都填好**，以后切换内核就不用再换地址。

**Geo 文件来源**（Xray 使用 `.dat`）

```text
https://github.com/johnnyliat/v2ray-rules-dat-enhanced/releases/latest/download/{0}.dat
```

**sing-box ruleset 文件来源**（sing-box / TUN 使用 `.srs`）

```text
https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/release/sing-box/rule-set-{0}/{1}.srs
```

**路由规则集来源**

```text
https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/main/v2rayN/template.json
```

### 第 1 步：保存设置并更新 Geo 文件

1. 还在刚才的窗口里，把「自动更新 Geo 文件的间隔」设为 `24`（小时），点 **确定**。
2. 回到主界面，点顶部的 **帮助 → 检查更新**。
3. 打开 `GeoFiles` 这一行的开关，确认显示 **On**。如果 GitHub 下载慢，把底部的 **通过代理更新** 也打开。
4. 点右下角的 **检查并更新**。等右侧显示 `下载 GeoFile：geo 成功`，再关掉这个窗口。

### 第 2 步：导入规则，选中智能分流

1. 在主界面点 **设置 → 路由设置**，再点左上角的 **一键导入规则集**。
2. 下方「预定义规则集列表」会多出三套 `Pro-v12-` 开头的规则。日常用 **`Pro-v12-智能分流`**，勾选它左边的方框。如果原来选的是 `V4-绕过大陆`，把原来的勾去掉。

先别关窗口，下一步就在这里设置。

### 第 3 步：设置域名解析策略

看窗口顶部的两个下拉框。用智能分流时，**第一行选 `IPOnDemand`，第二行留空**。

- **域名解析策略**：`IPOnDemand` 的作用是，光看域名还不能决定走哪条线路时，再查网站的 IP。比如一个国内小网站没收录，查到是国内 IP，仍然可以直连。
- **sing-box 域名解析策略**：这里选的是优先用 IPv4 还是 IPv6，所以找不到 `IPOnDemand` 是正常的。即使用 sing-box 或 TUN，也可以留空。确定节点不支持 IPv6 时，可选 `prefer_ipv4`。

点右下角的 **确定** 保存。

### 第 4 步：选择节点并开启代理

回到主界面，选中要用的节点。平时用浏览器上网，先选**系统代理**。如果浏览器能走代理，某个软件却不行，再试 **TUN 模式**。

两种方式选一种，照着对应的一列设置主界面底部的三项：

| 主界面底部 | 系统代理 | TUN 模式 |
|---|---|---|
| 启用 Tun | 关闭 | 打开 |
| 系统代理 | 自动配置系统代理 | 清除系统代理 |
| 路由 | `Pro-v12-智能分流` | `Pro-v12-智能分流` |

**导入后还要选中它。** 如果底部「路由」显示的还是 `V4-绕过大陆`，点开下拉框，切到 `Pro-v12-智能分流`。

<a id="verify"></a>

**怎么知道分流生效了？** 打开 [分流测试](https://ip.skk.moe/split-tunnel)，看两组结果：

- 国内站点显示你当前网络的公网 IP，也就是不用代理时的 IP。
- 国外站点显示你选的节点的出口 IP。

两组结果都对，就配好了。日常用「简易 DNS」即可，不用再导入 DNS 文件。结果不对，先看[导入后没变化怎么办](#faq)。

<a id="android"></a>

## 安卓版 v2rayNG 快速上手

<details>
<summary><strong>展开安卓版教程（4 步，含可复制的 21 条智能分流规则）</strong></summary>

### 第 1 步：确认 Geo 来源并更新数据

1. 打开 v2rayNG，点左上角的 **☰ → 资源文件**。
2. 点顶部的 **Geo 文件来源（可选）**，选 `Loyalsoldier/v2ray-rules-dat`。如果已经选中，点 **取消** 返回，不用换来源。
3. 点右上角的**云朵图标**更新文件，完成后看一下日期。如果 GitHub 下载慢，先连上节点再更新。

下面的规则会用到这份数据里的广告、游戏和 AI 分类。换了来源或文件太旧，都可能找不到对应的分类。

<a id="android-import"></a>

### 第 2 步：复制并导入规则

> **导入会覆盖原有自定义规则。** 如需保留，请先备份。

点下面代码块右上角的复制按钮，把整段规则复制到手机剪贴板。

```text
[{"outboundTag":"direct","enabled":true,"remarks":"bittorrent直连","protocol":["bittorrent"]},{"outboundTag":"block","enabled":true,"remarks":"广告拦截","domain":["geosite:category-ads-all"]},{"outboundTag":"direct","enabled":true,"remarks":"局域网域名直连","domain":["geosite:private"]},{"outboundTag":"direct","enabled":true,"remarks":"手动直连","domain":["domain:taobao.com","domain:linuxdo.org","domain:miuirom.org","geosite:ifast","domain:nxonearth.com","domain:bestcf.fxxk.dedyn.io","domain:chaipip.com","domain:lizhi.io","domain:longbridgehk.com","domain:chinaplay.store","domain:letitfly.me","domain:galaxymacau.com","domain:lebo.top","domain:client-download.steampowered.com","domain:client-update.steampowered.com","domain:dl.steam.ksyna.com","domain:st.dl.pinyuncloud.com","domain:steampipe.steamcontent.tnkjmec.com","domain:cdn.mileweb.cs.steampowered.com.8686c.com","domain:pdl.wow.battlenet.com.cn","domain:steamcdn-a.akamaihd.net"]},{"outboundTag":"direct","enabled":true,"remarks":"中国公共DNS直连","domain":["domain:alidns.com","domain:doh.pub","domain:dot.pub","domain:360.cn","domain:onedns.net"]},{"outboundTag":"direct","enabled":true,"remarks":"游戏下载与国内游戏直连","domain":["geosite:category-game-platforms-download","geosite:category-games-cn","geosite:category-games-!cn@cn"]},{"outboundTag":"direct","enabled":true,"remarks":"国内域名UDP443直连","port":"443","network":"udp","domain":["geosite:cn","geosite:tld-cn","geosite:apple-cn"]},{"outboundTag":"direct","enabled":true,"remarks":"局域网IP UDP443直连","port":"443","network":"udp","ip":["geoip:private"]},{"outboundTag":"block","enabled":true,"remarks":"境外UDP443拦截","port":"443","network":"udp"},{"outboundTag":"proxy","enabled":true,"remarks":"手动代理","domain":["domain:skk.moe","domain:ip.cn","geosite:meta","geosite:binance","domain:chatnode.nf.video","domain:nn.ci"]},{"outboundTag":"proxy","enabled":true,"remarks":"Google全部代理","domain":["geosite:google"]},{"outboundTag":"proxy","enabled":true,"remarks":"AI全部代理","domain":["geosite:category-ai-!cn"]},{"outboundTag":"proxy","enabled":true,"remarks":"国外游戏代理","domain":["geosite:category-games-!cn"]},{"outboundTag":"direct","enabled":true,"remarks":"国内域名直连","domain":["geosite:cn"]},{"outboundTag":"direct","enabled":true,"remarks":".cn域名直连","domain":["geosite:tld-cn"]},{"outboundTag":"direct","enabled":true,"remarks":"Apple中国节点直连","domain":["geosite:apple-cn"]},{"outboundTag":"proxy","enabled":true,"remarks":"境外域名代理","domain":["geosite:geolocation-!cn"]},{"outboundTag":"direct","enabled":true,"remarks":"局域网IP直连","ip":["geoip:private"]},{"outboundTag":"direct","enabled":true,"remarks":"中国公共DNS IP直连","ip":["223.5.5.5","223.6.6.6","2400:3200::1","2400:3200:baba::1","119.29.29.29","1.12.12.12","120.53.53.53","2402:4e00::","2402:4e00:1::","180.76.76.76","2400:da00::6666","114.114.114.114","114.114.115.115","114.114.114.119","114.114.115.119","114.114.114.110","114.114.115.110","180.184.1.1","180.184.2.2","101.226.4.6","218.30.118.6","123.125.81.6","140.207.198.6","1.2.4.8","210.2.4.8","52.80.66.66","117.50.22.22","2400:7fc0:849e:200::4","2404:c2c0:85d8:901::4","117.50.10.10","52.80.52.52","2400:7fc0:849e:200::8","2404:c2c0:85d8:901::8","117.50.60.30","52.80.60.30"]},{"outboundTag":"direct","enabled":true,"remarks":"国内IP直连（IPOnDemand：走到 IP 规则时才解析）","ip":["geoip:cn"]},{"outboundTag":"proxy","enabled":true,"remarks":"其余全部代理","port":"0-65535","network":"tcp,udp"}]
```

1. 回到 v2rayNG，点左上角的 **←** 回主界面，再点 **☰ → 路由设置**。
2. 点右上角的 **⋮ → 从剪贴板导入规则集**。
3. 导入后应该有 **21 条**，第一条是「bittorrent直连」，最后一条是「其余全部代理」。如果列表没变，重新复制上面的整段内容再导入。

### 第 3 步：设置域名策略

在刚才的「路由设置」页面，点顶部的 **域名策略 → `IPOnDemand`**。这样，即使名单里没有这个网站的域名，查到是国内 IP 也能直连。

### 第 4 步：设置 DNS 并连接

点左上角的 **←** 回主界面，打开 **☰ → 设置**。打开 **启用本地 DNS**，再往下看这两项：

| 设置 | 推荐值 |
|---|---|
| 远程 DNS | `https://cloudflare-dns.com/dns-query` |
| 直连 DNS | `223.5.5.5` |

已经是这两个值就不用改。自己配过 DNS、用着正常的也可以保留。

点 **←** 回主界面，选中节点，点右下角的连接按钮。**已经连着的，先断开再重连。**

显示「已连接」后，打开 [分流测试](https://ip.skk.moe/split-tunnel)。国内站点显示当前 Wi-Fi 或移动网络的公网 IP，国外站点显示节点的出口 IP，就配好了。结果不对，先看[常见问题](#faq)。

</details>

---

<a id="routing"></a>

## 为什么做这套分流规则？

之前发现了 [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat) 这个仓库，里面的分流数据整理得非常齐全。除了国内外的域名和 IP，广告、AI 服务、游戏平台、游戏下载等也都有单独的分类。

当时就想找一套基于这些数据、可以直接导入 v2rayN 使用的路由规则。研究了一下才发现，这个仓库主要提供的是分流数据，也就是我们平时在客户端里更新的 Geo 文件。再去看了一下客户端的设置，原来我用的 v2rayN 和 v2rayNG，默认用的就是这个仓库的数据。

这里简单说一下**分流数据和路由规则的区别**：

- **分流数据（Geo 文件）**：把域名和 IP 按照地区、用途等整理成不同的分类。
- **路由规则**：决定这些分类里的域名和 IP，哪些走直连、哪些走代理、哪些需要拦截。

比如，Loyalsoldier 已经整理好了广告域名名单，但我原先用的 v2rayN「绕过大陆」并没有设置广告拦截，所以即使 Geo 文件里有这份名单，也不会自动起到去广告的作用。

客户端自带的路由规则只用到了其中一部分分类。我想这可能也是出于通用性的考虑，毕竟不是每个人都需要去广告，大家的分流需求也各不相同，默认规则简单通用一些挺好的。

不过自己用的话，我就想着把上游已经整理好的这些数据充分利用起来。需要去广告，就把广告名单用上；Google 和境外 AI 服务希望走代理，也有对应的分类可以直接用。

还有一些比较冷门的国内网站，域名没有被名单收录，按原来的设置就可能走了代理。既然上游还提供了国内外的 IP 数据，那就可以再根据网站解析出来的 IP 判断一次。是国内 IP 就直连，既不用绕路，也不浪费节点流量。

这就是我做这个仓库的初衷。利用上游现成的分流数据，按照自己的使用习惯把路由规则做得更细致一些，让分流更准确，平时用起来也更省心。

这套规则我自己一直在用，整理出来分享给有同样需求的朋友。

### 和默认的「绕过大陆」有什么区别？

下面以我原先使用的 v2rayN `V4-绕过大陆` 为例，看看同一份分流数据，搭配不同的路由规则，实际有什么区别。

| 对比项 | V4-绕过大陆 | Pro-v12-智能分流 |
|---|---|---|
| **广告拦截** | 没有单独设置 | 利用上游广告名单，拦截已收录的广告域名 |
| **国内网站** | 主要依靠国内域名和 IP 分类 | 补充 `.cn` 域名、Apple 中国服务及手动直连名单 |
| **境外网站** | 部分服务单独设置，其余主要靠默认出口走代理 | 已收录的境外域名直接走代理，无需再通过 IP 判断 |
| **Google 与境外 AI** | Google 有单独规则，AI 主要依靠其他分类 | 优先匹配 Google 和境外 AI 服务，尽量避免同一服务的部分域名直连、部分域名走代理 |
| **游戏分流** | 没有单独区分 | 游戏下载、国内游戏及国外游戏的中国区服务优先直连，国外游戏商店和登录服务默认走代理 |
| **未收录的网站** | 未按 IP 判断时可能直接走代理 | 再根据解析出来的 IP 判断，国内 IP 直连，其余走代理 |
| **UDP 443 / QUIC** | 统一拦截 | 指定国内域名和局域网 IP 直连放行，其余未匹配的 UDP 443 流量拦截 |
| **规则匹配顺序** | 国内 IP 规则排在国内域名规则之前 | 常规流量优先匹配域名，已经能确定直连还是代理的，就不用再为分流提前解析 IP |

另外，局域网、国内公共 DNS 和识别出的 BT 下载流量也都设置了直连。

电脑版同时提供 Xray 使用的 `.dat` 和 sing-box 使用的 `.srs`，两者来自同一份上游数据。填好前面的三个地址后，切换内核或开启 TUN 都不需要再换一套规则来源。

<a id="presets"></a>

### 电脑版三套预设怎么选？

| 预设 | 什么时候用 | 域名解析策略 |
|---|---|---|
| **Pro-v12-智能分流** | 日常用这套就行。国内直连、境外代理、拦截广告，没收录的网站再按 IP 判断 | `IPOnDemand` |
| **Pro-v12-全局代理** | 想让国内网站也走节点时选这套。局域网仍直连，广告和 UDP 443 仍拦截 | `AsIs` |
| **Pro-v12-仅代理被墙** | 想尽量少用节点流量时选这套。只代理指定的域名和 IP，其余默认直连，也拦截广告 | `AsIs` |

最容易混淆的是第一套和第三套。**一个国外网站不在任何名单里，查到的也是国外 IP**，用「智能分流」就走代理，用「仅代理被墙」则默认直连。后者按名单分流，不会自动检测网站能不能打开。

**切换预设时，核对这两处：**

1. 在主界面底部的 **路由** 下拉框选中目标预设。
2. 打开 **设置 → 路由设置**，按上表设置第一行「域名解析策略」，点 **确定**。第二行不用跟着改。

<details>
<summary><strong>智能分流的 21 条规则按什么顺序匹配？</strong></summary>

从第 1 条开始往下找，匹配到一条就按它处理，不再往下看。比如游戏下载域名同时属于国外游戏平台，第 6 条已经让它直连，就不会再走第 13 条的代理。

```mermaid
flowchart TD
    A[收到请求] --> B{识别为 BT？}
    B -->|是| D[直连]
    B -->|否| AD{广告域名？}
    AD -->|是| X[拦截]
    AD -->|否| L{局域网域名、手动直连、国内公共 DNS 域名或游戏直连分类？}
    L -->|是| D
    L -->|否| C{UDP 443？}
    C -->|是| U{指定国内域名？}
    U -->|是| D
    U -->|否| V{局域网 IP？}
    V -->|是| D
    V -->|否| X
    C -->|否| E{按顺序匹配域名}
    E -->|直连分类| D
    E -->|代理分类| P[代理]
    E -->|未命中| F[按需解析域名或使用已有 IP]
    F --> G{是否命中直连 IP}
    G -->|是| D
    G -->|否| P
```

#### 完整匹配顺序

| 顺序 | 匹配条件 | 出口 |
|:---:|---|:---:|
| 1 | `bittorrent` 协议 | 直连 |
| 2 | `geosite:category-ads-all` | 拦截 |
| 3 | `geosite:private` | 直连 |
| 4 | 手动直连名单 | 直连 |
| 5 | 中国公共 DNS 域名 | 直连 |
| 6 | 游戏下载、国内游戏、国外游戏的中国端点 | 直连 |
| 7 | `geosite:cn`、`geosite:tld-cn`、`geosite:apple-cn` 的 UDP 443 | 直连 |
| 8 | `geoip:private` 的 UDP 443 | 直连 |
| 9 | 其余 UDP 443 | 拦截 |
| 10 | 手动代理名单 | 代理 |
| 11 | `geosite:google` | 代理 |
| 12 | `geosite:category-ai-!cn` | 代理 |
| 13 | `geosite:category-games-!cn` | 代理 |
| 14 | `geosite:cn` | 直连 |
| 15 | `geosite:tld-cn` | 直连 |
| 16 | `geosite:apple-cn` | 直连 |
| 17 | `geosite:geolocation-!cn` | 代理 |
| 18 | `geoip:private` | 直连 |
| 19 | 中国公共 DNS IP | 直连 |
| 20 | `geoip:cn` | 直连 |
| 21 | 其余 TCP / UDP 流量 | 代理 |

#### 为什么这样排序？

- **第 6 条先分出游戏下载。** 这里用到 `category-game-platforms-download`、`category-games-cn` 和 `category-games-!cn@cn`。最后一个分类指国外游戏在中国的服务地址。
- **第 7～9 条单独处理 UDP 443。** 第 9 条拦的是前面没放行的 UDP 443，并不先判断 IP 在国内还是国外。即使后面有 Google 或 AI 的代理规则，这次请求也不会再往下匹配。支持回退的应用可以改用 TCP，新的连接再从头匹配。
- **第 11～13 条排在第 14 条前面。** 同一个域名既属于 Google、境外 AI 或国外游戏，又在国内域名名单里时，前面没有其他规则匹配的普通连接会先走代理。
- **第 18～21 条处理剩下的连接。** 域名没匹配上时，按需查 IP；如果软件拿到的只有 IP，就直接按 IP 判断。局域网、指定的国内公共 DNS 和国内 IP 直连，其余 TCP、UDP 流量走代理。

#### 查看原始规则

[智能分流（21 条）](v2rayN/whitelist.json) · [全局代理（5 条）](v2rayN/global.json) · [仅代理被墙（14 条）](v2rayN/blacklist.json) · [路由模板](v2rayN/template.json)

</details>

<a id="dns"></a>

## 电脑版 DNS 怎么设置？

**导入路由不会改动 DNS。** 之前自己改过 DNS，或者分流结果不对，可以打开「DNS 基础设置」，对照下面三项检查：

| 设置 | 推荐值 |
|---|---|
| 直连 DNS | `https://dns.alidns.com/dns-query` |
| 远程 DNS | `https://cloudflare-dns.com/dns-query` |
| Bootstrap DNS | `119.29.29.29` |

<details>
<summary><strong>三个 DNS 分别有什么用？怎样检查解析结果？</strong></summary>

DNS 负责把域名查成 IP。比如打开一个网站，浏览器知道网址，还得知道服务器的 IP 才能连接。

- **直连 DNS**：给准备直连的网站查 IP。用国内 DNS，通常更容易查到适合当前网络的服务器地址。
- **远程 DNS**：给需要远程解析的网站查 IP。上表用的是加密 DNS，建议通过代理访问。加密和走代理是两回事，填了 `https://` 不等于请求就经过了节点。
- **Bootstrap DNS**：上面两个 DNS 地址本身也带域名。第一次连接它们时，可以先用这一项查出它们的 IP。

具体哪个域名交给谁查、查询走哪条线路，要看客户端和内核实际使用的 DNS 配置。

仓库 [`v2rayN/`](v2rayN/) 下的 DNS JSON 仅供手动配置参考。使用 sing-box 自定义 DNS 时，还需核对客户端的出站 DNS 解析器设置。

#### DNS 自检

[BrowserLeaks](https://browserleaks.com/dns) · [IPLeak](https://ipleak.net) · [DNS Leak Test](https://www.dnsleaktest.com)

检测网站只能反映当前浏览器测试到的 DNS 查询情况。未显示本地运营商，不代表所有应用的 DNS 请求都经过代理。

</details>

---

<a id="update"></a>

## 规则怎么更新？

| 更新内容 | 电脑版 v2rayN | 安卓版 v2rayNG |
|---|---|---|
| Geo 数据（域名和 IP 名单） | 按前面的设置，每 24 小时自动更新 | 资源文件 → 右上角云朵图标 |
| 路由模板（哪些流量直连、代理或拦截） | 设置 → 路由设置 → 一键导入规则集，再选中新版预设 | 展开安卓教程，按[第 2 步](#android-import)重新复制导入，再断开重连 |

**名单里多了几个广告域名，更新 Geo 文件就够了。** 如果改的是规则本身，比如新增一条直连规则或调整了先后顺序，才需要重新导入。

电脑版手动更新 Geo 数据：**帮助 → 检查更新 → GeoFiles → 检查并更新**。

---

<a id="faq"></a>

## 常见问题

**导入后没变化怎么办？**

先打开 [分流测试](https://ip.skk.moe/split-tunnel)，看是哪一组结果不对：

- **国内外都显示本地 IP**：先看浏览器有没有用上代理。电脑检查底部的「系统代理」或「启用 Tun」；安卓确认已连接，浏览器没有被排除在代理范围外。
- **国内外都显示节点 IP**：电脑先看底部「路由」是不是 `Pro-v12-智能分流`，别选成了全局代理。安卓打开「路由设置」，确认第一条是「bittorrent直连」，共 21 条。列表没变就[重新导入](#android-import)，断开再重连。
- **只有少数国内网站走代理**：检查「域名解析策略」（安卓叫「域名策略」）是否选了 `IPOnDemand`。它只对需要按 IP 判断的请求有帮助，已经匹配到代理规则的域名不会再按 IP 改走直连。

<details>
<summary><strong>Geo 文件或路由规则下载失败怎么办？</strong></summary>

- 电脑版检查三个来源地址是否填写正确，特别是 `{0}`、`{1}` 是否保留。
- 直连 GitHub 较慢时，开启「通过代理更新」；安卓版可先连接节点再更新。
- 查看[每日构建](https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml)和[最新发布](https://github.com/johnnyliat/v2ray-rules-dat-enhanced/releases/latest)是否正常。

更新失败时不必删除已有的可用规则。

</details>

<details>
<summary><strong>为什么部分国内网站访问较慢？</strong></summary>

同一个网站可能有好几台服务器。远程 DNS 查到的 IP 即使在国内，也不一定是你这条宽带访问最快的那台。

先[核对直连 DNS](#dns)（安卓看教程第 4 步）。如果只有某个常用网站受影响，确认它适合直连后，可以在自己的 [Fork](#custom) 里把域名加入直连名单。

</details>

<details>
<summary><strong>为什么部分 App、游戏或网站无法正常使用？</strong></summary>

- **浏览器正常，某个应用连不上**：它可能不使用系统代理。电脑试试 TUN，安卓检查这个应用有没有被排除。
- **网页能打开，登录或图片加载失败**：查看日志里相关域名有没有被广告规则拦截。
- **只有某个游戏或应用一直重连**：检查它是否依赖 UDP 443。只支持 QUIC、不能改用 TCP 的应用可能受影响。
- **同一个网站换个浏览器就正常**：检查两个浏览器是否用了不同的安全 DNS 设置。

</details>

<details>
<summary><strong>为什么节点断开后，部分国内网站也打不开？</strong></summary>

有些网站要先查到 IP，才能判断该不该直连。如果这次查询要通过节点访问远程 DNS，节点断了就可能查不到 IP。换个可用节点再试，看看网站能否恢复访问。

</details>

问题仍未解决？欢迎提交 [Issues](https://github.com/johnnyliat/v2ray-rules-dat-enhanced/issues)，请附客户端版本、内核、路由预设、问题域名及脱敏日志。

---

<a id="custom"></a>

## 自定义与技术说明

<details>
<summary><strong>Fork 定制：添加自己的直连、代理或拦截规则</strong></summary>

Fork 仓库后，按需修改以下文件：

| 文件 | 用途 |
|---|---|
| [`custom-direct.txt`](custom-direct.txt) | 智能分流的手动直连规则 |
| [`custom-proxy.txt`](custom-proxy.txt) | 智能分流的手动代理规则 |
| [`custom-block.txt`](custom-block.txt) | 三套预设共用的额外拦截规则 |

比如想让 `example.com` 走直连，就在 `custom-direct.txt` 里单独写一行：

```text
domain:example.com
```

也可以填上游已有的 `geosite:` 分类。同一个域名只放一份名单。直接改生成的 JSON，下次构建时可能会被覆盖。

#### Fork 后需要修改的地方

1. 将模板生成器、验证脚本及工作流中的固定仓库地址改为自己的仓库地址。
2. 启用 GitHub Actions，完成首次构建。
3. 确认 Release 和 `release` 分支上的数据均可正常下载。
4. 将客户端中的三个来源地址替换为自己仓库的地址，重新导入规则。

改完还在用原来的规则？检查三个地址里的 GitHub 用户名是不是你自己的。安卓用的是剪贴板里导入的那份规则，改了 Fork 不会自动同步到手机。

#### sing-box TUN 兼容性

部分版本的 v2rayN 在转换 sing-box 配置时，会将带域名名单的拦截规则转换成 DNS 拦截，原有的 UDP 或端口条件可能丢失。

因此，`custom-block.txt` 只填写纯域名匹配规则，不要添加带端口或协议条件的拦截规则。

</details>

<details>
<summary><strong>技术架构、自动化检查与更新机制</strong></summary>

Xray 用的 `.dat` 原样同步自 Loyalsoldier，sing-box 用的 `.srs` 从同一份数据转换而来。我自己加的直连、代理和拦截规则写在路由模板里，不改上游数据。其他项目的名单只用来对比差异，不自动合并。

```mermaid
flowchart LR
    A[上游 DAT 与手动规则] --> B[哈希核对与交叉比对]
    B --> C{有变化？}
    C -->|否| D[跳过发布]
    C -->|是| E[生成模板与转换 SRS]
    E --> F[双内核检查与回归验证]
    F --> G[更新 release 分支与 Release]
```

#### 自动化检查

| 检查项目 | 检查内容 |
|---|---|
| 每日构建 | 每天北京时间 09:07 计划检查上游，有变化时更新产物 |
| 双内核验证 | Xray 与 sing-box 配置检查、sing-box 实际启动测试 |
| 路由回归 | 根据 `tests/anchors.json` 验证关键域名及 IP 的预期出口 |
| 分类完整性 | 检查分类缺失、异常减少及上游数据变更 |
| 规则结构 | 检查重复拦截、无效匹配及局域网规则优先级 |
| 外部交叉比对 | 对比 v2fly、felixonmars、ACL4SSR，生成差异报告 |
| 每周巡检 | 每周一 10:00 检查线上下载地址、`manifest.json` 与核心可用性 |

#### 发布前还会检查什么？

- **内核校验**：使用锁定版本的 Xray 与 sing-box，核对官方 `.dgst` / SHA256 后执行检查。
- **分类数据**：旧条目在新版里找不到时，先检查有没有其他规则覆盖。确实丢失的条目超过 10 条，且超过旧版的 0.1%，就暂停发布。正在用的分类消失或变空，直接停止发布；分类增加只提示。
- **规则结构**：除广告及手动拦截外，检查拦截规则是否携带域名名单、是否存在重复的无条件拦截，以及局域网放行是否位于相应拦截之前。
- **发布维护**：保留最近 10 个 Release，`keepalive.yml` 用于维持定时任务运行。

#### 仓库结构

| 路径 | 说明 |
|---|---|
| [`v2rayN/`](v2rayN/) | 路由模板、三套预设及 DNS 配置参考 |
| [`custom-direct.txt`](custom-direct.txt) | 手动直连名单 |
| [`custom-proxy.txt`](custom-proxy.txt) | 手动代理名单 |
| [`custom-block.txt`](custom-block.txt) | 手动拦截名单 |
| [`scripts/`](scripts/) | 规则生成、数据检查、内核验证及回归测试脚本 |
| [`tests/`](tests/) | 路由测试数据 |
| [`sources.txt`](sources.txt) | 构建依赖的上游地址白名单 |
| [`.github/workflows/`](.github/workflows/) | 自动构建、巡检与维护工作流 |

#### 维护记录

[架构说明](docs/ARCHITECTURE.md) · [测试记录](docs/test-results/README.md) · [交叉比对报告](crosscheck-report.md) · [每日构建](https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml) · [每周巡检](https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml)

</details>

<details>
<summary><strong>上游数据来源与许可证</strong></summary>

- **Geo 数据**：[Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat)（GPL-3.0），整合了 v2fly/domain-list-community、felixonmars/dnsmasq-china-list、gfwlist、AdGuard/EasyList、MaxMind GeoLite2、IPIP.net、gaoyifan/china-operator-ip 等数据。
- **转换与模板参考**：[runetfreedom/geodat2srs](https://github.com/runetfreedom/geodat2srs)（GPL-3.0）、[2dust/v2rayN](https://github.com/2dust/v2rayN)（GPL-3.0）。
- **本仓库原创脚本与文档**：基于 [MIT License](LICENSE) 开源，衍生 `.dat` / `.srs` 数据仍遵循上游各自许可证。

感谢所有上游项目及数据维护者。

</details>

---

## 相关项目与致谢

iPhone 或 Mac 上用 Shadowrocket 的朋友，可以看看我整理的 [Shadowrocket 懒人配置 · DNS 国内外分流](https://github.com/johnnyliat/shadowrocket-lazy-dns-split)。

本项目链接认可 [LINUX DO](https://linux.do)、[NodeSeek](https://www.nodeseek.com/)、[NodeLoc](https://www.nodeloc.com/)、[SB](https://sb.sb/) 社区，并在社区分享与交流。

相关项目：[VPS搭子](https://github.com/johnnyliat/vpsdazi) · [Shadowrocket 懒人配置 · DNS 分流](https://github.com/johnnyliat/shadowrocket-lazy-dns-split) · [v2rayN-DNS-Fix](https://github.com/johnnyliat/v2rayN-DNS-Fix) · [IP-Checkup](https://github.com/johnnyliat/IP-Checkup)
