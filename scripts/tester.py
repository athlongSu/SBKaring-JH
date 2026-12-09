import socket
from concurrent.futures import ThreadPoolExecutor, as_completed


def tcp_alive(host: str, port: int, timeout: float = 3.0) -> bool:
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True
    except Exception:
        return False


def batch_test(nodes: list, workers: int = 48, timeout: float = 3.0) -> list:
    alive = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(tcp_alive, n["server"], n["server_port"], timeout): n
            for n in nodes
            if n.get("server") and n.get("server_port")
        }
        for fut in as_completed(futures):
            if fut.result():
                alive.append(futures[fut])
    return alive
