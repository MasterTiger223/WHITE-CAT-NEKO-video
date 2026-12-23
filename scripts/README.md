# scripts · 视频构建脚本

> 路径已脱敏：本机绝对路径换成了占位符。

## 占位符

| 占位符 | 是什么 |
| --- | --- |
| `<COMFYUI_OUTPUT>` | ComfyUI 输出根目录（`…\Assets\1、5070\1、资产\`）|
| `<TELA_ROOT>` | Tela 引擎目录（`tela.exe` 所在）|
| `<MUSIC_DIR>` | 本机音乐素材目录（BGM 的 mp3）|

## 文件

| 脚本 | 干什么 |
| --- | --- |
| `build_wc240.py` | 240 秒宣传片：读 `shots_240.json` + 分镜 PNG → 每个镜头生成 mp4（静帧 zoompan / 动态 clips 裁到 704×1056 / FX 字母飞位）→ 写 `concat_list.txt` |
| `build_biaoqingbao2.py` | 表情包短视频 A / B：PIL 把透明 GIF 逐帧合成到 1920×1080 深灰底 + 字幕 → ffmpeg → concat → 加 BGM |

## 依赖

- Python：`PIL`、`numpy`、`scipy`（`build_wc240.py` 的 FX 用）
- `ffmpeg`（PATH 里；`build_wc240.py` 直接调 `ffmpeg`）
- 素材：见 docs

## 运行

```powershell
python build_wc240.py
python build_biaoqingbao2.py
```

- `build_wc240.py` 只生成各镜头与 `concat_list.txt`，**最后的拼接 + 加 BGM 是另外一步**（`ffmpeg -f concat` 后再 mix `music_240.wav`）
- 字体路径保留 Windows 系统字体：`C:\Windows\Fonts\msyhbd.ttc` / `arialbd.ttf`
- `build_biaoqingbao2.py` 直接写 `ADIR` / `BDIR` 下的 `shots\` 与 `concat_list.txt`
