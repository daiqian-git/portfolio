# -*- coding: utf-8 -*-
"""生成演示样例目录（good 合规 / broken 含拦截项）。

可重复运行：先清空 samples 下两个样例目录再重建。
样例内容均为演示占位，不含真实业务数据或凭证。
"""
import json
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "samples")

PS1 = "# 部署初始化脚本（演示样例）\nWrite-Host \"setup demo\"\n"
BAT = "@echo off\r\necho deploy menu demo\r\n"
EXAMPLE = {
    "llm_base_url": "",
    "llm_model": "",
    "max_retry": 2,
}


def write_bytes(path: str, data: bytes) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def write_text(path: str, text: str, bom: bool, crlf: bool) -> None:
    body = text.encode("utf-8")
    if crlf:
        body = body.replace(b"\n", b"\r\n")
    data = (b"\xef\xbb\xbf" if bom else b"") + body
    write_bytes(path, data)


def write_json(path: str, obj: dict) -> None:
    write_bytes(path, (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def build_good() -> None:
    root = os.path.join(SAMPLES, "good")
    write_text(os.path.join(root, "deploy", "setup.ps1"), PS1, bom=True, crlf=False)
    write_text(os.path.join(root, "deploy", "部署菜单.bat"), BAT, bom=False, crlf=True)
    write_json(os.path.join(root, "config.example.json"), EXAMPLE)
    write_json(os.path.join(root, "config.json"), {
        "llm_base_url": "https://example.com/v1",
        "llm_model": "demo-model",
        "max_retry": 2,
    })


def build_broken() -> None:
    root = os.path.join(SAMPLES, "broken")
    # 无 BOM 的 ps1
    write_text(os.path.join(root, "deploy", "setup.ps1"), PS1, bom=False, crlf=False)
    # 故意不生成 部署菜单.bat（白名单缺失）
    write_json(os.path.join(root, "config.example.json"), EXAMPLE)
    # config.json 缺 max_retry 键
    write_json(os.path.join(root, "config.json"), {
        "llm_base_url": "https://example.com/v1",
        "llm_model": "demo-model",
    })


def main() -> None:
    if os.path.exists(SAMPLES):
        shutil.rmtree(SAMPLES)
    build_good()
    build_broken()
    print("样例已生成：samples/good、samples/broken")


if __name__ == "__main__":
    main()
