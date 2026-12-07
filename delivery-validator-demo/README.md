# delivery-validator-demo · 交付包离线静态校验演示

私有化交付配套的出包硬门校验工具示例：不依赖在线服务，在本地对部署样例目录做静态断言，把容易漏项的检查固化成脚本流程。

## 覆盖的检查项

1. **编码硬门**：`.ps1` 脚本需带 UTF-8 BOM；`.bat` 批处理需 CRLF 换行；
2. **文件白名单清单**：清单列出的必需文件缺失即拦截，防止漏文件进交付包；
3. **配置模板一致性**：实际配置键需覆盖模板（example）声明的必填键。

## 目录结构

```
delivery-validator-demo/
├─ validate.py            # 校验核心：编码 / 白名单 / 配置一致性断言
├─ make_samples.py         # 生成演示样例（good 合规 / broken 含拦截项）
├─ run_demo.py             # 跑两组样例并生成终端风格 HTML 报告
├─ manifests/               # 清单与校验规则（good / broken）
├─ samples/                # 生成的样例目录（git 忽略，可重建）
└─ reports/                # 生成的 HTML 报告与截图产物（git 忽略）
```

## 本地运行

```powershell
# 1. 生成样例
python make_samples.py

# 2. 单组校验（退出码 0=全绿，1=存在拦截项）
python validate.py --root samples/good    --manifest manifests/good.json
python validate.py --root samples/broken  --manifest manifests/broken.json

# 3. 生成 HTML 报告（reports/ 目录）
python run_demo.py
```

## 演示口径

- 样例文件与配置均为演示占位，不对应任何真实业务数据；
- 脚本只做本地静态断言，不连接在线服务、不读取凭证；
- 报告中不包含绝对路径、客户信息或内网地址。
