# 岁笺 · 丁未羊年动态封面

解压后选单个 **MP4** 去[微信红包封面开放平台](https://cover.weixin.qq.com/)预览。每段 3 秒，960 × 1280，24 帧/秒，H.264/AVC、YUV 4:2:0，静音。文件内不含祝福语、头像或「开」按钮。预览 GIF 经过缩小和减色，仅供快速查看。整个下载包不能作为 PNG 序列帧 ZIP 上传。

| 文件名 | 画面 |
| --- | --- |
| gilt.mp4 | 金角流云 · 光沿着盘角游走，金箔随风升起 |
| moon.mp4 | 青山共月 · 仙鹤掠过圆月，山间雾气轻移 |
| persimmon.mp4 | 好柿临门 · 毛毡梅花和花瓣从小羊身边飘落 |

三幅原画由 AI 生成，动效由代码逐帧绘制。样片用于设计参考，未经过微信审核。正式发布应准备自有或已授权的创作、保留权利证明，检查是否与现有封面雷同。请在手机上核对各帧的遮挡与裁切，并按[制作规范](https://cover.weixin.qq.com/cgi-bin/mmcover-bin/readtemplate?t=page/index.html#/doc?page=design)及[审核标准](https://cover.weixin.qq.com/cgi-bin/mmcover-bin/readtemplate?t=page/index.html#/doc?page=standard)提交。

若要替换画稿，可在完整项目根目录运行下列命令，按构图修改对应的 JS 动效轨迹。运行需要 Python 3.10+、Playwright、Chrome、FFmpeg 和 ffprobe。

```sh
python tools/motion/render.py --scene moon --art my-cover.jpg --out-dir my-loop
python tools/motion/render.py --scene moon --check --out-dir my-loop
```
