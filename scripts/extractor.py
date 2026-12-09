import json
from typing import List

PROXY_TYPES = {
    "vless", "vmess", "trojan", "shadowsocks",
    "hysteria2", "tuic", "shadowtls", "anytls",
}

EXCLUDE_TYPES = {"direct", "block", "selector", "urltest", "dns"}


def extract_proxy_outbounds(obj, depth: int = 0) -> List[dict]:
    """递归提取任意嵌套层级中的代理 outbound。"""
    found = []
    if depth > 8:
        return found

    if isinstance(obj, dict):
        # 判断当前字典本身是否是一个代理 outbound
        if (
            obj.get("type") in PROXY_TYPES
            and "server" in obj
            and ("server_port" in obj or "server_ports" in obj)
        ):
            found.append(obj)

        # 继续递归所有值
        for v in obj.values():
            found.extend(extract_proxy_outbounds(v, depth + 1))

    elif isinstance(obj, list):
        for item in obj:
            found.extend(extract_proxy_outbounds(item, depth + 1))

    return found


def parse_source(text: str) -> List[dict]:
    """解析一个源，返回其中所有代理 outbound 的列表。"""
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []

    # 优先检查是否存在顶层 outbounds 字段，直接提取可减少递归深度
    if isinstance(data, dict) and "outbounds" in data and isinstance(data["outbounds"], list):
        direct = [
            o for o in data["outbounds"]
            if isinstance(o, dict) and o.get("type") in PROXY_TYPES
        ]
        if direct:
            return direct

    return extract_proxy_outbounds(data)
