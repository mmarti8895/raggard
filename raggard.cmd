@echo off
setlocal DisableDelayedExpansion
set "RG_NODE="
for %%I in (node.exe) do set "RG_NODE=%%~$PATH:I"
if not defined RG_NODE (
  echo Install Node.js 24 or newer and retry. 1>&2
  exit /b 4
)
"%RG_NODE%" "%~dp0nexus\cli.mjs" %*
exit /b %errorlevel%
