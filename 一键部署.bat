@echo off
chcp 65001 >nul
title beicaiworkflow 一键部署
echo.
echo  beicaiworkflow - 全能力逆向工作流便携包
echo  ==========================================
echo.
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 "%~dp0deploy.py"
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        python "%~dp0deploy.py"
    ) else (
        echo [!] 未找到 python，无法运行部署脚本。
        echo     请安装 Python 3，或手动解压 tools/*.zip 到 runtime\tools-bin\
    )
)
echo.
echo  [提示] 部署产物：
echo    env.bat           - 每次使用先 call
echo    mcp-config.json   - 并入你的 agent MCP 配置
echo    skills\           - 让 agent 读取的唯一 skill 目录
echo    HOW-TO-CALL.md    - agent 调用速查卡
echo.
pause
