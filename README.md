<h1 align="center">v2rayN / v2rayNG 增强规则 · 国内外分流</h1>

<p align="center">
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml"><img src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml/badge.svg?branch=main" alt="每日构建"></a>
  <a href="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml"><img src="https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/health.yml/badge.svg?branch=main" alt="每周健康检查"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="原创代码 MIT"></a>
</p>

<p align="center">
  <strong>国内直连、境外代理、广告拦截，填好三个地址就能用。</strong><br>
  为日常使用整理的分流规则，电脑版 v2rayN 支持 Xray 与 sing-box、提供三套路由预设，安卓版 v2rayNG 可复制导入同一套智能分流，规则每日自动检查更新。
</p>

<p align="center">
  <a href="#电脑版-v2rayn-快速上手3-分钟配好">电脑版 v2rayN 快速上手</a> · <a href="#安卓版-v2rayng-使用方法智能分流">安卓版 v2rayNG 使用方法</a> · <a href="#为什么用这套规则">为什么用这套规则</a> · <a href="#三套路由预设">三套路由预设</a> · <a href="#按自己的习惯定制">Fork 定制</a>
</p>

---

## 电脑版 v2rayN 快速上手（3 分钟配好）

电脑版打开 **v2rayN → 设置 → 参数设置 → v2rayN 设置**，把下面三个地址填进对应的来源框（安卓版 v2rayNG 看下方「安卓版 v2rayNG 使用方法（智能分流）」）：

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

**接着按顺序点完这 4 步（跟着菜单点就行）：**

1. **拉取最新的分流数据（Geo 文件）**
   - 在刚才的 **v2rayN 设置** 里，把「自动更新 Geo 文件的间隔」设为 `24`，点 **确定** 保存。
   - 回到主界面顶部菜单，点击 **帮助 → 检查更新**。
   - 在弹出的窗口里，确认 **`GeoFiles`** 这一行前面的开关是 **On**（如果直连 GitHub 慢且你已有可用节点，把底部的 **通过代理更新** 也打开）。
   - 点击右下角的 **检查并更新** 按钮，等待右侧出现 **`下载 GeoFile：geo 成功`** 后关闭该窗口。

2. **一键导入并启用新规则**
   - 点击主界面顶部菜单 **设置 → 路由设置**。
   - 点击窗口左上角的 **一键导入规则集**，下方「预定义规则集列表」里会多出三套 `Pro-v12-` 开头的规则。
   - 在列表最左侧，**勾选 `Pro-v12-智能分流` 前面的复选框**（把原来默认的 `V4-绕过大陆` 取消勾选即可）。

3. **检查顶部两个「域名解析策略」下拉框**
   - **第一行「域名解析策略」**：点击下拉框，选择 **`IPOnDemand`**。
     > 无论你是用 Xray 还是 sing-box / TUN 模式，日常用「Pro-v12-智能分流」都选 **`IPOnDemand`**；只有以后切换成「Pro-v12-仅代理被墙」时，才改回 `AsIs`。
   - **第二行「sing-box 域名解析策略」**：**保持空白（默认）不要选**。
     > 这个框是用来控制 IPv4 / IPv6 优先级的（没有 `IPOnDemand` 选项），留空即可；如果确定你的节点不支持 IPv6，可以选 `prefer_ipv4`。
   - 最后点击窗口右下角 **确定** 保存路由设置。

4. **选节点并开启代理**
   - 回到主界面，点击选中你要用的节点。
   - 看主界面最底部，有三个控件：**启用 Tun** 开关、**系统代理** 下拉框、**路由** 下拉框。两种开启方式，选一种即可：
     - **系统代理（新手推荐）**：**启用 Tun** 保持关闭，**系统代理** 下拉框选 **自动配置系统代理**，**路由** 下拉框选 **`Pro-v12-智能分流`**。
     - **TUN 模式**：打开 **启用 Tun** 开关，**系统代理** 下拉框选 **清除系统代理**，**路由** 下拉框选 **`Pro-v12-智能分流`**。
   - 注意：只点导入还不够，底部 **路由** 下拉框一定要选成 `Pro-v12-智能分流`，不选的话用的还是 v2rayN 默认规则。

