@echo off
chcp 65001 >nul
echo OpenSky 中文开箱版安装中...
where python >nul 2>nul || (echo 请先安装 Python 3.10+：https://www.python.org/downloads/ & pause & exit /b 1)
python -m pip install --upgrade pip
python -m pip install "git+https://github.com/Abhishek764/opensky.git"
echo.
echo 安装完成。下一步填 Key 并自检：
echo   opensky init --provider gemini
echo   opensky doctor --ping
pause
