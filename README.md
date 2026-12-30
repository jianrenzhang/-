# 程序员 AI 提示词抖音

裁切聊天气泡图文，外加按截图高度裁好的成片。内容是后端让 AI 改前端时实际发出去的短指令。视频按一张张裁切后的气泡截图来切，从第一句直接开始。短句截图居中，两侧留深色。

## 成品

- 图文：`output/tuwen/01.png` 起，按文件名顺序
- 视频：`output/video/programmer-prompt-douyin.mp4`
- 规格：1080×216，30fps
- 发布文案：`POSTING.md`

成片是静音的。发抖音时在曲库自行加歌。

## 重新生成

```bash
npm install
npm run build
```

需要本机已安装 Microsoft Edge 和 ffmpeg。改文案时编辑 `tuwen.json` 后再运行 `npm run build`。
