# AIVault API 调用示例

[English](README.md) · [Русский](README.ru.md) · 简体中文

先查当前密钥可用的模型，再用同一个客户端尝试文本、流式输出和图片识别。任选 Python 3.9+、Node.js 18+ 或 Bash 3.2+ 搭配 curl 7.55+ 及常见 Unix 工具。无需第三方依赖。

| 站点 | API 基地址 | 公开价格 |
| --- | --- | --- |
| [全球站](https://hub.aivessio.com) | `https://api.aivessio.com/v1` | [美元价格表](https://hub.aivessio.com/pricing) |
| [俄罗斯站](https://ru.aivessio.com) | `https://ru-api.aivessio.com/v1` | [美元价格表](https://ru.aivessio.com/pricing) |

## 第一次调用

在控制台创建低限额的独立密钥。在项目根目录使用 Bash 或 zsh。可通过密钥管理器注入 `AIVAULT_API_KEY`，或在本地私密终端执行 `read` 后输入密钥。环境已配置时跳过前三行。[.env.example](.env.example) 仅说明变量，脚本不自动读取文件。

```sh
set +x
read -r -s AIVAULT_API_KEY
export AIVAULT_API_KEY
export AIVAULT_BASE_URL=https://api.aivessio.com/v1
python3 client.py models
```

上述命令通过鉴权请求 `GET /v1/models`。从返回结果选择准确 ID，并在公开价格表复核能力和计费方式。下列型号于 2026 年 12 月 26 日在售，目录变化时替换环境变量即可。推理按量计费，示例限制最多输出 256 个 Token。首次请求会要求模型用一句话解释 HTTP 429。

```sh
export AIVAULT_MODEL=deepseek-v4.1-flash-1214
export AIVAULT_MODEL_2=qwen4-max
python3 client.py chat
```

## 按任务选一列执行

| 功能 | Python | Node.js | cURL |
| --- | --- | --- | --- |
| 模型目录 | `python3 client.py models` | `node client.mjs models` | `bash curl.sh models` |
| 文本对话 | `python3 client.py chat` | `node client.mjs chat` | `bash curl.sh chat` |
| 流式输出 | `python3 client.py stream` | `node client.mjs stream` | `bash curl.sh stream` |
| 切换模型 | `python3 client.py compare` | `node client.mjs compare` | `bash curl.sh compare` |
| 识别图片 | `python3 client.py vision chart.png` | `node client.mjs vision chart.png` | `bash curl.sh vision chart.png` |

- `compare` 将同一提示词顺序发送给两个不同模型，各自计费。第二次失败不影响已完成的第一次请求。
- `stream` 在 Python 和 Node.js 中逐步解析 SSE 文本、处理跨分片字符并校验结束标志。cURL 输出原始内容，请检查末尾的 `[DONE]`。
- `vision` 需要选择支持图片输入和文本输出的模型。脚本会上传图片内容，仅使用可公开的本地 PNG 或 JPEG。示例限制 1 MiB。

## 工具接入及排错

[Claude Code](docs/claude-code.md) 使用不带 `/v1` 的地址。[Cline](docs/cline.md) 选择 OpenAI Compatible 并保留 `/v1`。另见 [OpenRouter 迁移](docs/openrouter.md) 和 [错误排查](docs/troubleshooting.md)。

三个运行环境齐备时，在根目录运行 `python3 -B -m unittest discover -s tests -v`。测试使用本地模拟响应，无需密钥。请勿在代码、日志、截图或前端网页中暴露密钥。完成后执行 `unset AIVAULT_API_KEY AIVAULT_MODEL AIVAULT_MODEL_2 AIVAULT_BASE_URL` 并在控制台撤销临时密钥。

[MIT 许可](LICENSE) 仅适用于本仓库的示例、测试和说明文档。托管服务、其他项目、模型权重、Logo 和商标均不在许可范围内。
