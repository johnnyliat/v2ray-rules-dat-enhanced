#!/usr/bin/env python3
"""O2 锚点断言：用最小 Xray 配置跑真实流量，按 access log 逐条断言出站。

做法：取 v2rayN/whitelist.json（或 blacklist.json）的规则 +
dns_v2ray_normal.json 拼最小 Xray 测试配置（SOCKS 入站，
proxy/direct/block 三个出站，resolve_to 的域名写进 dns.hosts
固定解析），启动 Xray，对每条锚点用 curl 经 SOCKS5 发真实请求，
读 Xray access log 断言出站与 expect 一致；block 锚点断言连接
被拒且日志里是 block；一条不符即退出非零并打印是哪条。

断言依据是 access log，不是 curl 的退出码：沙箱里 HTTP 经常被
中间设备改写（实测 curl 常报 HTTP/0.9 之类），但 Xray 的路由
判定仍会如实写进日志；反过来，只看 curl 通不通会误判。

bittorrent 锚点（kind=bittorrent）：
  先做静态断言——blacklist.json 首条规则必须是 protocol 为
  bittorrent、outboundTag 为 direct 的规则；没有这条规则，活
  探针毫无意义（流量只会落到兜底直连，看起来“通过”却是假的，
  测不出规则本身在不在），所以静态断言不过就直接失败。
  静态通过后，再尝试一次活握手探测（经 SOCKS 发
  \\x13BitTorrent protocol 握手，到一个本地监听端口），只作佐证：
  沙箱里握手探测不稳定（本机实测 HTTP 都会被改写），探不到
  明确结论时降级为静态断言的结果，并打印降级原因。注意 access
  log 只写出站 tag、写不出命中了哪条规则，所以活探针永远只能
  佐证、不能替代静态断言。

udp443 锚点（kind=udp443）：
  经 SOCKS5 UDP ASSOCIATE 向目标域名 443 端口发一个 UDP 包，
  从 access log 断言 udp:域名:443 的出站 tag。断言只看日志、
  不等回包：block 出站会丢包、无回包，direct 的回包也不可靠
  （对方未必回），等回包只会把判定拖进超时。载荷不要求是合法
  QUIC——路由判定在发包时就完成并写进日志。

用法：
  python3 scripts/check_anchors.py --xray ./tools/xray \
    --asset-dir ./publish --routing whitelist \
    --anchors tests/anchors.json

域名解析策略按路由取自 v2rayN/template.json（唯一源头）：
whitelist 用 IPOnDemand，其余用 AsIs，与模板一致。
"""

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ROUTING_FILES = ("whitelist.json", "global.json", "blacklist.json")

LOG_RE = re.compile(
    r"accepted (tcp|udp):(\S+?):(\d+) \[(direct|proxy|block)\]")


