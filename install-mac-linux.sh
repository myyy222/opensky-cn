#!/bin/bash
set -e
echo "OpenSky 中文开箱版安装中..."
python3 -m pip install --upgrade pip
python3 -m pip install "git+https://github.com/Abhishek764/opensky.git"
echo "完成。下一步：opensky init --provider gemini && opensky doctor --ping"
