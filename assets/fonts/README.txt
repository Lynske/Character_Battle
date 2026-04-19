字体文件说明
=============

为了确保打包后的游戏在其他电脑上也能正确显示中文，需要将中文字体文件放到此文件夹中。

当前支持的字体文件：
- assets/font/SourceHanSerifCN-Regular-1.otf（思源宋体，推荐）
- assets/fonts/SimHei.ttf（黑体）
- assets/fonts/SourceHanSansSC.ttf（思源黑体）
- assets/fonts/msyh.ttf（微软雅黑）

推荐下载：
1. 思源宋体（免费开源）：https://github.com/adobe-fonts/source-han-serif/releases
   下载后解压，找到 "SourceHanSerifCN-Regular-1.otf" 或类似文件
   放到 assets/font/ 文件夹

2. 思源黑体（免费开源）：https://github.com/adobe-fonts/source-han-sans/releases
   下载后解压，找到 "SourceHanSansSC-Regular.otf" 或类似文件
   重命名为 "SourceHanSansSC.ttf" 放到 assets/fonts/ 文件夹

3. 或者从 Windows 系统字体目录复制：
   C:\Windows\Fonts\msyh.ttc → 重命名为 msyh.ttf
   C:\Windows\Fonts\simhei.ttf

注意：
- 只需要放入一个字体文件即可
- 字体文件会被打包到游戏中
- 如果没有字体文件，游戏会尝试使用系统字体（可能在某些电脑上无法显示中文）
