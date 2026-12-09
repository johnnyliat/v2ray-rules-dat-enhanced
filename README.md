# v2ray-rules-dat-enhanced

v2rayN 增强版中国分流规则：国内直连、境外代理、未知域名探测后分流。
上游只用 [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat)，
每天自动镜像 `geoip.dat` / `geosite.dat`，不从零重建；单仓库同时提供
Geo、sing-box SRS、路由模板与 DNS 模板，Xray 与 sing-box 双内核共用同一套规则。

## 在 v2rayN 里填的四个地址

Geo 文件来源（可选）：

```
https://github.com/johnnyliat/v2ray-rules-dat-enhanced/releases/latest/download/{0}.dat
```

sing-box ruleset 文件来源（可选）：

```
https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/release/sing-box/rule-set-{0}/{1}.srs
```

路由规则集来源（可选）：

```
https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/main/v2rayN/template.json
```

DNS 模板来源（可选，填目录地址，v2rayN 会在后面补 `v2ray.json` / `sing_box.json`）：

```
https://raw.githubusercontent.com/johnnyliat/v2ray-rules-dat-enhanced/main/v2rayN/
```

四个框填完，点更新即可。Geo 更新与订阅更新不会覆盖路由；
只有更新路由规则集时，v2rayN 里本地改的路由才会被模板覆盖。

## 使用

1. v2rayN「设置 → 参数设置」里按上面四个框填好地址，分别更新。
2. 「路由设置」里选「绕过大陆」为主规则（另有「全局代理」「仅被墙代理」可选）。
3. 内核用 Xray 时走 `geoip.dat` / `geosite.dat`；开 TUN 用 sing-box 时
   走 `.srs`，以后切到 sing-box 也不用换仓库。

## 分流：绕过大陆（白名单）

首条命中即执行，`domainStrategy` 为 `IPOnDemand`：
按域名判，没命中需要判 IP 时才解析域名、再按 IP 判一次，最后兜底代理。
注意：不能用 `IPIfNonMatch`——实测证明，最后一条无条件兜底规则
（端口 0-65535）在第一轮就命中，未知域名根本走不到它的第二轮，
`geoip:cn` 那条会变成死规则；`IPOnDemand` 在第一轮就需要判 IP 时
就解析，顺序才生效。俄罗斯 / 伊朗模板同样用 `IPOnDemand`。

| 顺序 | 动作 | 规则 |
| --- | --- | --- |
| 1 | 拦截 | `geosite:category-ads-all` |
| 2 | 拦截 | UDP 443（禁 QUIC） |
| 3–4 | 直连 | 局域网 IP / 域名（`geoip:private`、`geosite:private`） |
| 5 | 直连 | 手动直连（见 `custom-direct.txt`） |
| 6 | 代理 | 手动代理（见 `custom-proxy.txt`） |
| 7–8 | 直连 | 中国公共 DNS 的 IP 与域名 |
| 9–10 | 直连 | `geosite:cn`、`geosite:tld-cn` |
| 11 | 直连 | `geosite:apple-cn`、`geosite:google-cn`（必须在境外代理之前） |
| 12 | 代理 | `geosite:google`、`geosite:geolocation-!cn` |
| 13 | 直连 | `geoip:cn`（未知域名解析后按 IP 判断） |
| 14 | 代理 | 其余全部 |

「全局代理」：广告拦截、局域网直连，其余全部代理。
「仅被墙代理」：`geosite:gfw`、`geosite:greatfire` 与 `geoip:telegram`
走代理，广告拦截、局域网直连，其余全部直连。

## DNS

Xray（`dns_v2ray_normal.json`）：境外域名走 `1.1.1.1` / `dns.google` 的
DoH，要求返回非中国 IP（`expectIPs: geoip:!cn`）；国内、`tld-cn`、
`apple-cn`、`google-cn` 走阿里 `223.5.5.5` 与腾讯 `119.29.29.29`，
要求返回中国 IP 且不回退（`skipFallback: true`）；最后 `8.8.8.8` 兜底。
广告域名在 `hosts` 里指向 `127.0.0.1`。

