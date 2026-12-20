# 从源码运行和修改

## 三维校园与相册

下载完整仓库。网页源文件与运行数据在 `docs/`，可直接部署在静态服务器的子目录。无需 npm、第三方 JS 库、在线字体或 API 密钥。GitHub Pages 发布源为 main 分支的 /docs，保留 .nojekyll。

使用 Python 3.11 或更高版本，从仓库根目录执行下面的命令。

```sh
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

浏览器访问 [三维校园](http://127.0.0.1:8000/) 或 [相册](http://127.0.0.1:8000/gallery.html)。直接双击源码中的 index.html 会受到本地文件读取限制，离线包采用下面的独立构建方式。

| 修改目标 | 文件 |
|---|---|
| 光照、玻璃、树木、水面与渲染 | docs/src/shaders.js、engine.js |
| 控制、视角、导览与书签 | docs/src/app.js、film.js、itinerary.js |
| 地标检索、绕行和导航 | docs/src/atlas.js、walk.js、docs/data/places.json |
| 45 个地点介绍、相册和原字幕 | docs/src/chapters.js、gallery.js、guide/film.zh-CN.srt |
| 场景体积清单、并发请求和断网加载 | tools/manifest.py、docs/src/loader.js |
| 摄影机参数与逐帧取样 | docs/data/film.json、flights.bin |
| 底图与步行网格 | docs/data/campus.json、walk.json、walk.bin、air.bin |

场景数据是 R12 母版的运行时导出，几何按距离分五层，树木和车辆共用网格。以 .bin 结尾的文件保存 gzip 字节流，浏览器自行解压。请使用二进制静态响应，避免服务器为 .bin 手动附加 Content-Encoding: gzip。各资源的用途见 [assets.json](tools/assets.json)。换掉某个资源后，先更新体积清单。

```sh
python tools/manifest.py
python tools/check.py
python tools/pack.py
```

工具使用 Python 标准库。有 Node.js 时，检查程序会同时验证脚本语法。它还会检查 30 个资源、281 个目的地、拍摄时间线、45 条字幕、相册文件和离线嵌入前后的每项数据。打包后双击 `dist/ECNU-Walk.html`，或分享同目录的 ZIP。离线构建不打包在线相册和影片本身。

## 编辑校园模型

[下载 ECNU-Blender.zip](https://github.com/2067169120-png/ECNU-Minhang/releases/latest/download/ECNU-Blender.zip)，解压后用 Blender 5.3.1 或兼容版本打开。文件处于固体预览，使用 CPU 作为默认渲染设备。按数字小键盘 0 进入相机，拖动时间线切换 45 个镜头。时间范围为第 1–5760 帧，24 fps。贴图均已内嵌，river.wav 位于声音数据块，字幕为分别提供的 SRT 和 WebVTT。先另存副本再改模型。

成片版工程保留了镜头间运动物体的显隐调整。网页采用同项目逐栋母版导出的三维数据，两者共用影片摄影表。后期字幕、片头片尾与少量切镜修正不在三维场景中。修改 Blender 文件不会自动更新网页的几何缓存。

## 重建 42 组细节

`model/basis.blend` 是脚本需要的 21 个门廊、立面等基础网格。脚本从空白后台会话载入这些网格，逐栋生成细部，支持只生成指定组。Blender 自带 Python 及 NumPy 即可。若命令行找不到 blender，请改用本机可执行文件路径。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python model/details.py -- --out dist/details.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python model/details.py -- --groups gatewest book --out dist/gate-and-library.blend
```

脚本只接受新的输出文件名。省去 --out 时只生成并检查，不保存。完整运行将增加 224 个网格，并重新拟合已有的夏雨厅外墙等几何。对照 R12 的 [225 项网格记录](model/batches.json)，会核对对象名及每个对象的三角面数量。选定组的名称对应 r12_ 后面的文件名。详见[逐栋资料索引](guide/sources.md)。

这些脚本重建 R12 的室外细节层。整校主体、植被、灯光与相机已经在独立的 Blender 下载包中。将细节并回整校前，请先隐藏或替换同名构件，避免表面叠加。

## 音乐与授权

见 [score/README.md](score/README.md) 与 [CREDITS.md](CREDITS.md)。源码、底图、乐器采样和影像各自适用的范围不同。
