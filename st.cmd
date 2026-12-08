@echo off
rem Job health check: RUNNING / STALLED / CRASHED / DONE for every job started with tools\bg.py.
rem   st          health table (stale after 15 min without log output)
rem   st 30       same, stale after 30 min
rem   st log NAME last 15 lines of logs\NAME.out and .err
if "%1"=="log" (
  powershell -NoProfile -Command "Get-Content logs\%2.out -Tail 15; '--- err'; Get-Content logs\%2.err -Tail 5"
  goto :eof
)
.venv\Scripts\python.exe tools\watch.py %*
