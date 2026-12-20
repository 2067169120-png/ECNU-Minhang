# 创作与来源 | Credits

《沿着樱桃河》是独立制作的华东师范大学闵行校区室外三维作品。使用 GPT-6.3 Astra 与 Codex 辅助写代码、建模和制作配乐。影片采用 Blender 5.3.1 与 Cycles 渲染，浏览器漫游使用原生 JavaScript、WebGL 2 与 Canvas 2D。

## 灵感

灵感来自 B 站 UP 主「零衣贰」的[《我用 GPT-6.3 Astra 复刻了上海交大！》](https://www.bilibili.com/video/BV11KU3zmEQm/)。视频里把校园短片、在线体验和开源项目连在一起的做法，启发我们把这段樱桃河畔的旅程也开放给大家。这里的镜头、场景、漫游代码和配乐来自华师大项目自己的制作工程。

## 软件、数据与创作素材

- **代码和配套技术文档**采用 [MIT License](https://github.com/2067169120-png/ECNU-Minhang/blob/main/LICENSE)。范围包括浏览器程序、着色器、构建工具、建模和配乐脚本。
- **底图与部分几何数据**包含 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 数据，采用 [Open Database License 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。已进行范围选取、简化、名称校对与局部坐标变换。下载[本项目使用的校园底图数据库](https://2067169120-png.github.io/ECNU-Minhang/data/campus.json)，或在漫游的「操作帮助 → 项目与数据说明」中保存。底图中的 x 向东，z 向南，单位为米，局部原点约东经 121.448°、北纬 31.033°。Blender 场景用 X 向东、Y 向北、Z 向上。
- **独立创作的场景与媒体**包括模型、纹理、分镜渲染图、字幕、旋律、编曲和成片。它们随项目展示或提供编辑文件，保留原作者权利，软件 MIT 许可不自动扩展到这些素材。校名、题字和标志只用于还原场景。第三方内容各自适用原有许可。
- **实景参考**包括学校公开图文、校园图和不同时期的其他公开资料。[逐组查看建筑、桥梁和场地的依据](https://github.com/2067169120-png/ECNU-Minhang/blob/main/guide/sources.md)。仅提供参考来源链接，未打包实景参考图库。请勿依据本模型推断现实中的楼门通行状态、停车容量或建筑尺寸。
- **天空**使用项目原有的 [Poly Haven](https://polyhaven.com/hdris) 环境图，含 Kloofendal 和 [Qwantani Sunset (Pure Sky)](https://polyhaven.com/a/qwantani_sunset_puresky)，按 [CC0](https://polyhaven.com/license) 提供。网页使用经色调映射的天空贴图。
- **题字与字体**包含模型中的字牌和既有字形。早期制作素材使用马善政书法字体和 Noto Sans SC。网页采用系统字体，公开文件无须安装字库，未分发独立字体文件。

## 音乐与环境声

钢琴主题从 A–D–E–B–A 起步。河面一段是十二八拍，绕书塔时换成两个五拍小节。黄昏回到光华门，钢琴主题低了一个八度。风声、水声、鸟鸣和车铃由程序合成。乐器部分使用以下曲库的单音采样。

- [FreePats Upright Piano KW](https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html#UprightKW)，2022-02-21 版。Gonzalo 和 Roberto 录制，Roberto 整理。[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。
- [VS Chamber Orchestra 2 Community Edition](https://versilian-studios.com/vsco-community/)。Sam Gossner / Versilian Studios 与 Simon Dalzell / Ivy Audio 录制，Elan Hickler / Soundemote 切样。[采样库许可与版本](https://github.com/sgossner/VSCO-2-CE/blob/440300901dfe9275fd84e0b7763af1f8443ae62e/LICENSE)。

采样包保留原始 CC0 文件和录音说明。详见[总谱与音频重建](https://github.com/2067169120-png/ECNU-Minhang/tree/main/score)。
