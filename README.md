<h1 align="center">岁笺 · 羊年红包封面工坊</h1>

<p align="center">
  <a href="https://quizwink.com/hongbao/"><strong>在线制作</strong></a>　·　<a href="https://quizwink.com/hongbao/#generate">AI 生成封面</a>　·　<a href="https://quizwink.com/hongbao/#motion">动态封面</a>　·　<a href="https://quizwink.com/hongbao/#skill">安装 Skill</a>　·　<a href="#deploy">部署网站</a>
</p>

<p align="center">
  <a href="https://taorobotics.github.io/hongbao-studio/">简体中文</a> · <a href="https://taorobotics.github.io/hongbao-studio/?lang=zh-Hant">繁體中文</a> · <a href="https://taorobotics.github.io/hongbao-studio/?lang=en">English</a> · <a href="https://taorobotics.github.io/hongbao-studio/?lang=ja">日本語</a>
</p>

<p align="center">
  选一幅羊年画稿，或换上自己的画。先看聊天气泡里露出哪一部分，再看拆红包时羊角会不会挡住祝福。<br>
  套用模板、制作贺卡和下载动态原版可离线完成。也可以用自己的图片 API 在线画一张新封面。
</p>

<p align="center">
  <a href="https://quizwink.com/hongbao/"><img src="preview.png" width="1200" alt="岁笺 · 金角流云、青山共月、好柿临门三款羊年红包封面预览"></a>
</p>

<h3 align="center"><img src=".github/readme/rule-left.svg" width="58" alt="">&ensp;赞助商 · LinoRoute&ensp;<img src=".github/readme/rule-right.svg" width="58" alt=""></h3>

<p align="center">
  <a href="https://linoroute.com/"><img src=".github/readme/linoroute-api.svg" width="49%" alt="LinoRoute · AI API 中转站，查看接入方式"></a>
  <a href="https://shop.linoroute.com/"><img src=".github/readme/linoroute-shop.svg" width="49%" alt="LinoRoute · AI 会员代充，查看会员套餐"></a>
</p>

<p align="center">
  <a href="https://linoroute.com/">API 中转站</a>按用量计费。<a href="https://shop.linoroute.com/">AI 会员代充</a>不含 API 额度，暂不支持在中国大陆购买或使用。<br>
  <sub>用岁笺试排和导出图片，无需购买以上服务。</sub>
</p>

### 目录

