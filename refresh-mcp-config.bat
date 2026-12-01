@echo off
chcp 65001 >nul
title beicaiworkflow - 重写 MCP 配置
echo.
echo  ==========================================
echo   beicaiworkflow  MCP 配置重写器
echo  ==========================================
echo.
echo  适用场景：包被拷到新路径 / 换机器之后，
echo  按当前所在目录重写 mcp-config.json。
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 "%~dp0refresh-mcp-config.py"
    goto :done
)
where python >nul 2>nul
if %errorlevel%==0 (
    python "%~dp0refresh-mcp-config.py"
    goto :done
)
echo [!] 未找到 Python 3，无法重写配置。
echo     请安装 Python 3，或手动编辑 mcp-config.json 里的路径。
goto :done

:done
echo.
pause