def fail(msg: str) -> None:
    print(f"check_anchors.py: 失败: {msg}", file=sys.stderr)


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"读 {path} 失败: {exc}") from exc


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_port(port: int, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return
        except OSError:
            time.sleep(0.25)
    raise ValueError(f"Xray {timeout} 秒内未在 127.0.0.1:{port} 上监听")


def load_template_strategies(repo: Path) -> dict[str, str]:
    """从 v2rayN/template.json 读各预设的 domainStrategy：{路由文件名: 策略}。

    三套路由的策略以 template.json 为唯一源头，不在脚本里手写
    第二份；读不到或对不上 ROUTING_FILES 即失败（fail-closed）。
    """
    template = load_json(repo / "v2rayN" / "template.json")
    items = template.get("routingItems")
    if not isinstance(items, list):
        raise ValueError("template.json: routingItems 不是数组")
    by_file: dict[str, str] = {}
    for item in items:
        url = item.get("url", "")
        fname = url.rsplit("/", 1)[-1] if "/" in url else ""
        strategy = item.get("domainStrategy")
        if not fname or strategy not in ("IPOnDemand", "IPIfNonMatch",
                                         "AsIs"):
            raise ValueError(f"template.json: 路由项不完整或策略非法: {item!r}")
        by_file[fname] = strategy
    for name in ROUTING_FILES:
        if name not in by_file:
            raise ValueError(f"template.json: 缺少 {name} 对应的路由项")
    return by_file


def build_config(repo: Path, routing_name: str, work_dir: Path,
                 port: int, anchors: list[dict],
                 domain_strategy: str) -> Path:
    rules = load_json(repo / "v2rayN" / f"{routing_name}.json")
    dns = load_json(repo / "v2rayN" / "dns_v2ray_normal.json")
    xray_rules = []
    for rule in rules:
        item = {"outboundTag": rule["outboundTag"]}
        for key in ("domain", "ip", "port", "network", "protocol"):
            if key in rule:
                item[key] = rule[key]
        xray_rules.append(item)
    # resolve_to 的域名固定解析：只影响解析结果，不影响域名规则判定。
    hosts = dict(dns.get("hosts", {}))
    for anchor in anchors:
        if anchor.get("resolve_to"):
            hosts[anchor["domain"]] = anchor["resolve_to"]
    dns = dict(dns)
    dns["hosts"] = hosts
    config = {
        "log": {"loglevel": "warning",
                "access": str(work_dir / "access.log")},
        "inbounds": [
            {
                "port": port,
                "listen": "127.0.0.1",
                "protocol": "socks",
                "settings": {"udp": True},
            }
        ],
        "outbounds": [
            {"tag": "proxy", "protocol": "freedom"},
            {"tag": "direct", "protocol": "freedom"},
            {"tag": "block", "protocol": "blackhole"},
        ],
        "routing": {"domainStrategy": domain_strategy, "rules": xray_rules},
        "dns": dns,
    }
    path = work_dir / f"xray-anchors-{routing_name}.json"
    path.write_text(json.dumps(config, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    return path


def read_new_lines(log_path: Path, offset: int) -> tuple[list[str], int]:
    if not log_path.is_file():
        return [], offset
    data = log_path.read_bytes()
    new = data[offset:]
    return (new.decode("utf-8", errors="replace").splitlines(),
            len(data))


def find_outbound(lines: list[str], host: str) -> str | None:
    """在新增日志行里找该目标的出站 tag；有多行取最后一行。"""
    found = None
    for line in lines:
        m = LOG_RE.search(line)
        if m and m.group(2).lower() == host.lower():
            found = m.group(4)
    return found


def find_outbound_udp(lines: list[str], host: str,
                      port: int) -> str | None:
    """在新增日志行里找该目标域名 UDP+端口的出站 tag；取最后一行。

    udp443 锚点专用：同一域名可能有 TCP 记录（域名锚点），
    必须按协议+端口过滤，避免串到别的探针的日志行。
    """
    found = None
    for line in lines:
        m = LOG_RE.search(line)
        if (m and m.group(1) == "udp"
                and m.group(2).lower() == host.lower()
                and int(m.group(3)) == port):
            found = m.group(4)
    return found


def find_outbound_port(lines: list[str], host: str,
                       port: int) -> str | None:
    """在新增日志行里找该目标域名+端口的出站 tag；有多行取最后一行。

    udp443 锚点专用：同一域名可能先有 TCP 记录（如域名锚点），
    必须按端口过滤，避免串到别的探针的日志行。
    """
    found = None
    for line in lines:
        m = LOG_RE.search(line)
        if (m and m.group(1).lower() == host.lower()
                and int(m.group(2)) == port):
            found = m.group(3)
    return found


def probe_domain(port: int, host: str, use_hostname: bool = True) -> int:
    """经 SOCKS 发一次真实请求；只关心 Xray 日志，退出码不作断言。"""
    socks_opt = "--socks5-hostname" if use_hostname else "--socks5"
    proc = subprocess.run(
        ["curl", "-sS", socks_opt, f"127.0.0.1:{port}",
         "--max-time", "15", "-o", "/dev/null", f"http://{host}/"],
        capture_output=True, text=True, timeout=30)
    return proc.returncode


def socks5_connect_via_xray(port: int, dest_host: str, dest_port: int,
                            timeout: float = 10.0) -> socket.socket:
    """最小 SOCKS5 客户端（无认证），连上 Xray 再 CONNECT 到目标。"""
    s = socket.create_connection(("127.0.0.1", port), timeout=timeout)
    s.sendall(b"\x05\x01\x00")
    resp = s.recv(2)
    if len(resp) != 2 or resp[0] != 5 or resp[1] != 0:
        s.close()
        raise ValueError(f"SOCKS5 握手失败，Xray 回复: {resp!r}")
    host_b = dest_host.encode("utf-8")
    req = (b"\x05\x01\x00\x03" + bytes([len(host_b)]) + host_b
           + dest_port.to_bytes(2, "big"))
    s.sendall(req)
    resp = s.recv(10)
    if len(resp) < 2 or resp[1] != 0:
        s.close()
        raise ValueError(f"SOCKS5 CONNECT 失败，Xray 回复: {resp!r}")
    return s


def probe_udp443(port: int, host: str) -> None:
    """经 SOCKS5 UDP ASSOCIATE 向 host:443 发一个 UDP 包。

    只发包、不等回包：block 出站丢包无回包，direct 回包也不可靠，
    断言只看 access log 的出站 tag。载荷不要求是合法 QUIC，
    路由判定在发包时完成。TCP 控制连接在发包期间必须保持打开，
    关掉它 UDP 关联随之终止。
    """
    ctrl = socket.create_connection(("127.0.0.1", port), timeout=10)
    try:
        ctrl.sendall(b"\x05\x01\x00")
        resp = ctrl.recv(2)
        if len(resp) != 2 or resp[0] != 5 or resp[1] != 0:
            raise ValueError(f"SOCKS5 握手失败，Xray 回复: {resp!r}")
        # UDP ASSOCIATE：CMD=3，DST 填 0.0.0.0:0（RFC 1928 允许）。
        ctrl.sendall(b"\x05\x03\x00\x01\x00\x00\x00\x00\x00\x00")
        resp = ctrl.recv(10)
        if len(resp) < 10 or resp[1] != 0 or resp[3] != 1:
            raise ValueError(f"SOCKS5 UDP ASSOCIATE 失败，Xray 回复: {resp!r}")
        relay_addr = socket.inet_ntoa(resp[4:8])
        relay_port = int.from_bytes(resp[8:10], "big")
        if relay_addr == "0.0.0.0":
            relay_addr = "127.0.0.1"
        host_b = host.encode("utf-8")
        # SOCKS5 UDP 封装：RSV(2) + FRAG(1) + ATYP=域名(1) + 长度(1)
        # + 域名 + 端口(2) + 载荷。
        packet = (b"\x00\x00\x00\x03" + bytes([len(host_b)]) + host_b
                  + (443).to_bytes(2, "big") + b"\x00" * 16)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
            udp.settimeout(5)
            # connect + send 而不是 sendto：沙箱环境拦截 sendto
            # （EPERM），connect 后 send 正常；CI 环境两者都可，
            # connect 写法两边都通。
            udp.connect((relay_addr, relay_port))
            udp.send(packet)
            # 稍等 Xray 完成路由判定并写日志，再关控制连接。
            time.sleep(0.5)
    finally:
        ctrl.close()


def probe_bittorrent_live(port: int, log_path: Path,
                          offset: int) -> str | None:
    """发一个 BitTorrent 握手经 SOCKS，返回日志里的出站 tag。

    在本机开一个监听端口当“对端”，只为让 Xray 把连接建起来、
    把路由判定写进日志；握手内容本身不求对方回应。
    探不到明确结论时返回 None（调用方降级为静态断言）。
    """
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    listener.settimeout(10)
    listen_port = listener.getsockname()[1]
    try:
        sock = socks5_connect_via_xray(port, "127.0.0.1", listen_port)
        try:
            handshake = (b"\x13BitTorrent protocol" + b"\x00" * 8
                         + b"\x11" * 20 + b"\x22" * 20)
            sock.sendall(handshake)
            time.sleep(0.5)
        finally:
            sock.close()
        try:
            conn, _ = listener.accept()
            conn.close()
        except OSError:
            pass
    except (OSError, ValueError) as exc:
        print(f"  bittorrent 活探针未完成（沙箱不稳定，降级为静态断言）: {exc}")
        return None
    finally:
        listener.close()
    time.sleep(0.5)
    lines, _ = read_new_lines(log_path, offset)
    return find_outbound(lines, "127.0.0.1")


def check_bittorrent_anchor(anchor: dict, repo: Path, port: int,
                            log_path: Path) -> tuple[bool, str]:
    """bittorrent 锚点：静态断言为主，活探针为佐证。返回 (通过, 说明)。"""
    rules = load_json(repo / "v2rayN" / "blacklist.json")
    if not rules:
        return False, "blacklist.json 为空，没有任何规则"
    first = rules[0]
    proto = first.get("protocol")
    protos = proto if isinstance(proto, list) else [proto]
    if "bittorrent" not in protos or first.get("outboundTag") != "direct":
        return False, (
            "blacklist.json 首条规则不是 bittorrent 协议直连："
            f"首条为 {first!r}；按架构 §3.2 黑名单顺序，"
            "bittorrent 直连必须是第一条，否则该锚点无法成立")
    msg = "静态断言通过：blacklist.json 首条为 bittorrent 协议直连"
    offset = log_path.stat().st_size if log_path.is_file() else 0
    tag = probe_bittorrent_live(port, log_path, offset)
    if tag is None:
        return True, msg + "；活探针未完成，已按注释降级为静态断言"
    if tag != anchor["expect"]:
        return False, (msg + f"；但活探针日志显示出站为 {tag}，"
                       f"期望 {anchor['expect']}")
    return True, msg + f"；活探针佐证：日志出站为 {tag}"


def main() -> int:
    parser = argparse.ArgumentParser(description="锚点断言：真实流量验分流")
    parser.add_argument("--repo", default=str(ROOT))
    parser.add_argument("--xray", default=None,
                        help="Xray 可执行文件（默认 <repo>/tools/xray）")
    parser.add_argument("--asset-dir", default=None,
                        help="geo dat 目录（默认 <repo>/publish）")
    parser.add_argument("--routing", default="whitelist",
                        choices=["whitelist", "global", "blacklist"])
    parser.add_argument("--anchors", default=None,
                        help="锚点文件（默认 <repo>/tests/anchors.json）")
    parser.add_argument("--work-dir", default=None,
                        help="测试配置与日志目录（默认 <repo>/tmp/anchors）")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    xray_bin = Path(args.xray) if args.xray else repo / "tools" / "xray"
    asset_dir = (Path(args.asset_dir) if args.asset_dir
                 else repo / "publish")
    anchors_path = (Path(args.anchors) if args.anchors
                    else repo / "tests" / "anchors.json")
    work_dir = (Path(args.work_dir) if args.work_dir
                else repo / "tmp" / "anchors")
    work_dir.mkdir(parents=True, exist_ok=True)

    try:
        if not xray_bin.is_file():
            raise ValueError(f"找不到 Xray 可执行文件: {xray_bin}")
        for needed in (asset_dir / "geoip.dat", asset_dir / "geosite.dat"):
            if not needed.is_file():
                raise ValueError(f"缺失 Geo 文件: {needed}（先下载上游 dat）")
        anchors_all = load_json(anchors_path)
        if isinstance(anchors_all, dict):
            anchors_all = anchors_all["anchors"]
        anchors = [a for a in anchors_all
                   if a.get("routing", "whitelist") == args.routing]
        if not anchors:
            raise ValueError(
                f"{anchors_path} 里没有 routing={args.routing} 的锚点")
        strategies = load_template_strategies(repo)
        domain_strategy = strategies[f"{args.routing}.json"]

        port = free_port()
        cfg = build_config(repo, args.routing, work_dir, port, anchors,
                           domain_strategy)
        env = dict(os.environ)
        env["XRAY_LOCATION_ASSET"] = str(asset_dir.resolve())
        log_path = work_dir / "access.log"
        if log_path.is_file():
            log_path.unlink()
        proc = subprocess.Popen(
            [str(xray_bin), "run", "-c", str(cfg)],
            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        failures: list[str] = []
        try:
            wait_port(port)
            for anchor in anchors:
                domain = anchor["domain"]
                expect = anchor["expect"]
                kind = anchor.get("kind", "domain")
                if kind == "bittorrent":
                    ok, detail = check_bittorrent_anchor(
                        anchor, repo, port, log_path)
                    print(f"[{'PASS' if ok else 'FAIL'}] bittorrent "
                          f"expect={expect}: {detail}")
                    if not ok:
                        failures.append(f"bittorrent: {detail}")
                    continue
                offset = (log_path.stat().st_size
                          if log_path.is_file() else 0)
                if kind == "udp443":
                    # UDP443 锚点：发一个 UDP 包，只看日志 tag，
                    # 不等回包（block 丢包、direct 回包不可靠）。
                    label = f"{domain} UDP443 expect={expect}"
                    try:
                        probe_udp443(port, domain)
                    except (OSError, ValueError) as exc:
                        failures.append(f"{label}: UDP 探针失败: {exc}")
                        print(f"[FAIL] {label}: UDP 探针失败: {exc}")
                        continue
                    time.sleep(0.5)
                    lines, _ = read_new_lines(log_path, offset)
                    tag = find_outbound_udp(lines, domain, 443)
                    if tag is None:
                        failures.append(
                            f"{label}: 日志里没找到 udp:{domain}:443 的记录")
                        print(f"[FAIL] {label}: "
                              f"日志里没找到 udp:{domain}:443 的记录")
                    elif tag != expect:
                        failures.append(f"{label}: 实际出站 {tag}")
                        print(f"[FAIL] {label}: 实际出站 {tag}")
                    else:
                        print(f"[PASS] {label}: 实际出站 {tag}")
                    continue
                rc = probe_domain(port, domain,
                                  use_hostname=(kind != "ip"))
                time.sleep(0.3)
                lines, _ = read_new_lines(log_path, offset)
                tag = find_outbound(lines, domain)
                label = (f"{domain} expect={expect}")
                if tag is None:
                    failures.append(f"{label}: 日志里没找到该目标的记录")
                    print(f"[FAIL] {label}: 日志里没找到该目标的记录")
                    continue
                if kind == "block":
                    # block 锚点：连接必须被拒（curl 非零），且日志是 block。
                    if rc == 0:
                        failures.append(
                            f"{label}: 日志是 block，但 curl 居然成功了")
                        print(f"[FAIL] {label}: 日志是 block，"
                              "但 curl 居然成功了")
                        continue
                if tag != expect:
                    failures.append(
                        f"{label}: 实际出站 {tag}")
                    print(f"[FAIL] {label}: 实际出站 {tag}")
                else:
                    print(f"[PASS] {label}: 实际出站 {tag}")
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(timeout=10)
            if proc.returncode not in (0, None, -15):
                failures.append(f"Xray 进程异常退出（退出码 {proc.returncode}）")

        if failures:
            print(f"check_anchors.py: {args.routing} 锚点 "
                  f"{len(failures)} 条不符：")
            for item in failures:
                print(f"  - {item}")
            return 1
        print(f"check_anchors.py: {args.routing} 锚点全部通过 "
              f"（{len(anchors)} 条）")
        return 0
    except ValueError as exc:
        fail(str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
