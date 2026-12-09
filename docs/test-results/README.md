# Linux 真机测试证据（2026-12-09）

2026-12-09 在 Linux 沙箱里对 v2rayN **7.25.6** 做的真机测试留下的
关键证据。客户端自带内核：Xray **26.10.10**、sing-box **1.14.3**
（与 CI 校验用的 26.11.9 / 1.14.8 不同，升级前须先确认 v2rayN 支持）。
测试用的唯一节点是本机 SOCKS 桥（127.0.0.1:18081），无真实节点、
无密码、无 UUID、无 VPS 地址。

## 文件与证明内容

| 文件 | 证明什么 |
|---|---|
| `REPORT-2026-12-09.md` | 测试总报告（147 行）：结论、方法、未测清单 |
| `generated-xray-v1.json` | v2rayN 生成的 Xray 配置原文（绕过大陆，IPOnDemand）：规则顺序、兜底仍是 `port 0-65535 → proxy` |
| `generated-xray-ipifnonmatch.json` | 同上，Domain strategy 改 IPIfNonMatch 后：兜底没有变成 `ip 0.0.0.0/0`（IPIfNonMatch 已证伪的关键证据） |
| `generated-singbox-v1.json` | v2rayN 生成的 sing-box 配置（全局 AsIs） |
| `generated-singbox-ipondemand.json` | 同上，全局 IPOnDemand：多一条 resolve 规则 |
| `generated-singbox-asis2.json` | 恢复 AsIs 后重生成，与 v1 一字不差（确定性证据） |
| `socks_bridge.py` / `socks-bridge.log` | 测试用的 SOCKS5→HTTP CONNECT 桥与全部出站目标记录（只含公开域名与 Cloudflare/Google IP） |
| `http-mirror.log` | 本地 HTTP 镜像的访问记录（Geo / SRS / 路由取数） |
| `v2rayN.log` | 一次启动日志 |
| `screenshots/shot-main-node.png` | 主界面：节点列表只有本机 SOCKS 桥；Xray 26.10.10 已启动 |
| `screenshots/shot-logpane-vcbeat.png` | 日志窗：IPOnDemand 下 vcbeat / geektool / codeloop 三个未收录国内 IP 域名均走 direct（A/B 实测的关键证据） |
| `screenshots/shot-dns-settings.png` | 简易 DNS 设置：国内 119.29.29.29、远程 Cloudflare DoH；无“第 4 个填写框” |
| `screenshots/shot-import-real.png` | 导入路由规则对话框：三套预设与各自的 Raw 地址 |
| `screenshots/shot-routing.png` | 主界面：新版本提示（Xray v26.11.9、sing-box v1.14.8） |
| `screenshots/shot-tun-settings.png` | 核心类型设置：Socks 走 sing_box，其余协议走 Xray |

## 说明

- 截图只选了 6 张关键界面（原测试共约 140 张，其余未收录）。
- 未测清单（见总报告末尾）：GUI 导入、再导同版本、TUN、真节点、
  双栈、Wi-Fi 切换。
