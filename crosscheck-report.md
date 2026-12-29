# 上游交叉验证报告

生成时间：2026-12-29 12:52 UTC；geosite.dat SHA256：`ec84273c9e8512618f0d0afd3b582034b35748b64d903990ba48eb7e9af694dd`。
来源版本：v2fly-geolocation-cn=f7a4fa5da147bc20b22acc246d5c96f7f34d1dbe felixonmars-accelerated-domains=cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f acl4ssr-chinadomain=9b129320b0adcafac15ac844e8991aebdeb0b54a
三张外部国内域名表对照 Loyalsoldier `geosite:cn` / `tld-cn`：
在外部表里、但上游没覆盖的叫缺口。**缺口只报告、不自动采纳**，
是否加进 `custom-direct.txt` 由 li 定。

## 缺口统计

| 来源 | 解析域名数 | 缺口数 |
|---|---:|---:|
| v2fly-geolocation-cn | 1765 | 26 |
| felixonmars-accelerated-domains | 107611 | 39 |
| acl4ssr-chinadomain | 617 | 86 |

三表合计缺口（去重）：**150** 个。
按出现在几张表里分：0 个在三张表里都有，1 个在两张表里，149 个只在一张表里。

## 来源版本

本次实际取到的三张外部表的最近提交（只记录，不锁定版本；
API 查询与文件下载之间若上游刚好有新提交，记录的 SHA 可能
比下载内容新一个提交）。

| 来源 | 文件路径 | 最近提交 |
|---|---|---|
| v2fly-geolocation-cn | v2fly/domain-list-community 的 data/geolocation-cn | `f7a4fa5da147bc20b22acc246d5c96f7f34d1dbe` |
| felixonmars-accelerated-domains | felixonmars/dnsmasq-china-list 的 accelerated-domains.china.conf | `cec9ce1eb38bc8feced1282cf494a82e4e8b1e5f` |
| acl4ssr-chinadomain | ACL4SSR/ACL4SSR 的 Clash/ChinaDomain.list | `9b129320b0adcafac15ac844e8991aebdeb0b54a` |

## 缺口例子（前 50 个，按出现来源数、再按字母排序）

| 域名 | 来源数 | 来源 |
|---|---:|---|
| mengtuoshi.wang | 2 | felixonmars-accelerated-domains, v2fly-geolocation-cn |
| 123cha.com | 1 | felixonmars-accelerated-domains |
| 95081.com | 1 | felixonmars-accelerated-domains |
| abercrombie.com | 1 | acl4ssr-chinadomain |
| acfun.tv | 1 | acl4ssr-chinadomain |
| airasia.com | 1 | felixonmars-accelerated-domains |
| algocasts.io | 1 | acl4ssr-chinadomain |
| awstme.top | 1 | v2fly-geolocation-cn |
| bdcat.top | 1 | v2fly-geolocation-cn |
| biquge.com | 1 | acl4ssr-chinadomain |
| busytrade.com | 1 | felixonmars-accelerated-domains |
| bvmlt.top | 1 | v2fly-geolocation-cn |
| cddyjy.com | 1 | v2fly-geolocation-cn |
| cdnjsp.wang | 1 | felixonmars-accelerated-domains |
| cdut.top | 1 | v2fly-geolocation-cn |
| cfeng.wang | 1 | felixonmars-accelerated-domains |
| cgsan.com | 1 | v2fly-geolocation-cn |
| chaipip.com | 1 | acl4ssr-chinadomain |
| chinaplay.store | 1 | acl4ssr-chinadomain |
| cloudxns.net | 1 | acl4ssr-chinadomain |
| cm.steampowered.com | 1 | acl4ssr-chinadomain |
| cn.download.nvidia.com | 1 | acl4ssr-chinadomain |
| cn163.net | 1 | acl4ssr-chinadomain |
| cnbetacdn.com | 1 | felixonmars-accelerated-domains |
| codeloop.top | 1 | v2fly-geolocation-cn |
| cydiabc.top | 1 | v2fly-geolocation-cn |
| dilidili.wang | 1 | acl4ssr-chinadomain |
| dospy.wang | 1 | felixonmars-accelerated-domains |
| duanzhihu.com | 1 | felixonmars-accelerated-domains |
| dundun.wang | 1 | felixonmars-accelerated-domains |
| dytt8.net | 1 | acl4ssr-chinadomain |
| edgemonix.top | 1 | v2fly-geolocation-cn |
| element-plus.org | 1 | acl4ssr-chinadomain |
| epicgames.com | 1 | acl4ssr-chinadomain |
| epicgames.dev | 1 | acl4ssr-chinadomain |
| fantasy.tv | 1 | acl4ssr-chinadomain |
| fir.im | 1 | acl4ssr-chinadomain |
| funmob.top | 1 | v2fly-geolocation-cn |
| galaxymacau.com | 1 | felixonmars-accelerated-domains |
| galstars.net | 1 | felixonmars-accelerated-domains |
| geektool.top | 1 | v2fly-geolocation-cn |
| got001.com | 1 | acl4ssr-chinadomain |
| helpshift.com | 1 | acl4ssr-chinadomain |
| hollisterco.com | 1 | acl4ssr-chinadomain |
| hrtsea.com | 1 | acl4ssr-chinadomain |
| imacos.top | 1 | v2fly-geolocation-cn |
| images-amazon.com | 1 | acl4ssr-chinadomain |
| itiger.com | 1 | felixonmars-accelerated-domains |
| ixdzs.com | 1 | acl4ssr-chinadomain |
| jingqu.wang | 1 | felixonmars-accelerated-domains |

