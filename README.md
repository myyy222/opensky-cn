# OpenSky 中文开箱版

语音/文字指挥电脑的桌面 Agent：看屏幕、点击、打字、滚动、标注。基于开源项目 [Abhishek764/opensky](https://github.com/Abhishek764/opensky)（MIT 协议，Copyright (c) 2026 Abhishek and OpenSky contributors）二次开发，保留原署名与许可证。

## 快速开始（Windows）
1. 双击 `install-windows.bat`（自动装 Python 依赖与中文版）
2. 按提示填模型 API Key（推荐 Gemini 免费档，见 presets.json）
3. 运行 `opensky doctor --ping` 自检，再 `opensky` 开始语音指挥

## 模型预置
见 `presets.json`：Gemini（免费档）、OpenRouter、通义千问 VL、智谱 GLM-4V、本地 Ollama。任一 OpenAI 兼容视觉模型均可。
也可选月额度版：免注册充值，填我们发的网关地址与额度 Key 即可（占位，上线后开通）。

## 安全提醒
本工具需要屏幕录制与辅助功能权限，等于把桌面交给模型看。用前关掉密码管理器与银行页面；鼠标甩到屏幕角落可急停。

## 二开内容（相对上游）
- 上游源码已整合进本仓库（src/、desktop/、packaging/、tests/），MIT 署名保留
- CLI 全中文界面；Agent 回复强制简体中文
- 新增预置：qwen-vl（通义）、glm-4v（智谱）、siliconflow、amy-gateway（月额度占位）；默认服务商改为 gemini 免费档（gemini-3.5-flash-lite，实测连通）
- Windows exe：本机无 Windows 环境，用 GitHub Actions 工作流（模板见 docs/build-windows-workflow.yml，需 workflow 权限的 token 启用）在 windows-latest 上跑上游 `packaging/build_engine.ps1`，产物 opensky-cn-windows.zip

## 实测（2026-12-19，Linux 无桌面环境）
- 上游测试：297 通过，2 跳过，1 失败（无 X 显示环境，pynput 快捷键注册，非代码问题）
- `opensky init/doctor --ping`：中文输出正常，Gemini 免费档模型响应 pong；屏幕截图/鼠标键盘因无桌面环境 FAIL，属预期
