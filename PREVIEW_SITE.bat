@echo off
python scripts\build_site.py
start http://localhost:8000
python -m http.server 8000
