# 沿着樱桃河 · 华东师范大学闵行校区

**[进入三维校园](https://2067169120-png.github.io/ECNU-Minhang/)**　·　[▶ B 站正片](https://www.bilibili.com/video/BV17NUHzFETp/)　·　[45 张分镜](https://2067169120-png.github.io/ECNU-Minhang/gallery.html)　·　[下载离线漫游](https://github.com/2067169120-png/ECNU-Minhang/releases/latest/download/ECNU-Walk.zip)　·　[下载 Blender 工程](https://github.com/2067169120-png/ECNU-Minhang/releases/latest/download/ECNU-Blender.zip)　·　[从源码运行](BUILD.md)

![正对光华门，沿着西引桥看向校内](guide/05.jpg)

从光华门进校，沿樱桃河走到生态岛，再到书塔下找一辆单车。也可以把镜头交给 4 分钟的自动导览，看一天的光线从河岸移到图书馆的玻璃幕墙上。

这是华东师范大学闵行校区的独立室外三维作品。使用 GPT-6.3 Astra 与 Codex 辅助开发，在 Blender 里建模、布光和运镜。浏览器直接运行 WebGL 2 漫游，支持桌面键鼠和触屏，无需账号或安装软件。

**灵感来自** B 站 UP 主「零衣贰」的[《我用 GPT-6.3 Astra 复刻了上海交大！》](https://www.bilibili.com/video/BV11KU3zmEQm/)。谢谢这份把校园留在浏览器里的想法。

## 从哪儿出发

[光华门](https://2067169120-png.github.io/ECNU-Minhang/#walk=west)　·　[生态岛上空](https://2067169120-png.github.io/ECNU-Minhang/#fly=island)　·　[图书馆正门](https://2067169120-png.github.io/ECNU-Minhang/#walk=entry-library1)　·　[秋林阁南侧](https://2067169120-png.github.io/ECNU-Minhang/#walk=entry-civic7)　·　[从第 43 镜看日落](https://2067169120-png.github.io/ECNU-Minhang/#shot=43)

| 想做什么 | 操作 |
|---|---|
| 自己走一段 | WASD 移动，拖动环顾，Shift 加速。手机用左下角摇杆 |
| 飞起来 | 按 F 或点「飞行」，E 上升，Q 下降。手机按右侧箭头 |
| 找地方 | 按 M 或点地图，搜「一教」「秋林阁」或「书塔」后选择跳转、俯瞰或导航 |
| 跟着镜头看 | 按 T 选 6 条步行短线、沿河飞行或 45 镜影片巡游。空格暂停，Esc 接管 |
| 分享一个机位 | 在地图跳转或手动切镜后复制地址栏链接 |

首次三维加载约 21 MB。设备较慢时可选[轻量画质](https://2067169120-png.github.io/ECNU-Minhang/?quality=low)。不支持 WebGL 2 的设备仍可进入[分镜相册](https://2067169120-png.github.io/ECNU-Minhang/gallery.html)搜索地点、浏览大图。[完整操作说明](guide/controls.md)

| [樱桃河 · 早晨](https://2067169120-png.github.io/ECNU-Minhang/#shot=1) | [闵行图书馆](https://2067169120-png.github.io/ECNU-Minhang/#shot=13) |
|---|---|
| ![清晨的水面，树影向两岸延伸](docs/photos/01.webp) | ![图书馆弧形书塔](docs/photos/13.webp) |
| [秋林阁](https://2067169120-png.github.io/ECNU-Minhang/#shot=35) | [光华门 · 晚照](https://2067169120-png.github.io/ECNU-Minhang/#shot=43) |
| ![秋林阁转角与树下的单车](docs/photos/35.webp) | ![日暮时从校园回望光华门](docs/photos/43.webp) |

上图为 Blender 离线渲染分镜。网页采用实时光影与简化植被，跟随同一条相机轨迹，画面会有差异。

## 下载与二次开发

| 文件 | 内容 |
|---|---|
| [ECNU-Walk.zip](https://github.com/2067169120-png/ECNU-Minhang/releases/latest/download/ECNU-Walk.zip) | 解压后双击 ECNU-Walk.html，三维场景、路线与地点搜索均可断网使用 |
| [ECNU-Blender.zip](https://github.com/2067169120-png/ECNU-Minhang/releases/latest/download/ECNU-Blender.zip) | Blender 5.3 室外场景，45 台分镜相机、贴图、原声数据和独立字幕 |
| [chamber.zip](https://github.com/2067169120-png/ECNU-Minhang/releases/latest/download/chamber.zip) | 重建配乐的 155 条单音及许可，放进 [score](score/) 目录即可使用 |
| [SHA256SUMS.txt](https://github.com/2067169120-png/ECNU-Minhang/releases/latest/download/SHA256SUMS.txt) | 核对上述三个文件的下载完整性 |

仓库自带[浏览器源码](docs/src/)、[场景与地图数据](docs/data/)、[42 组室外细节脚本](model/)、[配乐与拟音程序](score/)和[单文件打包工具](tools/pack.py)。克隆后不必运行 Blender，就能从仓库根目录启动网站。

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

打开 [本机预览](http://127.0.0.1:8000/)。[构建、模型编辑和校验](BUILD.md) · [各组建模依据](guide/sources.md) · [字幕](guide/film.zh-CN.srt)

## 范围与反馈

当前发布对应《沿着樱桃河》R12 逐栋精修成片。281 个目的地包括 47 处地标、126 处楼门和 108 组非机动车停放区。步行到楼门前为止。建筑外观参考了不同年份的资料，楼高、门窗、绿化与停车分布含推演，不能用于现场导航或测量。

如果发现某处与记忆中的校园不同，欢迎在 [Issues](https://github.com/2067169120-png/ECNU-Minhang/issues) 留下地点、分镜号和观察到的差别。请勿上传含人脸、车牌或个人行程的资料。

软件源码采用 [MIT 许可](LICENSE)。底图与部分几何含 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 数据，采用 ODbL 1.0。模型、影像、配乐与第三方素材的范围见[创作与来源](CREDITS.md)。