> 使用前需安装 [v2rayN](https://github.com/2dust/v2rayN) 并准备可用的代理节点。本仓库提供规则，不提供客户端或节点。三个地址中的 `{0}`、`{1}` 原样复制即可。教程以当前 `Pro-v12` 模板和对应客户端界面为例；下载耗时取决于网络，未来模板或客户端更新后，以实际显示为准。切换「全局代理」时也使用 `AsIs`，见下方预设表。

---

### 安卓版 v2rayNG 使用方法（智能分流）

安卓版 v2rayNG 也可以使用同一套智能分流规则，分流效果与电脑版一致。这里只放智能分流这一版：最常用，日常足够；全局代理、仅代理被墙在手机上很少用，放进来只会变乱。开始前确认 v2rayNG 已装好、节点能正常连接。

> 说明：节点本身不通的话，会误以为是规则的问题，先确认节点能用再往下做。
>
> 这套规则是按 **Loyalsoldier/v2ray-rules-dat** 的分流数据（Geo 数据）编写的，v2rayNG 默认用的正是这份数据，不要改；改成别的仓库，数据里没有规则用到的分类，分流会出错。

<details>
<summary><strong>点击展开查看安卓版使用方法（4 步）</strong></summary>

**按顺序完成 4 步：**

1. **确认 Geo 来源并更新数据**
   - 打开 v2rayNG，点左上角的 **☰**（三条横杠图标），在弹出的菜单里点 **资源文件**。
   - 点页面最上面的 **Geo 文件来源（可选）**，确认选中的是 `Loyalsoldier/v2ray-rules-dat`：不是就点它选回来，是就点右下角 **取消** 关掉选择框。
   - 点页面右上角的云朵图标更新 Geo 数据，更新成最近的日期即可。直连 GitHub 慢时先连上节点再更新。
     > 说明：装了很久没更新过的话，数据太旧，规则里的新分类找不到，分流会出错。

2. **复制导入规则**
   - 复制下面代码块的整段内容到手机剪贴板（点代码块右上角的复制按钮整段复制，不要只选一部分）：
     ```text
     [{"outboundTag":"direct","enabled":true,"remarks":"bittorrent直连","protocol":["bittorrent"]},{"outboundTag":"block","enabled":true,"remarks":"广告拦截","domain":["geosite:category-ads-all"]},{"outboundTag":"direct","enabled":true,"remarks":"局域网域名直连","domain":["geosite:private"]},{"outboundTag":"direct","enabled":true,"remarks":"手动直连","domain":["domain:taobao.com","domain:linuxdo.org","domain:miuirom.org","geosite:ifast","domain:nxonearth.com","domain:bestcf.fxxk.dedyn.io","domain:chaipip.com","domain:lizhi.io","domain:longbridgehk.com","domain:chinaplay.store","domain:letitfly.me","domain:galaxymacau.com","domain:lebo.top","domain:client-download.steampowered.com","domain:client-update.steampowered.com","domain:dl.steam.ksyna.com","domain:st.dl.pinyuncloud.com","domain:steampipe.steamcontent.tnkjmec.com","domain:cdn.mileweb.cs.steampowered.com.8686c.com","domain:pdl.wow.battlenet.com.cn","domain:steamcdn-a.akamaihd.net"]},{"outboundTag":"direct","enabled":true,"remarks":"中国公共DNS直连","domain":["domain:alidns.com","domain:doh.pub","domain:dot.pub","domain:360.cn","domain:onedns.net"]},{"outboundTag":"direct","enabled":true,"remarks":"游戏下载与国内游戏直连","domain":["geosite:category-game-platforms-download","geosite:category-games-cn","geosite:category-games-!cn@cn"]},{"outboundTag":"direct","enabled":true,"remarks":"国内域名UDP443直连","port":"443","network":"udp","domain":["geosite:cn","geosite:tld-cn","geosite:apple-cn"]},{"outboundTag":"direct","enabled":true,"remarks":"局域网IP UDP443直连","port":"443","network":"udp","ip":["geoip:private"]},{"outboundTag":"block","enabled":true,"remarks":"境外UDP443拦截","port":"443","network":"udp"},{"outboundTag":"proxy","enabled":true,"remarks":"手动代理","domain":["domain:skk.moe","domain:ip.cn","geosite:meta","geosite:binance","domain:chatnode.nf.video","domain:nn.ci"]},{"outboundTag":"proxy","enabled":true,"remarks":"Google全部代理","domain":["geosite:google"]},{"outboundTag":"proxy","enabled":true,"remarks":"AI全部代理","domain":["geosite:category-ai-!cn"]},{"outboundTag":"proxy","enabled":true,"remarks":"国外游戏代理","domain":["geosite:category-games-!cn"]},{"outboundTag":"direct","enabled":true,"remarks":"国内域名直连","domain":["geosite:cn"]},{"outboundTag":"direct","enabled":true,"remarks":".cn域名直连","domain":["geosite:tld-cn"]},{"outboundTag":"direct","enabled":true,"remarks":"Apple中国节点直连","domain":["geosite:apple-cn"]},{"outboundTag":"proxy","enabled":true,"remarks":"境外域名代理","domain":["geosite:geolocation-!cn"]},{"outboundTag":"direct","enabled":true,"remarks":"局域网IP直连","ip":["geoip:private"]},{"outboundTag":"direct","enabled":true,"remarks":"中国公共DNS IP直连","ip":["223.5.5.5","223.6.6.6","2400:3200::1","2400:3200:baba::1","119.29.29.29","1.12.12.12","120.53.53.53","2402:4e00::","2402:4e00:1::","180.76.76.76","2400:da00::6666","114.114.114.114","114.114.115.115","114.114.114.119","114.114.115.119","114.114.114.110","114.114.115.110","180.184.1.1","180.184.2.2","101.226.4.6","218.30.118.6","123.125.81.6","140.207.198.6","1.2.4.8","210.2.4.8","52.80.66.66","117.50.22.22","2400:7fc0:849e:200::4","2404:c2c0:85d8:901::4","117.50.10.10","52.80.52.52","2400:7fc0:849e:200::8","2404:c2c0:85d8:901::8","117.50.60.30","52.80.60.30"]},{"outboundTag":"direct","enabled":true,"remarks":"国内IP直连（IPOnDemand：走到 IP 规则时才解析）","ip":["geoip:cn"]},{"outboundTag":"proxy","enabled":true,"remarks":"其余全部代理","port":"0-65535","network":"tcp,udp"}]
     ```
     > 说明：这段是智能分流规则的完整内容，导入会覆盖原有自定义规则。
   - 点左上角的 **←** 返回主界面，再点左上角的 **☰**，在弹出的菜单里点 **路由设置**。
   - 点页面右上角的 **⋮**（三个竖点图标），在弹出的菜单里点 **从剪贴板导入规则集**。规则列表第一条变成「bittorrent直连」、共 21 条即成功；列表没变说明没导入进去，重新复制整段再导入一次。

3. **域名策略**
   - 还在 **路由设置** 页面，点最上面的 **域名策略**，在弹出的选择框里点 `IPOnDemand`。
     > 说明：没被规则名单收录的域名，靠它查解析出的 IP 判断国内外，国内 IP 直连；不选的话这类域名一律走代理。

4. **DNS 并连接**
   - 点左上角的 **←** 返回主界面，再点左上角的 **☰**，在弹出的菜单里点 **设置**。
   - 找到 **启用本地 DNS**，把右边的开关打开。
     > 说明：打开后国外域名和国内域名分别用下面两个 DNS 解析；不打开的话所有域名用同一个 DNS，国内域名可能解析到国外地址，分流会判断错。
   - 继续往下滑动页面，找到 **远程 DNS** 和 **直连 DNS** 检查：默认一般是 `https://cloudflare-dns.com/dns-query` 和 `223.5.5.5`，是就不用改，不是建议点进去改成这两个；自己设置好确认没问题的也可以用自己的。
     > 说明：远程用加密解析防污染，直连用国内 DNS 解析快、拿到的也是国内地址。
   - 点左上角的 **←** 返回主界面，点选要用的节点，点右下角的连接按钮，显示「已连接」即完成。已经连着的，先点右下角断开再重新连接。
     > 说明：不重新连接，新规则不生效。

> 验证：点开 [分流测试](https://ip.skk.moe/split-tunnel)，国内网站显示家里宽带的 IP、国外网站显示节点的 IP，即分流成功。
>
> 规则大版本升级后，重新复制第 2 步整段导入一遍即可；分流数据在「资源文件」页面点右上角云朵图标更新。

</details>

## 为什么用这套规则？

这套规则原本就是给我自己用的。平时不想在不同内核之间来回换规则，也希望国内网站尽量直连、Google 和境外 AI 服务统一走代理，游戏下载直连不烧流量、国外游戏商店登录走代理，遇到没收录的域名还能按 IP 再判断一次。于是保留 v2rayN 常用的局域网与国内 DNS 规则，在 Loyalsoldier Geo 数据的基础上，重新整理了路由顺序、手动规则和双内核数据。

下面对比的是原先使用的 v2rayN 默认「绕过大陆」预设与本仓库当前的智能分流，不代表所有客户端版本或其他第三方规则都一样。

| 对比项 | v2rayN 默认规则 | 本仓库（Pro-v12-智能分流） |
|---|---|---|
| **广告拦截** | 无 | 第 1 条直接拦截 `geosite:category-ads-all` |
| **规则顺序** | `geoip:cn` 在 `geosite:cn` 前 | **域名规则全部在前，IP 规则在后**，已命中域名规则时无需为 GEOIP 提前解析 |
| **国内域名补全** | 仅靠 `geosite:cn` | 补齐 `.cn` 后缀（`tld-cn`）及 `apple-cn` 直连；Google 全部走代理（`geosite:google` 提前到 `geosite:cn` 之前） |
| **境外域名** | 仅 `geosite:google` 显式代理，其余靠兜底 | `geosite:geolocation-!cn` 全量显式代理 |
| **AI 服务** | 无专门规则，靠兜底 | `geosite:category-ai-!cn` 全部强制代理（ChatGPT、Claude、Gemini、Grok、Copilot 等），排在 `geosite:cn` 之前防出口撕裂 |
| **游戏分流** | 无专门规则，靠兜底 | 游戏下载与国内游戏直连（`category-game-platforms-download` + `category-games-cn` + 国外游戏的中国端点 `@cn`），国外游戏商店/登录代理（`category-games-!cn`）；下载不烧代理流量，国服不误判代理 |
| **UDP 443 / QUIC** | 全部阻断 | 国内域名 UDP 443 直连放行、其余 UDP 443 拦截，保留国内 QUIC 直连，减少 TCP 回落等待 |
| **未知域名** | 不解析或直接落入兜底代理 | 域名未命中时按 DNS 设置经**代理 DoH** 解析，按 IP 再判：`geoip:cn` 直连，其余代理 |
| **双内核支持** | 数据来源和内核支持取决于客户端配置 | 同时提供 `.dat`（Xray）和 `.srs`（sing-box），开 TUN 或切内核免换源 |

> 附带提供「Pro-v12-全局代理」与「Pro-v12-仅代理被墙」两套预设，均已加上广告拦截。安卓版 v2rayNG 使用同一套智能分流，导入方法见上方小节。

> QUIC 的实际处理以规则优先级为准，分类重叠时可能存在例外。远程 DoH 需要客户端 DNS 配置正确；导入路由不会自动修改 DNS。

## 三套路由预设

| 预设名称 | 解析策略 | 兜底出口 | 规则数 | 适用场景 |
|---|---|:---:|:---:|---|
| **Pro-v12-智能分流** | `IPOnDemand` | 代理 | 21 | **日常主力**：国内直连、境外与 AI 全部代理、游戏下载直连/国外游戏代理、国内 QUIC 直连、BT 直连、未知域名按 IP 再判 |
| **Pro-v12-全局代理** | `AsIs` | 代理 | 5 | 除广告拦截与局域网外全部走代理；UDP 443 被拦截，QUIC 回落 TCP 走代理 |
| **Pro-v12-仅代理被墙** | `AsIs` | 直连 | 14 | 预设名单中的被墙域名、Google、AI、指定境外服务及 IP 走代理，其余直连 |

> **小提示**：路由模板（`template.json`）本身不会随 Geo 自动重导。以后如果模板规则有大版本升级，再点一次「一键导入规则集」并删掉旧版条目即可；日常规则数据（`.dat` / `.srs`）由仓库每日检查更新，客户端按设置拉取。

## 分流与 DNS

智能分流优先匹配域名规则，只有未命中时才进入 IP 规则。下图从左到右展示正常请求的判断过程。

```mermaid
flowchart LR
    A[域名请求] --> B{按顺序匹配域名}
    B -->|广告或命中 UDP 443 拦截| X[拦截]
    B -->|国内或手动直连| D[直连]
    B -->|境外或手动代理| P[代理]
    B -->|未命中| E[按 DNS 设置经代理 DoH 预解析]
    E --> F{匹配 IP 规则}
    F -->|国内或局域网等直连 IP| D
    F -->|其余流量| P
```

### DNS 怎么设置？（电脑版 v2rayN）

普通用户保持 v2rayN 的「简易 DNS」即可，不必启用自定义 DNS。在「DNS 基础设置」中核对以下两项：

| 设置 | 参考值 |
| --- | --- |
| 直连 DNS | `https://dns.alidns.com/dns-query` |
| 远程 DNS（经代理出站） | `https://cloudflare-dns.com/dns-query` |
| Bootstrap DNS | `119.29.29.29` |

已知直连域名使用国内解析，代理流量与未知域名按客户端和内核的实际配置使用远程解析。仓库 `v2rayN/` 下的 DNS JSON 仅供手动配置参考，不是必须导入的文件。使用 sing-box 自定义 DNS 时，还需核对客户端的出站 DNS 解析器设置。

### DNS 自检

连接后可用 [BrowserLeaks](https://browserleaks.com/dns)、[ipleak.net](https://ipleak.net) 和 [DNS Leak Test](https://www.dnsleaktest.com) 检查当前浏览器查询是否符合预期。需要确认实际远程解析走代理，不能单凭检测网站未显示本地运营商就判定所有 DNS 请求都没有泄漏。

<details>
<summary><strong>查看完整规则匹配顺序（智能分流）</strong></summary>

### 规则匹配顺序（Pro-v12-智能分流 21 条）
规则从上到下依次匹配，先命中先执行：

1. **BT 直连与广告拦截**：`bittorrent` 协议直连（P2P 不走代理）→ `geosite:category-ads-all`（广告）
2. **直连（域名）**：`geosite:private`（局域网） → 手动直连 → 中国公共 DNS 域名 → 游戏下载与国内游戏（`geosite:category-game-platforms-download`、`geosite:category-games-cn`、国外游戏的中国端点 `geosite:category-games-!cn@cn`）
3. **UDP 443 选择性拦截**：国内域名（`geosite:cn`、`geosite:tld-cn`、`geosite:apple-cn`）的 UDP 443 直连放行，其余 UDP 443 拦下，逼境外 QUIC 回落 TCP 走代理
4. **代理（手动、Google、AI 与国外游戏）**：手动代理 → `geosite:google`、`geosite:category-ai-!cn`、`geosite:category-games-!cn` 全部走代理（排在 `geosite:cn` 之前，因为 `geosite:cn` 里本身就有 Google 与部分 AI、国外游戏域名，放后面会被截胡走直连）
5. **直连（国内域名）**：`geosite:cn` → `geosite:tld-cn`（`.cn`） → `geosite:apple-cn`
6. **代理（境外域名）**：`geosite:geolocation-!cn`
7. **直连（IP）**：`geoip:private`（局域网） → 中国公共 DNS（35 个 IP） → **`geoip:cn`**（未知域名走到这里才触发解析）
8. **兜底**：其余全部走代理（`0-65535` TCP/UDP）

</details>

## 更新规则

- **Geo 数据（`.dat` / `.srs`）**：仓库每日北京时间 09:07 计划检查上游，有变化才更新产物。电脑版 v2rayN 按照前面设置的 24 小时间隔更新，也可以通过「帮助 → 检查更新」手动更新；安卓版 v2rayNG 在「资源文件」页面点右上角云朵图标更新。
- **路由模板**：手动规则或模板更新后，电脑版需要重新「一键导入规则集」并切换到最新的路由预设，安卓版 v2rayNG 重新复制智能分流整段导入一遍。Geo 自动更新不会自动重导模板。

如果更新失败，先检查 GitHub 访问和代理节点，再查看 [每日构建](https://github.com/johnnyliat/v2ray-rules-dat-enhanced/actions/workflows/build.yml) 状态。不必删除已经可用的规则。

## 按自己的习惯定制

这个仓库按我自己的使用需求整理，已经可以直接用于日常分流。如果你有不同的访问习惯、代理范围或广告拦截需求，欢迎 Fork 一份自己维护，也可以让 AI 在你的 Fork 中协助修改。

| 文件 | 修改内容 |
| --- | --- |
| [`custom-direct.txt`](custom-direct.txt) | 智能分流的手动直连规则 |
| [`custom-proxy.txt`](custom-proxy.txt) | 智能分流的手动代理规则 |
| [`custom-block.txt`](custom-block.txt) | 三套路由的额外拦截规则 |

每行一条，例如 `domain:example.com`，或者上游已存在的 `geosite:` 分类。不要把同一目标放进冲突的策略文件。生成的 JSON 不需要手工修改。

Fork 后记得把模板生成器、验证脚本、工作流中的固定仓库地址以及客户端的三个来源一并改成自己的仓库，启用 Actions，完成首轮构建并确认 Release 和 `release` 分支上的数据可用。否则即使 Fork 成功，也可能继续引用这里的规则。

## 使用边界与常见问题

- 导入后没有变化：电脑版 v2rayN 检查主界面底部的「路由」是否真的选中了智能分流，同时核对两个域名解析策略；安卓版 v2rayNG 规则列表没变说明没导入进去，重新复制整段再导入一次。
- 冷门国内网站速度不理想：境外 DoH 解析得到的国内 CDN 不一定是当前宽带最快的节点。
- 节点不可用：已知直连域名通常不依赖代理，但未知域名可能因为远程 DoH 无法访问而解析失败。
- 个别应用异常：检查广告拦截、QUIC 与客户端接管范围；浏览器或 App 自带 DoH 可能不受当前分流控制。
- sing-box TUN（旧版 TUN 保护）兼容：v2rayN 翻译 sing-box 配置时，带域名名单的拦截规则会被转成 DNS 拦截并丢掉 UDP/端口条件，所以本仓库只在广告与手动拦截使用域名拦截；Fork 定制 `custom-block.txt` 时只放纯域名，不要写带端口或协议的拦截规则。
- 安卓版 v2rayNG：可以复制导入智能分流规则，步骤见上方「安卓版 v2rayNG 使用方法（智能分流）」。

问题反馈欢迎提交 [Issues](https://github.com/johnnyliat/v2ray-rules-dat-enhanced/issues)，附客户端版本、内核、路由预设、问题域名及脱敏日志即可。

<details>
<summary><strong>技术架构、自动化检查与仓库结构</strong></summary>

上游 Loyalsoldier DAT 原样同步，额外规则由路由模板补充，并转换出同源的 sing-box SRS 数据。外部名单的交叉比对仅生成报告，不会自动并入 DAT。

```mermaid
flowchart LR
    A[上游 DAT 与手动规则] --> B[哈希核对与交叉比对]
    B --> C{有变化？}
    C -->|无| D[跳过发布]
    C -->|有| E[生成模板与转换 SRS]
    E --> F[双核心检查与回归验证]
    F --> G[更新 release 分支与 Release]
```

- **构建频率**：`.github/workflows/build.yml` 每天 **09:07（北京时间）** 定时运行，上游有更新才发版，无变化自动跳过；只保留最近 10 个 Release，防止仓库臃肿。
- **发布前门禁**：
  - **双核心实测**：下载锁定版本的真实 `Xray` 与 `sing-box` 二进制（校验官方 `.dgst` / SHA256），跑通三套路由配置检查、`sing-box` 实际启动冒烟测试，以及具体域名/IP 的路由锚点断言（`tests/anchors.json`）。
  - **防上游翻车**：`check_category_counts.py` 逐条核对被减条目是否仍由新版覆盖承接，真正无人承接的丢失同时超过 10 条且超过旧版 0.1% 才拦；使用中的分类归零或消失即失败；扩张只提示。
  - **结构守卫**：构建时静态校验拦截规则不带域名名单（广告/手动除外）、无重复无条件拦截、局域网直连排在无条件拦截之前，防止 sing-box TUN 下 DNS 误杀与死规则复发。
  - **外部交叉验证**：每次构建拉取 `v2fly`、`felixonmars`、`ACL4SSR` 三张表对比缺口，输出至 [`crosscheck-report.md`](crosscheck-report.md) 供人工参考，不盲目自动合并。
- **持续巡检**：`health.yml` 每周一 10:00 用零依赖脚本 `verify_release.py` 对线上所有下载链接、`manifest.json` 和核心可用性做独立复核；`keepalive.yml` 防止仓库长期无提交导致定时任务被 GitHub 停用。

### 仓库结构速览

| 路径 | 说明 |
|---|---|
| `v2rayN/template.json`、`whitelist.json`、`global.json`、`blacklist.json` | 路由模板与三套预设（由脚本生成，勿手改） |
| `custom-direct.txt`、`custom-proxy.txt`、`custom-block.txt` | 手动增补规则的唯一源头，改完自动重编并递增模板版本 |
| `scripts/` | 路由生成、核心校验、锚点测试、防缩水守卫与独立验证脚本 |
| `sources.txt` | 构建依赖的全部上游地址白名单 |

更多维护细节见 [架构说明](docs/ARCHITECTURE.md) 与 [测试记录](docs/test-results/README.md)。

</details>

## 相关项目与致谢

苹果手机上使用 Shadowrocket 的朋友，可以看看配套的 [Shadowrocket 懒人配置 · DNS 国内外分流](https://github.com/johnnyliat/shadowrocket-lazy-dns-split)，也是按相近的日常使用需求维护的规则。

<details>
<summary>上游数据来源与许可证</summary>

- **Geo 数据**：[Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat)（GPL-3.0），整合了 v2fly/domain-list-community、felixonmars/dnsmasq-china-list、gfwlist、AdGuard/EasyList、MaxMind GeoLite2、IPIP.net、gaoyifan/china-operator-ip 等。
- **转换与模板参考**：[runetfreedom/geodat2srs](https://github.com/runetfreedom/geodat2srs)（GPL-3.0）、[2dust/v2rayN](https://github.com/2dust/v2rayN)（GPL-3.0）。
- **本仓库原创脚本与文档**：基于 [MIT License](LICENSE) 开源；衍生 `.dat` / `.srs` 数据仍遵循上游各自许可证。

</details>

本项目链接认可 [LINUX DO](https://linux.do)、[NodeSeek](https://www.nodeseek.com/)、[NodeLoc](https://www.nodeloc.com/)、[SB](https://sb.sb/) 社区，并在社区分享与交流。

相关项目：[VPS搭子](https://github.com/johnnyliat/vpsdazi) · [Shadowrocket 懒人配置 · DNS 分流](https://github.com/johnnyliat/shadowrocket-lazy-dns-split) · [v2rayN-DNS-Fix](https://github.com/johnnyliat/v2rayN-DNS-Fix) · [IP-Checkup](https://github.com/johnnyliat/IP-Checkup)
