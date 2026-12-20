# 沿着樱桃河 · 总谱与拟音

原声按照 24 fps 的影片时间轴编写。每帧 2,000 个采样，240 秒，共 5,760 帧。第一帧对应零秒。四个 Python 文件包含 86 小节总谱、离线采样器、程序生成的河岸环境声和输出校验。

从 [Releases 下载 chamber.zip](https://github.com/2067169120-png/ECNU-Minhang/releases/latest/download/chamber.zip)，放在本目录，与 players.py 并排，保留压缩包。包内有 155 条乐器单音、索引和许可。见[创作与来源](../CREDITS.md)。

在仓库根目录使用 Python 3.12、NumPy 和 SciPy。使用自己的虚拟环境。以下最后一条命令只核对现有文件。重建命令会写出两条各约 69 MB 的 WAV，请选择空的输出目录。

```sh
python -m pip install numpy scipy
python score/composition.py
python score/river.py dist/audio
python score/river.py dist/audio --verify
```

| 文件 | 内容 |
|---|---|
| composition.py | 旋律、声部、力度、和声与分镜速度 |
| players.py | 音准、起音、混响和立体声采样 |
| soundscape.py | 风、水、树叶、鸟鸣与车铃 |
| river.py | 响度、真峰值、24 位写入和核对 |
| river.wav | 影片混音，含拟音 |
| river_music.wav | 纯音乐，与混音对齐 |

采样包 SHA-256 为 `2f7e7e0ca0be47d4a3213613daa1e54cc2ec81f92bba16d4d5d8f64184b58c34`。原工程使用 NumPy 2.5.1、SciPy 1.18.0。不同浮点环境可能导致音频最低有效位不同。
