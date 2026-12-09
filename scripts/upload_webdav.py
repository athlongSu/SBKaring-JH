import os
import sys
from webdav3.client import Client


def upload(local_path: str, remote_path: str):
    client = Client({
        "webdav_hostname": os.environ["WEBDAV_URL"],
        "webdav_login": os.environ["WEBDAV_USERNAME"],
        "webdav_password": os.environ["WEBDAV_PASSWORD"],
    })
    # 不再调用 check / mkdir，直接上传。
    # 前提：remote_path 的父目录已在坚果云网页端手动创建。
    client.upload_sync(remote_path=remote_path, local_path=local_path)
    print(f"Uploaded {local_path} -> {remote_path}")


if __name__ == "__main__":
    upload(sys.argv[1], sys.argv[2])