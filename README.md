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
