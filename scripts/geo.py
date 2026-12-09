import json
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests

BATCH_URL = "http://ip-api.com/batch?fields=status,countryCode,query"


def _is_ip(s: str) -> bool:
    for family in (socket.AF_INET, socket.AF_INET6):
        try:
            socket.inet_pton(family, s)
            return True
        except (socket.error, OSError):
            continue
    return False


def _resolve(host: str) -> str | None:
    try:
        return socket.gethostbyname(host)
    except Exception:
        return None


def resolve_servers(servers: list) -> dict:
    """把 server（IP 或域名）统一解析成 IP。返回 {原始 server: IP}"""
    mapping = {}
    domain_servers = [s for s in set(servers) if s and not _is_ip(s)]

    with ThreadPoolExecutor(max_workers=32) as pool:
        futures = {pool.submit(_resolve, s): s for s in domain_servers}
        for fut in as_completed(futures):
            s = futures[fut]
            ip = fut.result()
            if ip:
                mapping[s] = ip

    for s in set(servers):
        if s and _is_ip(s):
            mapping[s] = s
    return mapping


def fetch_country_codes(ips: list) -> dict:
    """批量查询 IP 的国家代码，返回 {ip: countryCode}。失败静默降级为空。"""
    unique = list(set(ips))
    result = {}

    for i in range(0, len(unique), 100):
        chunk = unique[i : i + 100]
        try:
            r = requests.post(BATCH_URL, json=chunk, timeout=20)
            r.raise_for_status()
            for item in r.json():
                if item.get("status") == "success" and item.get("countryCode"):
                    result[item["query"]] = item["countryCode"]
        except Exception as e:
            print(f"[geo] batch failed: {e}")

    return result


def country_code_to_flag(code: str) -> str:
    """两位 ISO 国家代码 -> 国旗 emoji。非法代码返回空串。"""
    if not code or len(code) != 2:
        return ""
    code = code.upper()
    try:
        return "".join(chr(ord(c) - ord("A") + 0x1F1E6) for c in code)
    except Exception:
        return ""