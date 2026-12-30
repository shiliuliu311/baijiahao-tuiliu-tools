@echo off
chcp 65001 >nul
set "TARGET=D:\gugefanzhongli"

echo [1/4] 正在准备目录 %TARGET% ...
if not exist "%TARGET%" mkdir "%TARGET%"
if not exist "%TARGET%\assets" mkdir "%TARGET%\assets"
if not exist "%TARGET%\output" mkdir "%TARGET%\output"
if not exist "%TARGET%\video_editor" mkdir "%TARGET%\video_editor"

echo [2/4] 复制 video_editor 脚本到 %TARGET%\video_editor ...
xcopy /E /I /Y "%~dp0*" "%TARGET%\video_editor\" >nul

echo [3/4] 检查 Python ...
where python >nul 2>nul
if errorlevel 1 (
  echo [提示] 未检测到 Python，正在尝试用 winget 安装 Python 3.12 ...
  winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
) else (
  python --version
)

echo [4/4] 检查 FFmpeg ...
where ffmpeg >nul 2>nul
if errorlevel 1 (
  echo [提示] 未检测到 FFmpeg，正在尝试用 winget 安装 Gyan.FFmpeg ...
  winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
  echo [提示] 安装完成后请重新打开命令行窗口再运行 run_montage.bat
) else (
  ffmpeg -version | findstr /B "ffmpeg version"
)

echo.
echo 完成！目录结构：
echo   %TARGET%\assets\        ^<-- 放入你的素材视频和 bgm.mp3
echo   %TARGET%\video_editor\  ^<-- 混剪脚本与模板
echo   %TARGET%\output\        ^<-- 渲染出的成片目录
pause
