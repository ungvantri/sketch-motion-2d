"""Tải theo khối, chỉ đưa tệp đã kiểm tra vào thư mục mô hình đang dùng."""

import hashlib
import http.client
import time
import urllib.error
import urllib.request


def valid(path, expected):
    if not path.is_file():
        return False
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == expected


def retry(label, action):
    for attempt in range(1, 6):
        try:
            return action()
        except (OSError, http.client.HTTPException, ValueError) as exc:
            if attempt == 5 or isinstance(exc, PermissionError):
                raise RuntimeError(f"Không tải được {label}: {exc}") from exc
            print(f"{label}: {exc}. Đang thử lại ({attempt}/5)...", flush=True)
            time.sleep(attempt * 2)


def download(url, path, expected):
    if valid(path, expected):
        print("Đã có", path.name, flush=True)
        return
    path.parent.mkdir(exist_ok=True, parents=True)
    part = path.with_suffix(".part")

    def transfer():
        offset = part.stat().st_size if part.is_file() else 0
        print(f"Đang tải {path.name} từ {offset // 2**20} MiB...", flush=True)
        headers = {"Range": f"bytes={offset}-"} if offset else {}
        try:
            stream = urllib.request.urlopen(
                urllib.request.Request(url, headers=headers), timeout=90
            )
        except urllib.error.HTTPError as error:
            if error.code == 416:
                part.unlink(missing_ok=True)
            raise
        with stream:
            if stream.status != 206:
                offset = 0  # Máy chủ không cho tải tiếp, ghi lại từ đầu.
            elif not stream.headers.get("Content-Range", "").startswith(f"bytes {offset}-"):
                part.unlink(missing_ok=True)
                raise ValueError("Máy chủ trả sai vị trí tải tiếp")
            remaining = stream.headers.get("Content-Length")
            received = 0
            with part.open("ab" if offset else "wb") as out:
                while block := stream.read(1024 * 1024):
                    out.write(block)
                    received += len(block)
                    if received % (100 * 2**20) == 0:
                        print(f"  {path.name}: {(offset + received) // 2**20} MiB", flush=True)
            if remaining is not None and received < int(remaining):
                raise OSError("Kết nối đóng sớm")
        if not valid(part, expected):
            part.unlink(missing_ok=True)
            raise ValueError("SHA-256 không khớp")

    if not valid(part, expected):
        retry(path.name, transfer)
    part.replace(path)
    print("Đã tải", path.name, flush=True)
