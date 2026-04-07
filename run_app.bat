@echo off
cd /d %~dp0

set GEMINI_API_KEY=AIzaSyARqq-e4Bli5kRWxLQx5ggNth_RU1vBwz8

start http://127.0.0.1:5000

python app.py

pause