[**01　试做一张封面**](#start)<br>
[**02　三款画稿与配方**](#templates)<br>
[**03　交给 AI 助手继续编辑**](#skill)<br>
[**04　本地运行与添加模板**](#develop)<br>
[**05　微信使用说明与素材许可**](#license)

<a name="start"></a>

## 01　试做一张封面

下载项目并解压，在浏览器中打开 [index.html](index.html)。如果你正在 GitHub 上看源码，可以从仓库首页选择 **Code → Download ZIP**。

1. 选择「青山共月」，点「套用」，把祝福语改为「月圆人亦圆」。
2. 切换「拆红包」和「聊天气泡」。试着调整顶部留白，让两只羊相触的鼻尖在小图里也看得清。放大后可以上下、左右调整取景。
3. 选「下载纯图封面」保存画稿，或选「下载带字贺卡」把祝福印在图上。想下次接着改，再点「保存配方 JSON」。

| 想做什么 | 保存什么 | 文件里有什么 |
| --- | --- | --- |
| 准备微信封面素材 | 纯图封面 JPG | 957 × 1278 像素，最多 500,000 字节。保留画稿，不带模拟头像、祝福和开钮 |
| 预览动态主封面 | 「动态」里的 MP4 | 3 秒静音循环，使用内置原画。另有 GIF 供预览 |
| 发一张图给亲友 | 带字贺卡 JPG | 画稿、年份和自定义祝福 |
| 换一台设备接着改 | 配方 JSON | 款式、祝福、留白、缩放和取景位置，不含原图 |

选「换自己的画」可载入 15 MiB 以内的 JPG、PNG 或 WebP，替换整幅画。关闭网页前请保存配方，并留好原图。下次点「导入配方」，按「补上原画」的提示选回同一张图。选图失败可以重试。

<a name="generate"></a>

### 用 AI 生成一幅新画

1. 打开[生成面板](index.html#generate)，选朱漆描金、青绿山水或羊毛针毡。改写画面描述，例如「雪后的梅树下，两只小羊凑在一起看一盏小灯」。点「复制绘图提示词」还可带到其他绘图平台使用。
2. 选择 LinoRoute、OpenAI 或自定义兼容接口，填入服务商提供的**图片模型 ID** 和有生图权限的 API Key。自定义地址可填写 `https://你的服务域名/v1` 或完整的 `/images/generations` 地址。确认目标域名与计费规则后，点「生成一张」。
3. 满意后先点「保存原图」，再点「调整并下载」。检查主体是否被昵称、祝福和开钮遮挡，再下载 957 × 1278 的纯图 JPG。原始生图的尺寸和体积可能不适合直接提交微信。生成静态画稿后还可以用[动效脚本](#render-motion)制作个人版 MP4。

每次生成发送一个 [Images API](https://developers.openai.com/api/reference/resources/images/methods/generate) 请求，字段为 `model`、`prompt`、`size` 和 `n=1`。服务需返回 `data[0].b64_json` 或可读取的 HTTPS 图片链接。预设型号仅作起点，可用模型、尺寸与费用以账号权限为准。停止等待无法保证服务商终止任务或停止计费。

**密钥与画稿**　只在受信任的网站或本地副本使用自己的密钥。直接模式从浏览器向所选服务商发送密钥与绘图提示词，不上传个人画稿。换服务、改地址或关闭生成弹窗会清除密钥。密钥不写入浏览器存储、配方或导出文件。不要将密钥放进描述、网页源码、仓库或提供给 AI 助手。

**通过本地服务使用**　如果服务商不允许浏览器跨域，或你希望密钥保留在本地进程中，请使用完整源码包。配置环境变量 `HONGBAO_API_KEY` 和可信的 `HONGBAO_BASE_URL`（默认 `https://linoroute.com/v1`）。例如在 PowerShell 7 中运行下面的命令，在隐藏输入框中输入密钥。

```powershell
$env:HONGBAO_BASE_URL = 'https://linoroute.com/v1'
$env:HONGBAO_API_KEY = Read-Host 'API Key' -MaskInput
try { python -X utf8 tools/local_studio.py }
finally { Remove-Item -LiteralPath Env:HONGBAO_API_KEY }
```

打开 [127.0.0.1:8787](http://127.0.0.1:8787/#generate)，确认服务商后填写图片模型。按 Ctrl+C 停止。本地服务仅监听本机，只向配置好的上游转发生成请求。需要换服务商时请连同密钥一起更换，然后重新启动。

<a name="templates"></a>

## 02　三款画稿与配方

<a name="motion"></a>

### 三秒里的羊年

<p align="center">
  <a href="skills/hongbao-studio/assets/motion/gilt.mp4"><img width="31%" src="skills/hongbao-studio/assets/motion/gilt-preview.gif" alt="金角流云，金光绕过羊角，沿着云纹散开"></a>
  <a href="skills/hongbao-studio/assets/motion/moon.mp4"><img width="31%" src="skills/hongbao-studio/assets/motion/moon-preview.gif" alt="青山共月，三只仙鹤掠过圆月，薄雾在山谷流动"></a>
  <a href="skills/hongbao-studio/assets/motion/persimmon.mp4"><img width="31%" src="skills/hongbao-studio/assets/motion/persimmon-preview.gif" alt="好柿临门，毛毡梅花和花瓣绕着小羊飘落"></a>
</p>

| 金角流云 · 金光绕角 | 青山共月 · 仙鹤过月 | 好柿临门 · 梅花轻落 |
| --- | --- | --- |
| [原版 MP4](skills/hongbao-studio/assets/motion/gilt.mp4) · [预览 GIF](skills/hongbao-studio/assets/motion/gilt-preview.gif) | [原版 MP4](skills/hongbao-studio/assets/motion/moon.mp4) · [预览 GIF](skills/hongbao-studio/assets/motion/moon-preview.gif) | [原版 MP4](skills/hongbao-studio/assets/motion/persimmon.mp4) · [预览 GIF](skills/hongbao-studio/assets/motion/persimmon-preview.gif) |

在[网页的「动态」视图](index.html#motion)点画面播放或暂停。三个 MP4 均为 960 × 1280、24 帧/秒、3 秒、H.264、YUV 4:2:0，无音轨。上图是 270 × 360 的轻量 GIF。网页里的换画、取景和祝福只调整静态作品。想把动效套在自己的画上，见[动效制作](#render-motion)。

### 静态试样

| 款式与原画 | 画风 | 纯图封面 | 带字贺卡 | 可编辑配方 |
| --- | --- | --- | --- | --- |
| [金角流云](skills/hongbao-studio/assets/gilt.png) | 朱漆描金 | [封面 JPG](examples/gilt-cover.jpg) | [瑞气盈门](examples/gilt-card.jpg) | [gilt.json](examples/gilt.json) |
| [青山共月](skills/hongbao-studio/assets/moon.png) | 青绿山水 | [封面 JPG](examples/moon-cover.jpg) | [岁岁相守](examples/moon-card.jpg) | [moon.json](examples/moon.json) |
| [好柿临门](skills/hongbao-studio/assets/persimmon.png) | 羊毛针毡 | [封面 JPG](examples/persimmon-cover.jpg) | [柿柿如意](examples/persimmon-card.jpg) | [persimmon.json](examples/persimmon.json) |

也可以直接导入[「月圆人亦圆」示例配方](example-moon.json)，看看同一款画稿换上五个字的效果。三幅示例原画由 AI 生成，[生图提示词](skills/hongbao-studio/assets/prompts.json)随项目提供。

<a name="skill"></a>

## 03　交给 AI 助手继续编辑

在[安装 Skill](index.html#skill)中分别复制安装和试用提示词。静态部署版提供独立 ZIP 并自动填入本站下载地址。离线时请将独立 ZIP 作为附件，或将项目文件夹作为助手的工作目录。

**安装指令**

```text
请为当前 AI 助手安装 hongbao-studio Skill。
https://github.com/taorobotics/hongbao-studio/tree/main/skills/hongbao-studio
离线时使用当前项目的 skills/hongbao-studio 目录，或解压附件 hongbao-studio-skill.zip。
阅读 SKILL.md，按当前环境安装完整目录，保留已有修改。
在 Skill 目录运行 python -X utf8 scripts/studio.py --list，验证三款模板。
用「青山共月」制作一份离线试样，告诉我结果。若无法完成，请说明原因。
```

手动安装时，将完整的 [hongbao-studio](skills/hongbao-studio/) 文件夹复制到目标项目的技能目录。保留 `assets/`、`scripts/` 和 `SKILL.md` 的相对位置。

| 客户端 | 项目中的入口文件 |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `.agents/skills/hongbao-studio/SKILL.md` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/hongbao-studio/SKILL.md` |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `.github/skills/hongbao-studio/SKILL.md` |

这些是支持 Agent Skills 的客户端可用的项目目录。能否执行脚本、打开浏览器或生成新的画稿，取决于客户端版本和运行环境。

**试用指令**

```text
请用 hongbao-studio 的「青山共月」做一张给家人的羊年贺卡。
写上「月圆人亦圆」，保留两只羊鼻尖相触的细节。
给我可以离线预览的 HTML 和能导回网页的 JSON 配方。
```

<a name="develop"></a>

## 04　本地运行与添加模板

<a name="deploy"></a>

### 部署静态网站

在项目根目录运行 `python -B tools/package.py`，将 `output/site/` 中的网页和独立 Skill ZIP 一起部署，或在站点根目录解压 `output/hongbao-site.zip`。入口分别是 `#generate`、`#motion` 和 `#skill`。子目录部署也可使用。GitHub Pages 用户可在仓库的 Pages 设置选择 GitHub Actions，通过[发布工作流](.github/workflows/pages.yml)测试和部署。

静态页面由每位使用者自行填写密钥。不要在部署配置中给客户端注入共享密钥。源码包附带的本地服务仅供个人电脑运行。图片接口和服务商返回的图片地址需要允许浏览器跨域读取，预览链接无法读取时可手动保存再导入。

### 在本地开发

页面语言由 `?lang=zh-Hant`、`?lang=en` 或 `?lang=ja` 设置，默认简体中文。可从页面顶部切换。词典位于 [assets/locales](skills/hongbao-studio/assets/locales/)，源文案使用简体中文。更新翻译后执行 `python tests/check_languages.py`，检查各语言的移动和桌面布局。

已有的 `index.html` 可直接打开。要用脚本生成页面，请在项目根目录使用 Python 3.10 或更高版本。脚本只用标准库，输出文件名如已存在，请另取新名。

```sh
python -X utf8 skills/hongbao-studio/scripts/studio.py --list
python -X utf8 skills/hongbao-studio/scripts/studio.py --template moon --wish "月圆人亦圆" --out family.json
python -X utf8 skills/hongbao-studio/scripts/studio.py --recipe family.json --out family.html
python -X utf8 skills/hongbao-studio/scripts/studio.py --template moon --out moon.mp4
```

用自己的画时，在生成 JSON 和 HTML 的两条命令末尾分别加上 `--art "my-art.png"`。**HTML 会嵌入原始图片**，其中可能包含拍摄信息。对外分享前请检查。只想分享成品时，在浏览器里下载 JPG。

**添加一款模板**　将拥有使用和分发权的 PNG 放入 [assets](skills/hongbao-studio/assets/)，例如 `papercut.png`。复制[模板清单](skills/hongbao-studio/assets/templates.json)中的一条记录，把 `id` 改成 `papercut`，更新名称、图片描述、配色、默认祝福和取景参数，记录素材来源及许可。

静态模板可以不附视频。要提供动态原版，再把 `papercut.mp4` 和可选的 `papercut-preview.gif` 放到 [assets/motion](skills/hongbao-studio/assets/motion/)，修改清单里的 `motion` 动效名称。

<a name="render-motion"></a>

### 用自己的画制作动效

从网页导出自选画稿的纯图，另存为 `my-cover.jpg`。完整源码包中的[渲染脚本](tools/motion/render.py)会将其居中裁为 3:4，叠加所选场景的动效。安装 Python Playwright、Google Chrome，并让命令行能找到包含 libx264 的 FFmpeg 和 ffprobe。生成已有成片的副本只需上节的 Skill 命令。

```sh
python -m pip install playwright
python tools/motion/render.py --scene moon --art my-cover.jpg --out-dir my-loop
python tools/motion/render.py --scene moon --out-dir my-loop --check
```

位置按原画设计。换图后，按画面对齐[盘角光路](tools/motion/gilt.js)、[仙鹤和月亮](tools/motion/moon.js)或[花瓣轨迹](tools/motion/persimmon.js)，另选新目录再渲染。检查整段动画有没有挡住头像、祝福或主角。脚本逐帧绘制后输出 MP4 和预览 GIF。运行 `python tools/motion/render.py --check` 会检查三份内置 MP4 的容器、编码、时长、画幅、帧数、码率和循环接缝。不带参数运行会重建并替换三份内置视频和 GIF。

**重建网页版**　网页和 Skill 使用同一份清单、[界面模板](skills/hongbao-studio/assets/studio.html)与[绘制逻辑](skills/hongbao-studio/assets/studio.js)。改完后运行以下命令，打开新文件，检查四种静态视图、动态播放和配方回读。

```sh
python -X utf8 skills/hongbao-studio/scripts/studio.py --out gallery-new.html
```

运行 `python tests/check_skill.py` 和 `python tests/check_local_studio.py` 验证 CLI 与本地服务。在装有 Python Playwright、Pillow、Chrome 和 Playwright WebKit 的环境中运行 `python tests/check_generator.py` 与 `python tests/check_ui.py` 验证生成、配方、界面与下载。测试使用模拟接口，不消耗 API 额度。确认新页面无误后，用它更新根目录 `index.html` 再重新打包。构建 Quizwink 工具箱内的入口页时使用 `python skills/hongbao-studio/scripts/studio.py --portal --out portal.html`。将入口改名为 `index.html`，同目录放置 `hongbao-studio.zip` 和 `hongbao-studio-skill.zip`，上一级是工具箱首页。

<a name="license"></a>

## 05　微信使用说明与素材许可

岁笺是独立的设计工具。网页里的拆红包和聊天气泡是构图示意，下载的 JPG 不能直接在微信里领取。计划正式发放时，请到[微信红包封面开放平台](https://cover.weixin.qq.com/)核实资格、预览真机效果，按平台要求提交审核、购买和发放。

按[微信官方制作规范](https://cover.weixin.qq.com/cgi-bin/mmcover-bin/readtemplate?t=page/index.html#/doc?page=design#制作规范)，动态主封面可使用 MP4 或 PNG 序列帧 ZIP。本项目选用 MP4，建议比例 3:4，分辨率低于 4K，成片 1–3 秒，H.264/AVC、YUV 4:2:0，最高 30 帧/秒、3000 kbit/s、20 MB。GIF 仅作预览，整套素材包也不能作为序列帧 ZIP 上传。技术检查通过后仍需在微信中实测、送审。

微信[审核标准](https://cover.weixin.qq.com/cgi-bin/mmcover-bin/readtemplate?t=page/index.html#/doc?page=standard)要求避免与已发布封面雷同。请使用原创或具备有效授权的素材，保留创作过程与权利证明。只改配色或祝福语仍有退回风险。

| 内容 | 许可与来源 |
| --- | --- |
| 项目代码 | [MIT 许可证](LICENSE) |
| 界面字体 | [Manrope](skills/hongbao-studio/assets/fonts/OFL-Manrope.txt) 和 [Noto Sans SC](skills/hongbao-studio/assets/fonts/OFL-NotoSansSC.txt)，采用 SIL OFL 1.1 |
| 示例画稿和品牌图形 | 详见[素材说明](ASSETS.md)。LinoRoute 赞助卡沿用 Quizwink 开源工具箱的插画，品牌商标归各自权利人所有 |

[产品规划与后续开发计划](PLAN.md)　·　[Quizwink 开源工具箱](https://quizwink.com/)
