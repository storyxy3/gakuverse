# gakuverse

《学园偶像大师》的非官方 3D 演出播放器。在电脑上播放游戏里的 Live，可以拍照、调镜头，并能运行 GakuLoader 的官方插件。

## 下载

到 [Releases](https://github.com/storyxy3/gakuverse/releases) 下载最新的 `gakuverse-<版本>-win64.zip`，解压到任意文件夹，双击 `TrueEnd.exe`。不需要安装，也不需要游戏本体。

## 运行要求

- Windows 10 或 11，64 位
- 支持 DirectX 11 的显卡
- 网络：第一次播放某首歌时，从游戏的官方服务器下载素材，之后存在程序目录的 `cache` 里
- 插件面板需要 Microsoft Edge WebView2 运行库（Windows 11 自带）

## 使用

- **曲库**：选歌、选演出版本和偶像后开始播放。返回曲库不需要重启。
- **拍摄模式**：在曲库右上角进入，可以摆姿势、调镜头和灯光后拍照。
- **插件**：在“设置 → 插件 → 管理插件”里一键安装官方插件，再打开 GakuLoader 并重启一次。插件从各自作者的 GitHub Releases 下载，安装前会校验 SHA-256。下载慢时可以填镜像前缀，也可以把手动下好的压缩包放进 `GakuLoader/downloads`。
- **演出资料**：程序内置一份歌曲和演出列表，启动时从 [Gakumas-master](https://github.com/storyxy3/Gakumas-master) 检查有没有新的。

### 更新 v1.0.1 的插件清单

退出播放器，备份安装目录下的 `Tools/plugins.csv`，再用[这份清单](Tools/plugins.csv)替换它。重启后，在“管理插件”中选择 GakuSRM v0.4.1 并安装。替换清单只会更新可选版本，已安装的 DLL 不会随之改变。

[GakuSRM v0.4.1](https://github.com/yunjiansky-a11y/GakuSRM/releases/tag/v0.4.1) 默认在面板可见时每日检查更新。发现新版后可从面板前往发布页下载。

### Live 动作接管与景深

1. 在“管理插件”中选择 [54yq 的 GakuMotion fork-v5.0.13](https://github.com/54yq/GakuMotion/releases/tag/fork-v5.0.13)，启用 GakuLoader 并重启。此版本提供实验性的 Live 接管。
2. 等角色出场、演出正常播放后按 Ctrl+M，在“Live 接管”页点击“启动 Live 接管”。如需使用插件运镜，先将播放器的自由镜头切回原演出镜头，释放镜头控制权。
3. 接管成功后，如果画面失焦，可在“舞台”中勾选“关闭 Live 景深”。这个开关仅在接管期间可用，无法单独控制播放器的自由镜头。

如果按钮为灰色，先结束拍照并恢复播放。若日志显示同一地址的 `OutGame.OnNodeWillChange` 返回 0、`OutGame.OnNodeDidChange` 返回 -5，说明插件启动时发生回调冲突，切换歌曲无法解决。反馈时请提供曲目、演出版本、时间点和面板提示，以及 `GakuLoader/Logs/gakuloader.log` 中带有 `[GakuMotion][LiveGuard]`、`[GakuMotion][LiveProbe]` 或 `[GakuMotion][CaptureGuard]` 的相关行。

### 快捷键

| 按键 | 作用 |
|---|---|
| 空格 | 播放或暂停 |
| ← → | 后退或前进一秒 |
| Shift + ← → | 暂停并逐帧移动 |
| F2 | 隐藏界面 |
| F3 | 截图 / 拍照 |
| F4 | 全屏 |
| H | 帮助 |
| Esc | 关闭面板 |
| F1 | GakuLoader 面板（开启 GakuLoader 时） |

F1 和 F6 到 F12 留给 GakuLoader 及其插件。

## 许可与来源

本仓库只发布安装包和说明。安装包里的第三方组件：

- **GakuLoader**（GPL-3.0）：为本播放器修改过启动方式，修改后的源码随每个 Release 一起提供。
- **FFmpeg**（GPL-3.0，gyan.dev 的 essentials 构建，未修改）：用于录制视频，许可证文本在安装包内。
- **插件**不随安装包分发，由用户在程序里从作者的官方地址下载，各自遵循原许可证。

## 声明

这是爱好者制作的非官方工具，与万代南梦宫娱乐和 QualiArts 没有任何关系。游戏内容的版权属于原权利人。安装包不含游戏的歌曲、模型和舞台，这些由程序从游戏官方服务器按需下载；程序图标和原版渲染着色器包取自游戏。
