# 一城一校 · City & Campus Linework

用黑白线条画出一座城、一所学校里最熟悉的风景。选一座城市，英文城名会隐入天际线；选一所学校，中央保留校徽和中英文校名。

[给 AI 的技能入口](https://api.github.com/repositories/1486060579/contents/SKILL.md?ref=main)使用仓库 ID，仓库改名后也能使用。如果打开后看到文件信息，让 AI 跟随其中的 `download_url` 读取技能正文即可。

## 为自己的城市生成壁纸

把下面这段发给能读链接、能生图的 AI，只换城市和国家或地区即可。

> 请读取 https://api.github.com/repositories/1486060579/contents/SKILL.md?ref=main 里的技能正文（如看到文件信息，请打开 download_url），为【城市、国家或地区】生成 16∶9 白底黑线壁纸。我想保留【可填最想看到的景点】。先核实当地有代表性的或热门的景点，画好完整天际线，再把中英文手写城名放到中央靠下的自然空隙。地标多时移动或缩小题字。用淡灰色完整英文城名做景深背景。请直接出图，在图外列出入画地标与来源。

![巴黎黑白线稿壁纸，PARIS 位于铁塔和圣母院后的天空中](examples/paris-preview.jpg)

巴黎示例用了五处有辨识度的建筑，塞纳河连接两侧。其他城市可以选老街、海岸、桥梁或山体，数量随构图而定。[巴黎地标与来源](examples/paris.md) · [可直接复制的城市提示词](prompts/city.zh.txt)

![东京塔和晴空塔之间可以辨认富士山，前景保留雷门、东京站和彩虹桥](examples/tokyo-preview.jpg)

[东京与京都选景示例](examples/tokyo-kyoto.md)展示如何区分市内地标和市外远景，以及怎样在不改动建筑的前提下调整题字。

**精确排字**　先让 AI 画一张无字线稿。下载仓库后，在浏览器打开 [离线排版工具](tools/layout.html)，选择“城市”，载入线稿并输入完整英文名。可填写中文城名、切换签名语言和配色或上传有使用权的书法字体。也可以在安装依赖后运行以下命令。城市模式不需要透明校徽。

```sh
python scripts/compose.py --scene examples/paris-scene.jpg --city-en "Paris" --city-zh "巴黎" --city-palette duotone --out renders/paris
```

以九宫格中央靠下为题字首选位置。有空间时可接近一格大，背景较满时让字适当移位或缩小。离线网页与命令行均保护原线稿，找不到安全位置会提示已省略前景签名。可用 `--city-signature en|zh|both|off` 选语言或关闭签名。工具附 [Allura 手写字体](assets/Allura-OFL.txt)，中文使用本机行楷。缺字时可用 `--brush-font` 指定包含目标汉字且有权使用的字体，例如 [Ma Shan Zheng](https://github.com/google/fonts/tree/main/ofl/mashanzheng)。网页也可载入本地字体。

例如把 `--city-en` 的值换为 `"San Francisco"`，程序会保留两个词，按整体宽度缩放。线稿也要换成对应城市的实景创作。以下校园模式与原有调用方式相同。

## 为大学校园生成壁纸

把学校名和校区名发给能生图的 AI，用三至五处真实地标画一张白底黑线的校园壁纸。中央保留官方校徽与中英文校名，浅灰色英文缩写藏在建筑和树冠后方。

![虚构示例大学的壁纸，中央蓝色标识，背景为浅灰 EXU，前景为黑色校园线稿](examples/style-preview.jpg)

*上图的学校、建筑和标识均为虚构示例。换学校时请同时替换校徽、校名、缩写和建筑。*

### 校园版指令

复制下面一段，只替换学校和校区。在支持读取链接和生成图片的 AI 中开启新对话，直接发送即可。

> 请读取 https://api.github.com/repositories/1486060579/contents/SKILL.md?ref=main 里的技能正文（如看到文件信息，请打开 download_url），为【学校全称】的【校区名称】生成一张 16∶9 校园壁纸。从该校官网或我上传的照片中核实三至五处地标，用黑白线稿绘制，保留中央官方彩色校徽与中英文校名，让浅灰大缩写退到建筑后方。请直接出图，并在图外列出地标名称和参考来源。

不用安装插件，也不用训练模型。这条指令让 AI 在当前对话中按照仓库的说明工作。没有公开链接时，也可以把解压后的 `SKILL.md` 和示例预览图直接上传给 AI。

| 对方的 AI 能做什么 | 怎么使用 |
| --- | --- |
| 可以打开链接，也能生图 | 发送上面的指令。有些 AI 只看仓库首页，可以再把 [技能正文](SKILL.md) 的文件链接发给它。 |
| 可以生图，打不开仓库 | 复制[通用生图提示词](prompts/wallpaper.zh.txt)，填好学校和校区，附上示例图、校方透明标识和校园照片。 |
| 只能聊天或检索 | 让它按技能核对校名、地标和来源，填写[无字线稿提示词](prompts/linework.zh.txt)。把填好的提示词和参考照片交给能生图的工具，再按下节排版。 |

## 如何保证校徽和校名准确

先让 AI 生成中央留白的**无字建筑线稿**，再把学校提供的透明校徽与中英文标准字组合原样叠上去。没有官方缩写就留空。未取得标识时可以先交付留白稿。

1. 下载整个仓库并解压，用桌面浏览器打开 [tools/layout.html](tools/layout.html)。下载到本地后双击即可，无需联网。
2. 选择 16∶9 无字线稿、透明标识 PNG，填入核实过的缩写。可先用 [示例线稿](examples/scene.jpg)、[示例标识](examples/demo-identity.png) 和 `EXU` 试做。有树枝悬在天空上方时，可另外载入[示例天空蒙版](examples/sky.png)。
3. 对照照片检查屋顶、窗列和入口，移动中央标识并调整缩写深浅。分别下载 **4K PNG** 和 **去白边 PNG**。去白边只裁外围近白像素，会改变长宽比；前者适合作为标准 16∶9 桌面壁纸。

## 用 Python 复现示例

在仓库根目录运行以下命令。输出目录应是新目录，已有同名导出文件会受到保护。

```sh
python -m pip install -r requirements.txt
python scripts/compose.py --scene examples/scene.jpg --identity examples/demo-identity.png --sky examples/sky.png --abbr EXU --school 示例大学 --brand-width 0.27 --out renders/demo
```

生成 `wallpaper-4k.png`（3840 × 2160）、`wallpaper-trim.png`（按内容裁切）和 `preview.png`（1440 × 810）。线稿的原始细节取决于生图工具的实际输出。运行 `python tests/smoke.py` 可以检查两种输出的尺寸、裁切像素和防覆盖功能。

换学校时替换输入图片和缩写即可。复杂树冠可以用与原稿同尺寸的黑白蒙版指定哪些区域能显示字母，白色表示天空，黑色保护建筑和树木。未提供蒙版时工具会自动估计天际线。可用 `--font` 指定本机粗体字体，用 `--brand-y` 和 `--strength` 微调。更多参数见 `python scripts/compose.py --help`。

## 分享与素材

欢迎把这个技能链接发给别人，用于生成自己学校的壁纸。公开的示例只用于演示构图。本仓库未附任何真实学校的官方校徽或实景照片。使用学校标识、摄影作品或发布成品前，请核对相应来源的使用条件。
