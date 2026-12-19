"""Command line entry point.

    opensky run "task"   run one task from the terminal
    opensky engine       serve the desktop app (desktop/) over stdin and stdout
    opensky init         write a default config file
    opensky doctor       check that everything OpenSky needs works
"""

from __future__ import annotations

import argparse
import sys

from opensky import __version__
from opensky.bridges import BACKENDS
from opensky.config import PRESETS, config_file, load_config, save_config


def _cmd_run(args) -> int:
    from opensky.actions import Executor
    from opensky.agent import Agent
    from opensky.elements import make_reader
    from opensky.llm import make_client
    from opensky.screen import capture, enable_dpi_awareness
    from opensky.tools import ToolBox

    from opensky.logs import setup_logging

    enable_dpi_awareness()
    setup_logging()
    cfg = load_config()
    _, model, _ = cfg.resolve()

    def on_event(kind: str, text: str) -> None:
        if kind != "answer":
            print(f"  [{kind}] {text}", file=sys.stderr)

    def confirm(desc: str) -> bool:
        if args.yes:
            return True
        return input(f"允许执行：{desc}？[y/N] ").strip().lower() in ("y", "yes")

    toolbox = ToolBox(Executor(cfg.mouse_speed),
                      capture=lambda: capture(cfg.screenshot_max_width, cfg.grid and not toolbox.relative),
                      reader=make_reader())
    toolbox.relative = cfg.relative_coordinates()
    agent = Agent(
        make_client(cfg),
        model,
        toolbox,
        max_steps=cfg.max_steps,
        keep_screenshots=cfg.keep_screenshots,
        settle_seconds=cfg.settle_seconds,
        confirm=confirm,
        confirm_all=cfg.confirm_all_actions,
        on_event=on_event,
    )
    try:
        print(agent.run(" ".join(args.task), look=not args.no_look))
    except KeyboardInterrupt:
        print("已停止。")
        return 130
    return 0


def _cmd_init(args) -> int:
    cfg = load_config()
    if args.provider:
        cfg.provider = args.provider
    if args.model:
        cfg.model = args.model
    if args.base_url:
        cfg.base_url = args.base_url
    path = save_config(cfg)
    try:
        base, model, _ = cfg.resolve()
    except ValueError as e:
        print(f"已写入 {path}\n{e}")
        return 1
    print(f"已写入 {path}")
    if cfg.provider in BACKENDS:
        backend = BACKENDS[cfg.provider]
        print(f"服务商：{cfg.provider}  模型：{model or '其默认模型'}")
        print(f"无需 API Key。安装 {backend.exe} 并登录一次：{backend.sign_in}")
        return 0
    print(f"服务商：{cfg.provider}  模型：{model}  接口：{base}")
    if cfg.provider not in PRESETS:
        print("如接口需要 Key，设置环境变量 OPENSKY_API_KEY，或在设置里保存。")
    elif env := PRESETS[cfg.provider][2]:  # None: a local server, which needs no key
        print(f"把 API Key 设到环境变量 {env}（或 OPENSKY_API_KEY）。")
    return 0


def _cmd_doctor(args) -> int:
    ok = True

    def check(label: str, fn) -> None:
        nonlocal ok
        try:
            detail = fn()
            print(f"  ok    {label}{f'  ({detail})' if detail else ''}")
        except Exception as e:
            ok = False
            print(f"  FAIL  {label}: {type(e).__name__}: {e}")

    cfg = load_config()
    try:
        base, model, key = cfg.resolve()
    except ValueError as e:
        print(f"失败  配置：{e}")
        return 1
    print(f"OpenSky 中文版 {__version__}  |  配置：{config_file()}")
    backend = BACKENDS.get(cfg.provider)
    if backend:
        print(f"服务商 {cfg.provider} | 模型 {model or '其默认模型'} | {backend.label}")
    else:
        print(f"服务商 {cfg.provider} | 模型 {model} | {base}")

    def screen():
        from opensky.screen import capture, enable_dpi_awareness

        enable_dpi_awareness()
        s = capture(cfg.screenshot_max_width, cfg.grid)
        return f"{s.width}x{s.height}, scale {s.scale:.2f}"

    def gui():
        import pyautogui

        return f"screen {pyautogui.size()[0]}x{pyautogui.size()[1]}"

    def api_key():
        # a custom provider is the user's own endpoint: it may not need a key
        if key == "not-needed" and cfg.provider in PRESETS and cfg.provider not in ("ollama", "lmstudio"):
            raise RuntimeError("no API key found; see `opensky init`")
        return "found"

    def plan_cli():
        path = backend.path()
        if path is None:
            raise RuntimeError(f"{backend.exe} is not installed; install it, then sign in: {backend.sign_in}")
        return path

    def voice_check():
        from opensky import voice

        return "available" if voice.available() else 'not installed (pip install "opensky[voice]")'

    check("屏幕截图", screen)
    check("鼠标键盘", gui)
    if backend:
        check(f"{backend.exe} command", plan_cli)
    else:
        check("API Key", api_key)
    check("语音输入", voice_check)

    if args.ping:

        def ping():
            from opensky.llm import make_client

            client = make_client(cfg)
            try:
                r = client.chat.completions.create(
                    model=model, messages=[{"role": "user", "content": "Reply with: pong"}], max_tokens=5
                )
            finally:
                getattr(client, "close", lambda: None)()  # the ChatGPT plan starts a server
            text = (r.choices[0].message.content or "").strip()
            if backend and not text:  # OpenCode exits with 0 and prints nothing when its sign-in has expired
                raise RuntimeError(f"{backend.exe} sent an empty reply; run `{backend.exe}` in a terminal to see why")
            return text

        check("模型响应", ping)
    return 0 if ok else 1


def _cmd_engine(_args) -> int:
    from opensky.engine import serve

    return serve()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="opensky", description="用语音/文字指挥电脑：看屏幕、点击、打字。")
    parser.add_argument("--version", action="version", version=f"opensky {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("engine", help="为桌面外壳提供引擎服务（stdin/stdout，JSON 行）")

    p_run = sub.add_parser("run", help="在终端执行一个任务")
    p_run.add_argument("task", nargs="+")
    p_run.add_argument("-y", "--yes", action="store_true", help="敏感操作不再询问直接批准")
    p_run.add_argument("--no-look", action="store_true", help="首条消息不附截图")

    p_init = sub.add_parser("init", help="写入配置文件")
    p_init.add_argument("--provider", help="预置服务商名（gemini/qwen-vl/glm-4v/ollama 等），或自定义名称")
    p_init.add_argument("--model")
    p_init.add_argument("--base-url", help="自定义接口地址，如 https://api.example.com/v1")

    p_doc = sub.add_parser("doctor", help="自检配置与环境")
    p_doc.add_argument("--ping", action="store_true", help="同时向模型发一个小请求验证连通")

    args = parser.parse_args(argv)
    handlers = {"run": _cmd_run, "init": _cmd_init, "doctor": _cmd_doctor, "engine": _cmd_engine}
    if args.command is None:  # the desktop app lives in desktop/ and starts the engine itself
        parser.print_help()
        return 0
    try:
        return handlers[args.command](args)
    except ValueError as e:  # configuration problems
        print(f"opensky: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
