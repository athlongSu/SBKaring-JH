import json
import os
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from extractor import parse_source
from tester import batch_test

SOURCES = [
    "https://raw.githubusercontent.com/OgdenThomas/freesub/refs/heads/main/output/singbox.json",
    "https://raw.githubusercontent.com/snakem982/proxypool/main/source/sing-box-2.json",
    "https://raw.githubusercontent.com/LeilaoMi/AutoMergePublicNodes-Optimized/main/output/verified.json",
]

MAX_NODES = 80
PREFERRED_PORTS = {443, 8443, 2096, 2087, 2083, 2053}
TYPE_BONUS = {"vless": 30, "trojan": 25, "hysteria2": 20, "vmess": 15, "shadowsocks": 10}


def fetch_source(url: str) -> str | None:
    import requests
    try:
        r = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "singbox-sub-aggregator/1.0"},
        )
        r.raise_for_status()
        return r.text
    except Exception as e:
        print(f"[skip] {url} -> {e}")
        return None


def fingerprint(node: dict) -> str:
    credential = node.get("uuid") or node.get("password") or ""
    key = (
        f"{node.get('type')}|{node.get('server')}|"
        f"{node.get('server_port')}|{credential}"
    )
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def deduplicate(nodes: list) -> list:
    seen, unique = set(), []
    for n in nodes:
        fp = fingerprint(n)
        if fp in seen:
            continue
        seen.add(fp)
        unique.append(n)
    return unique


def score_node(n: dict) -> int:
    try:
        port = int(n.get("server_port", 0))
    except Exception:
        port = 0
    port_bonus = 100 if port in PREFERRED_PORTS else 0
    tls_enabled = bool((n.get("tls") or {}).get("enabled"))
    tls_bonus = 50 if tls_enabled else 0
    type_bonus = TYPE_BONUS.get(n.get("type"), 0)
    return port_bonus + tls_bonus + type_bonus


def clean_node(n: dict) -> dict:
    keep = {
        "type", "tag", "server", "server_port", "server_ports",
        "uuid", "password", "method", "security", "alter_id",
        "flow", "packet_encoding", "tls", "transport",
        "obfs", "auth", "up_mbps", "down_mbps",
    }
    return {k: v for k, v in n.items() if k in keep and v is not None}


def inject_template(nodes: list, template_path: Path, output_path: Path):
    template = template_path.read_text(encoding="utf-8")

    outbounds, tags = [], []
    for i, raw in enumerate(nodes):
        ob = clean_node(raw)
        ob["tag"] = f"proxy-{i:02d}"
        outbounds.append(ob)
        tags.append(ob["tag"])

    nodes_json = ",\n    ".join(
        json.dumps(o, ensure_ascii=False) for o in outbounds
    )
    tags_json = json.dumps(tags, ensure_ascii=False)

    rendered = (
        template
        .replace("{{NODES}}", nodes_json)
        .replace("{{PROXY_TAGS}}", tags_json)
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered, encoding="utf-8")
    print(f"config written: {output_path} ({len(outbounds)} nodes + urltest group)")

    # 默认不把完整配置打印到公开 Actions 日志，避免节点凭证进入日志。
    # 如确实需要日志输出，可设置 PRINT_CONFIG=1。
    if os.environ.get("PRINT_CONFIG") == "1":
        print(rendered)


def main():
    template_path = Path("templates/singbox_template.json")
    output_path = Path("output/singbox.json")

    all_nodes = []
    for url in SOURCES:
        text = fetch_source(url)
        if not text:
            continue
        nodes = parse_source(text)
        print(f"  {url.split('/')[-1]}: {len(nodes)} proxy outbounds")
        all_nodes.extend(nodes)

    if not all_nodes:
        raise SystemExit("no proxy outbounds extracted from any source")

    unique = deduplicate(all_nodes)
    print(f"unique after dedup: {len(unique)}")

    alive = batch_test(unique, workers=48, timeout=3.0)
    print(f"alive after TCP test: {len(alive)}")
    if not alive:
        raise SystemExit("no alive nodes")

    alive.sort(key=score_node, reverse=True)
    selected = alive[:MAX_NODES]
    print(f"selected top {len(selected)} nodes")

    inject_template(selected, template_path, output_path)


if __name__ == "__main__":
    main()