sing-box（`dns_singbox_normal.json` / `tun_singbox_dns.json`，TUN 与普通
共用同一份，用 sing-box 1.12+ 的新 DNS 格式，旧格式在 1.14 已删）：
境外 `1.1.1.1` 走代理，国内 `223.5.5.5` 走直连，
广告用预定义空成功应答拦截。要求 sing-box ≥ 1.12。

## 手动规则维护

手动直连与手动代理的唯一源头是仓库里的两个文件：

| 文件 | 内容 |
| --- | --- |
| `custom-direct.txt` | 手动直连 6 条 |
| `custom-proxy.txt` | 手动代理 6 条 |

只改这两个文件，提交后由 `scripts/build_routing.py` 重新生成
`v2rayN/whitelist.json` 等路由文件。不要在 v2rayN 界面里改，
拉取模板时会覆盖。生成是确定性的，CI 会校验生成结果与提交文件一致，
不一致即构建失败，旧版保留。

## 自动更新与检查

`build.yml` 每天北京时间 09:07 执行：下载上游最新 dat 并用官方
`.sha256sum` 校验，转 sing-box `.srs`，生成并校验路由 JSON，
发布 Release（`geoip.dat` / `geosite.dat` 及校验文件），
把 dat 与 `sing-box/` 推送到 `release` 分支。只走 GitHub Raw，
不做 CDN 刷新。

`health.yml` 每周一检查全部公开地址可达、全部 JSON 合法。

## 使用边界

本项目降低误分流与不必要的 DNS 暴露，不宣称零泄漏或零误判：

- `IPOnDemand` 的 IP 判断依赖解析结果；CDN 任播、多 IP、
  无域名直连 IP、DNS 污染都可能让个别目标走错出口。
- 中国 IP 不一定代表中国服务，反之亦然；以实际命中规则为准。
- 代理完全不可用时，未知域名可能打不开；已命中直连规则的不受影响。
- 客户端自带 DoH、系统服务、Private Relay 等有各自路径，
  客户端配置不能单独约束全部行为。

## 文件说明

| 文件 | 用途 |
| --- | --- |
| `v2rayN/template.json` | 路由规则集索引（绕过大陆 / 全局代理 / 仅被墙代理） |
| `v2rayN/whitelist.json`、`global.json`、`blacklist.json` | 三套路由规则（由脚本生成） |
| `v2rayN/v2ray.json`、`sing_box.json` | DNS 模板指针 |
| `v2rayN/dns_v2ray_normal.json`、`dns_singbox_normal.json`、`tun_singbox_dns.json` | DNS 模板 |
| `custom-direct.txt`、`custom-proxy.txt` | 手动规则源头 |
| `scripts/build_routing.py` | 路由生成与校验脚本 |
| `.github/workflows/build.yml`、`health.yml` | 每日同步与每周健康检查 |

## 上游与致谢

- [Loyalsoldier/v2ray-rules-dat](https://github.com/Loyalsoldier/v2ray-rules-dat)：Geo 数据唯一上游
- [2dust/v2rayN](https://github.com/2dust/v2rayN)：客户端与模板格式
- [runetfreedom/russia-v2ray-rules-dat](https://github.com/runetfreedom/russia-v2ray-rules-dat) 与
  [runetfreedom/russia-v2ray-custom-routing-list](https://github.com/runetfreedom/russia-v2ray-custom-routing-list)：
  dat + SRS 单仓与模板结构参考；本仓库把两者合为一个仓库
- [runetfreedom/geodat2srs](https://github.com/runetfreedom/geodat2srs)：dat 转 sing-box SRS 工具
- [Chocolate4U/Iran-v2ray-rules](https://github.com/Chocolate4U/Iran-v2ray-rules)：DNS 模板指针格式参考
- [johnan0528/v2ray-rules-dat-1](https://github.com/johnan0528/v2ray-rules-dat-1)：白名单 / 黑名单 / DNS 结构参考

## 许可

本仓库自有脚本与文档按 MIT License 发布，见 `LICENSE`。
上游 `geoip.dat` / `geosite.dat` 及其衍生 `.srs` 的版权与再分发条件
仍以上游项目为准，不因收录于本仓库而自动变成 MIT 许可。
