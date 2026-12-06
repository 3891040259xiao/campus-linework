# City & Campus Linework

把一座城市或一个校园画成白底黑线壁纸。建筑来自实景，中央两行题字分别用中文毛笔字和英文连笔手写。城市以完整英文城名作淡灰背景字，校园保留原色官方校徽。

[观看最终宣传片 · 61 秒](https://github.com/3891040259xiao/campus-linework/raw/refs/heads/main/media/city-campus-linework.mp4) · [AI 技能正文](SKILL.md)

## 复制给能读链接、能生图的 AI

> 请读取 https://raw.githubusercontent.com/3891040259xiao/campus-linework/main/SKILL.md ，为【城市＋国家/地区，或大学＋具体校区】直接生成一张 16∶9 白底黑线壁纸。请核实代表性地标，保留【我点名的景点，可留空】。九宫格正中稍靠下必须有双语艺术字，中文用有提按的毛笔行书，英文用飘逸连笔手写。题字要清楚，不盖塔尖、屋顶或校徽。城市使用完整英文城名作浅灰背景；校园保留官方彩色校徽，并使用经核实的校名缩写作背景。请交付图片，在图外列出地标、来源和实际尺寸。

AI 无法读取网址时，将仓库中的 `SKILL.md` 作为附件发给它。能联网但看到文件元数据时，可从[按仓库 ID 的入口](https://api.github.com/repositories/1486060579/contents/SKILL.md?ref=main)打开 `download_url`。没有生图能力的 AI 可准备提示词，图片需要在生图工具中完成。

## 离线排版

下载仓库，用浏览器打开 [tools/layout.html](tools/layout.html)，或安装 [Python 依赖](requirements.txt)后运行下列命令。请先准备自己的 16∶9 无字建筑图。天空蒙版与原图同尺寸，白色允许文字，黑色保护地标。合成工具不会凭空生成建筑或官方校徽。

```sh
python -m pip install -r requirements.txt
python scripts/compose.py --scene paris.png --city-en "Paris" --city-zh "巴黎" --city-palette indigo --out renders/paris
python scripts/compose.py --scene peking.png --identity official-lockup.png --school "北京大学" --school-en "Peking University" --abbr PKU --out renders/peking
```

默认双语。仅在用户明确要求时使用 `--signature en`、`zh` 或 `off`。艺术字无法居中避让时，工具会报错，请调整底稿或 `--sky` 蒙版后再导出。使用 `--script-font`、`--brush-font` 可替换字体。输出包括完整 4K、去白边版和预览，不覆盖已有文件。

[Allura 许可](assets/Allura-OFL.txt) · [马善政字体许可](assets/MaShanZheng-OFL.txt)。字体许可仅适用于相应字体。使用他校标识、参考照片或对外传播视频配乐时，须分别核对其使用授权。

宣传片展示纽约、北京、上海、悉尼以及清华、北大、浙大、南大的艺术组合线稿。速绘根据底图笔画重建。配乐取自项目提供的参考视频，经剪辑和音频处理；仓库不提供独立音轨或音乐再使用许可。项目独立制作，未获校方背书。
