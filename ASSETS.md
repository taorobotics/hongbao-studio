# 岁笺的代码与素材

本项目的程序、界面代码与原创装饰图形沿用 Quizwink 系列的 [MIT 许可](LICENSE)。代码许可没有对其他人的商标、肖像或用户导入的作品作出授权。

| 文件 | 来源与使用说明 |
| --- | --- |
| `skills/hongbao-studio/assets/{gilt,moon,persimmon}.png` | 使用内置图像生成工具制作的三幅示例画稿，创作说明见 [prompts.json](skills/hongbao-studio/assets/prompts.json)。供试排与设计参考。公开发放前应核实素材来源、权利、平台要求及与其他封面的相似性。 |
| `examples/` 和 `preview.png` | 网页导出的示例、配方和操作界面预览。模拟按钮、头像、昵称不进入下载的封面。 |
| `skills/hongbao-studio/assets/motion/` | 由三款示例的纯图 JPG 和 [Canvas 动效脚本](tools/motion/)生成的静音 MP4 与预览 GIF，沿用示例原画的使用范围。羊角反光、飞鹤、烟雾、瀑布与梅花由代码逐帧绘制，使用 FFmpeg 编码。视频不含音乐、赞助商标识或模拟微信控件。 |
| `skills/hongbao-studio/assets/fonts/` | Manrope 和 Noto Sans SC 的本地 WOFF2。附 [Manrope](skills/hongbao-studio/assets/fonts/OFL-Manrope.txt) 及 [Noto Sans SC](skills/hongbao-studio/assets/fonts/OFL-NotoSansSC.txt) 的 SIL OFL 1.1 许可。中文子集覆盖界面和示例，其他祝福文字由系统字体补充。 |
| `skills/hongbao-studio/assets/ui/` | 云与 Quizwink 标识沿用 [Quizwink 工具箱](https://github.com/taorobotics/quizwink-home)。GitHub 图标来自 SVG Picker 收录的 [TheSVG](https://thesvg.org/icon/github)。LinoRoute 双卡插画沿用 [教育书架](https://github.com/taorobotics/AI_Education) 的赞助商素材。 |
| `.github/readme/` | 装饰分隔线与 LinoRoute 赞助商双卡来自 Quizwink 工具箱。相关商标和品牌素材归各自权利人所有。 |

赞助商入口只出现在工具界面和项目介绍中。试排、导入与导出均在本机运行。可选的 AI 生图会把绘图提示词发送给使用者选定的图片服务商，不发送自选原画。生成结果的使用范围需结合所选服务的条款和实际内容核实。

## 字体维护

更新界面或样例后，将可变字体 `NotoSansSC.ttf`、`NotoSansTC.ttf`、`NotoSansJP.ttf` 和 `Manrope.ttf` 放在同一目录，用带有 `fonttools[woff]` 的 Python 执行 `python tools/subset_fonts.py /path/to/NotoSansSC.ttf` 生成三档静态字重，然后按 [README](README.md#develop) 重新打包网页。繁体和日文子集与简体字库沿用相同的 Noto Sans CJK OFL 1.1 许可。现有单文件和 Skill 运行时均无需安装字体工具。
