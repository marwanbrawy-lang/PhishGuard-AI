@echo off
title PhishGuard AI Launcher
cd /d "%~dp0"
echo Starting PhishGuard AI...
call .\.venv\Scripts\activate
streamlit run app.py
pause