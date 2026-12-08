@echo off
rem Short job-status command for the agent shell (long commands are echoed many times): st [n] [jobs]
.venv\Scripts\python.exe scratch\_st.py %1 %2
