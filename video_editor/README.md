# 王者荣耀皮肤爆料二创 · 爆燃混剪工具箱

基于 `FFmpeg + Python 标准库` 构建，开箱即用，无重型依赖（可选装 `librosa` 提升鼓点识别精度）。

## 文件说明

- `beat_detect.py`：BGM 鼓点/重音检测，输出节拍时间戳 JSON（`beats` / `drops` / `estimated_bpm`）。
- `montage_effects.py`：爆燃混剪 FFmpeg 滤镜库（`9:16` 模糊背景、`crop`、`白闪/闪黑`、`震屏`、`推镜冲击`、`慢放变速`、`顿帧定格`、`爆燃调色`）。
- `hok_montage.py`：混剪渲染主程序，支持按 `plan.json` 精准渲染或 `--auto-plan` 自动生成踩点脚本。
- `sample_plan.json`：王者皮肤爆料经典 4 段式模板（高能大招钩子 → 出场动画 → 技能连切 → 回城定格）。

## 常用命令（云端 / Linux）

```bash
# 1. 检测 BGM 鼓点
python3 video_editor/beat_detect.py assets/bgm.mp3 -o beats.json

# 2. 自动生成踩点分镜计划（默认 9:16 竖屏，可改 --ratio 16:9）
python3 video_editor/hok_montage.py --auto-plan \
  --clips assets/01.mp4 assets/02.mp4 assets/03.mp4 \
  --bgm assets/bgm.mp3 \
  --ratio 9:16 \
  --save-plan my_plan.json

# 3. 渲染成片
python3 video_editor/hok_montage.py --plan my_plan.json --output output/final.mp4
```

## Windows 本地 `D:\gugefanzhongli` 部署

把本仓库的 `video_editor` 文件夹下载到本地后，直接双击运行 `video_editor\setup_windows.bat` 即可自动：

1. 创建 `D:\gugefanzhongli\assets\`（放素材与 `bgm.mp3`）、`output\`（成片输出）、`video_editor\`；
2. 复制全部剪辑脚本与模板到 `D:\gugefanzhongli\video_editor\`；
3. 检查并提示/通过 `winget` 安装 Python 3.12 与 `Gyan.FFmpeg`。

放好素材后，双击 `D:\gugefanzhongli\video_editor\run_montage.bat` 即可渲染出 `D:\gugefanzhongli\output\final.mp4`。
