@echo off
chcp 65001 >nul
set "TARGET=D:\gugefanzhongli"
cd /d "%TARGET%"

echo 正在使用 %TARGET%\video_editor\sample_plan.json 渲染混剪视频...
python "%TARGET%\video_editor\hok_montage.py" ^
  --plan "%TARGET%\video_editor\sample_plan.json" ^
  --output "%TARGET%\output\final.mp4"

echo.
if exist "%TARGET%\output\final.mp4" (
  echo 渲染完成！成片位置：%TARGET%\output\final.mp4
) else (
  echo 渲染未成功，请确认已把素材放到 %TARGET%\assets\ 并安装好 FFmpeg。
)
pause