## 手动规则覆盖检查

只提醒、不阻塞、不自动删。冗余指上游分类已经给了同样的判定，
手动规则留着也无害；“与上游相反”是手动规则特意翻转了上游判定；
“上游无收录”指两边都没收录，手动规则是唯一判定。

| 手动规则 | 类型 | 结论 | 说明 |
|---|---|---|---|
| domain:taobao.com | 域名条目 | 冗余 | 上游 geosite:cn / tld-cn 已直连，手动规则可留可删 |
| domain:linuxdo.org | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:miuirom.org | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| geosite:ifast | 分类条目 | 上游分类存在 |  |
| domain:nxonearth.com | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:bestcf.fxxk.dedyn.io | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:chaipip.com | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:lizhi.io | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:longbridgehk.com | 域名条目 | 与上游相反 | 上游 geolocation-!cn 走代理，手动规则翻为直连 |
| domain:chinaplay.store | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:letitfly.me | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:galaxymacau.com | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:lebo.top | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:client-download.steampowered.com | 域名条目 | 与上游相反 | 上游 geolocation-!cn 走代理，手动规则翻为直连 |
| domain:client-update.steampowered.com | 域名条目 | 与上游相反 | 上游 geolocation-!cn 走代理，手动规则翻为直连 |
| domain:dl.steam.ksyna.com | 域名条目 | 冗余 | 上游 geosite:cn / tld-cn 已直连，手动规则可留可删 |
| domain:st.dl.pinyuncloud.com | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:steampipe.steamcontent.tnkjmec.com | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:cdn.mileweb.cs.steampowered.com.8686c.com | 域名条目 | 冗余 | 上游 geosite:cn / tld-cn 已直连，手动规则可留可删 |
| domain:pdl.wow.battlenet.com.cn | 域名条目 | 冗余 | 上游 geosite:cn / tld-cn 已直连，手动规则可留可删 |
| domain:steamcdn-a.akamaihd.net | 域名条目 | 与上游相反 | 上游 geolocation-!cn 走代理，手动规则翻为直连 |
| domain:skk.moe | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |
| domain:ip.cn | 域名条目 | 与上游相反 | 上游 geosite:cn / tld-cn 走直连，手动规则翻为代理 |
| geosite:meta | 分类条目 | 上游分类存在 |  |
| geosite:binance | 分类条目 | 上游分类存在 |  |
| domain:chatnode.nf.video | 域名条目 | 与上游相反 | 上游 geosite:cn / tld-cn 走直连，手动规则翻为代理 |
| domain:nn.ci | 域名条目 | 上游无收录 | 上游两边都没收录，手动规则是唯一判定 |

## 方法

域名归一化：小写、去行尾点、去 `full:` / `domain:` 前缀；
行尾 `# 注释`去掉，只取第一个空白分隔的 token；
注释、空行、`include:` 行、正则与关键词条目不计入域名集合。
覆盖判定：域名本身或任一父后缀在上游 Domain 型条目里，或恰好
等于某个 Full 型条目，即算覆盖；上游 Regex 型条目（cn 侧 3 条）无法比对，不参与判定。直连对照用
`geosite:cn` + `tld-cn` 的并集；代理对照用 `geolocation-!cn`。
本次 dat 里 tld-cn 的 Domain 条目有 0 条不在 cn 里。
