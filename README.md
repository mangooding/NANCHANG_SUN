# 南昌 · 晴日漫游

**[▶ 在线放映 · Watch now](https://mangooding.github.io/NANCHANG_SUN/)**　打开页面，点击「播放影片」即可观看。默认 1080p，可切换 4K。

一架黄色纸飞机从赣江上起飞。沿着它拐进老街，吃一碗拌粉，骑过香樟树下的光斑，再坐摩天轮看一次来时的路。

[下载 1080p](https://github.com/mangooding/NANCHANG_SUN/releases/download/v1.0.0/NANCHANG_SUN_HD.mp4)　·　[下载 4K](https://github.com/mangooding/NANCHANG_SUN/releases/download/v1.0.0/NANCHANG_SUN_4K.mp4)　·　[24 张无字静帧](https://github.com/mangooding/NANCHANG_SUN/releases/download/v1.0.0/NANCHANG_SUN_UHD.zip)　·　[原声《江风捎来一封信》](audio/score.wav)

[![江面上的滕王阁](art/teng.png)](https://mangooding.github.io/NANCHANG_SUN/)

**Nanchang in the Sun** is a 72-second film in 24 shots, made with Python, OpenGL and an original instrumental score. [Download the films and stills](https://github.com/mangooding/NANCHANG_SUN/releases/latest). Place the MP4 files in `output/`, extract the optional stills archive at the project root and open `index.html` locally.

## 离线放映

1. 只看正片可直接下载任一 MP4。两版均为 72 秒、1,728 帧、24 fps，采用 H.264、BT.709 SDR 和 48 kHz AAC 立体声。
2. 如需章节导航和逐镜图录，下载并解压[源工程](https://github.com/mangooding/NANCHANG_SUN/archive/refs/tags/v1.0.0.zip)，把成片保留原文件名放进 [output](output/)。播放器默认选 1080p，只下载 4K 时请先点右上角的「4K」。
3. 要在图录中查看无字静帧，将静帧包解压到工程根目录，确认能找到 `UHD/01.png`。也可以用下面的命令自行生成。
4. 双击 [index.html](index.html)。空格播放或暂停，左右方向键切镜，F 全屏，M 静音。点击「逐镜图录」可从任一镜开始放映。

网页版通过 [GitHub Actions](.github/workflows/pages.yml) 发布。构建时从 v1.0.0 下载并校验两版影片和静帧包，再为流畅播放生成带前置索引的 MP4。下载按钮仍指向原始发行文件。

| 时间 | 章节 | 画面 |
| --- | --- | --- |
| 00:00 | 江上初晴 | 纸飞机飞过赣江，望见滕王阁，转入朱红的回廊 |
| 00:12 | 老街过早 | 万寿宫、拌粉、瓦罐汤、白糖糕，还有早点摊上的笑脸 |
| 00:24 | 湖心听风 | 穿过月洞门，在百花洲看石桥、游鱼和荷花 |
| 00:36 | 沿江骑行 | 从八一广场到八一大桥，车铃响过，水雾里浮起一道彩虹 |
| 00:48 | 去乘摩天轮 | 南昌之星、窗外的城市和燕子风筝 |
| 01:00 | 白鹤归处 | 南矶湿地、浅滩上的白鹤，最后再回赣江 |

## 画面与声音

本片沿用[《地府·十八层》](https://github.com/mangooding/DIFU)的 Python、ModernGL、PyAV 与 FFmpeg 制作方式。20 幅新底图由内置 image_gen 生成，另从早期南昌工程沿用飞檐、拌粉、瓦罐汤和早餐摊笑脸四幅图。[底图](art/)和[提示词](art/prompts.md)随工程提供。运镜、水波、反光、热气、花瓣、纸飞机、鸟群和字幕由程序合成。人物与景物主要来自静帧。

场景为艺术重构，建筑比例、桥梁、店铺、轿厢外的景物和相互方位都有创作加工。影片将荷花与候鸟季剪在一起，游览顺序按音乐编排，不能用于实景定位或规划一日路线。原始底图约 1672 × 941，4K 指在 3840 × 2160 画布计算的合成输出尺寸。

原创无旁白配乐《江风捎来一封信》共 36 小节，120 BPM。弹拨、气鸣、敲击音色及水声、车铃等由 [score.py](src/score.py) 合成。随附 24 位立体声 WAV。音乐与镜头均从零秒起算。

## 工程重建

观看影片无需安装依赖。重新渲染时需 Python 3.14、OpenGL 3.3、FFmpeg 与 ffprobe。下列命令在本目录执行。已有字版和配乐可直接用于重建。

```powershell
python -m pip install --target .lib -r requirements.txt
python -B src/render.py proof
python -B src/atlas.py work/proof preview 360 4
python -B src/render.py master
python -B src/finish.py
python -B src/finish.py --check
```

已有影片受写入保护，确认替换时给 master 和 finish.py 的导出命令分别加 `--replace`。master 同时导出 [UHD](UHD/) 的无字中帧，单独重做无字中帧可运行 `python -B src/render.py stills`。工程包含全部渲染输入，安装依赖后可离线重建，无需模型、API 密钥或其他仓库。

- [edit.py](src/edit.py) 定义每镜的节拍、位置、焦距、旋转。每拍 12 帧。配乐与导出检查按全长 72 秒设定。
- [camera.frag](src/camera.frag) 处理镜头与光线。[flight.py](src/flight.py) 使用三维折纸网格、景深和有翼关节的飞鸟。[motes.py](src/motes.py) 绘制花瓣和水珠。
- 更改字幕后运行 `python -B src/typeplates.py`。重排依赖 Windows 上的华文中宋、华文行楷、华文楷体和 Times New Roman。已附透明字版，无需安装字体即可直接渲染。
- 更改镜名、章名、时长或原画后运行 `python -B src/guide.py` 更新网页索引和缩略图。图录短注也在该文件中。
- 重编配乐时运行 `python -B src/score.py` 后执行 `python -B src/finish.py --rescore`，保留原视频流。工程未使用外部音乐录音。

## 许可

[MIT 许可](LICENSE)适用于 `src/` 内的程序与着色器，以及网页播放器的 HTML、CSS 和 JavaScript 代码。影片、图像、字版、音乐混音和文字内容随项目公开，供观看、研究和复现。其他用途请联系 [mangooding](https://github.com/mangooding)。

The MIT license covers the renderer, shaders and web player code. The film, artwork, typeset images, music recording and written content are provided for viewing, study and reproduction of the project and are excluded from the MIT license.
