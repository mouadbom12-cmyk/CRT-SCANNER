@echo off
cd /d "%~dp0"
title CRT Scanner YTRRR
where py >nul 2>nul && (py server.py) || (python server.py)
pause
