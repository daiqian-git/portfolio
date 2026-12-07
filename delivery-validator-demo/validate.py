# -*- coding: utf-8 -*-
"""交付包离线静态校验演示（方案 A）。

只做不依赖在线服务的本地静态断言，演示三类出包硬门：
1. 编码硬门：.ps1 需带 UTF-8 BOM，.bat 需 CRLF 换行；
2. 文件白名单清单：必需文件缺失即拦截；
3. 配置模板一致性：实际配置键需覆盖模板（example）声明的必填键。

校验对象为本地样例目录，输出结构化报告；退出码 0=全绿，1=存在拦截项。
本模块为演示示例，不含真实业务数据、凭证或内网信息。
"""
import argparse
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

BOM = b"\xef\xbb\xbf"


def _norm(p: str) -> str:
    return p.replace("\\", "/").strip("/")


def _read_bytes(path: str) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def check_encoding(root: str, rel: str, checks: list) -> None:
    """编码硬门检查：ps1 BOM、bat CRLF。"""
    full = os.path.join(root, rel)
    if not os.path.exists(full):
        checks.append({"id": "encoding", "label": f"编码 {rel}", "status": "FAIL",
                        "detail": "文件不存在"})
        return
    data = _read_bytes(full)
    ext = os.path.splitext(rel)[1].lower()
    if ext == ".ps1":
        ok = data.startswith(BOM)
        checks.append({"id": "encoding", "label": f"编码 {rel}（UTF-8 BOM）",
                       "status": "OK" if ok else "FAIL",
                       "detail": "BOM 齐全" if ok else "缺少 UTF-8 BOM"})
    elif ext == ".bat":
        # 至少存在一处 CRLF，且不应出现孤立 LF 行尾
        has_crlf = b"\r\n" in data
        bare_lf = data.replace(b"\r\n", b"").count(b"\n")
        ok = has_crlf and bare_lf == 0
        checks.append({"id": "encoding", "label": f"编码 {rel}（CRLF）",
                       "status": "OK" if ok else "FAIL",
                       "detail": "CRLF 换行" if ok else "存在孤立 LF 或非 CRLF 换行"})


def check_manifest(root: str, required: list, checks: list) -> list:
    """白名单清单核对：返回缺失文件列表。"""
    missing = []
    for rel in required:
        full = os.path.join(root, _norm(rel))
        if os.path.exists(full):
            checks.append({"id": "manifest", "label": f"清单 {rel}", "status": "OK",
                           "detail": "文件在位"})
        else:
            missing.append(rel)
            checks.append({"id": "manifest", "label": f"清单 {rel}", "status": "FAIL",
                           "detail": "必需文件缺失"})
    return missing


def check_config(root: str, template: str, actual: str, checks: list) -> None:
    """配置模板一致性：实际配置键需覆盖模板必填键。"""
    tpl_path = os.path.join(root, template)
    act_path = os.path.join(root, actual)
    if not os.path.exists(tpl_path):
        checks.append({"id": "config", "label": "配置模板", "status": "FAIL",
                        "detail": "模板文件不存在"})
        return
    tpl = json.loads(_read_bytes(tpl_path).decode("utf-8"))
    if not os.path.exists(act_path):
        checks.append({"id": "config", "label": "配置键覆盖", "status": "FAIL",
                       "detail": "实际配置文件不存在"})
        return
    act = json.loads(_read_bytes(act_path).decode("utf-8"))
    missing_keys = [k for k in tpl.keys() if k not in act]
    ok = not missing_keys
    checks.append({"id": "config", "label": "配置键覆盖", "status": "OK" if ok else "FAIL",
                   "detail": "模板必填键齐全" if ok else f"缺键：{', '.join(missing_keys)}"})


def validate(root: str, manifest: dict) -> dict:
    checks = []
    # 1. 编码硬门
    for rel in manifest.get("encodingFiles", []):
        check_encoding(root, rel, checks)
    # 2. 文件白名单
    check_manifest(root, manifest.get("requiredFiles", []), checks)
    # 3. 配置模板一致性
    if "configTemplate" in manifest:
        check_config(root, manifest["configTemplate"], manifest.get("configActual", "config.json"), checks)

    fail = [c for c in checks if c["status"] == "FAIL"]
    summary = {
        "total": len(checks),
        "pass": len([c for c in checks if c["status"] == "OK"]),
        "fail": len(fail),
        "allGreen": len(fail) == 0,
    }
    return {"root": root, "checks": checks, "summary": summary}


def print_report(report: dict) -> None:
    s = report["summary"]
    print("=" * 56)
    print("交付包离线静态校验报告（演示样例）")
    print("=" * 56)
    for c in report["checks"]:
        mark = "OK  " if c["status"] == "OK" else "FAIL"
        print(f"[{mark}] {c['label']} —— {c['detail']}")
    print("-" * 56)
    print(f"合计：{s['total']} 项 | PASS {s['pass']} | FAIL {s['fail']}")
    print(f"结论：{'全部通过（全绿）' if s['allGreen'] else '未全绿，存在拦截项'}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    with open(args.manifest, "r", encoding="utf-8") as f:
        manifest = json.load(f)
    report = validate(args.root, manifest)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_report(report)
    return 0 if report["summary"]["allGreen"] else 1


if __name__ == "__main__":
    sys.exit(main())
