import os
import sys
from webdav3.client import Client


def upload(local_path: str, remote_path: str):
    client = Client({
        "webdav_hostname": os.environ["WEBDAV_URL"],
        "webdav_login": os.environ["WEBDAV_USERNAME"],
        "webdav_password": os.environ["WEBDAV_PASSWORD"],
    })

    remote_dir = os.path.dirname(remote_path)
    if remote_dir and not client.check(remote_dir):
        client.mkdir(remote_dir)

    client.upload_sync(remote_path=remote_path, local_path=local_path)
    print(f"Uploaded {local_path} -> {remote_path}")


if __name__ == "__main__":
    upload(sys.argv[1], sys.argv[2])