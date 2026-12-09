import json
from typing import List

PROXY_TYPES = {
    "vless", "vmess", "trojan", "shadowsocks",
    "hysteria2", "tuic", "shadowtls", "anytls",
}


def extract_proxy_outbounds(obj, depth: int = 0) -> List[dict]:
    found = []
    if depth > 8:
        return found

    if isinstance(obj, dict):
        if (
            obj.get("type") in PROXY_TYPES
            and "server" in obj
            and ("server_port" in obj or "server_ports" in obj)
        ):
            found.append(obj)

        for v in obj.values():
            found.extend(extract_proxy_outbounds(v, depth + 1))

    elif isinstance(obj, list):
        for item in obj:
            found.extend(extract_proxy_outbounds(item, depth + 1))

    return found


def parse_source(text: str) -> List[dict]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []

    if isinstance(data, dict) and isinstance(data.get("outbounds"), list):
        direct = [
            o for o in data["outbounds"]
            if isinstance(o, dict) and o.get("type") in PROXY_TYPES
        ]
        if direct:
            return direct

    return extract_proxy_outbounds(data)