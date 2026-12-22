# Live 兼容性补丁（供播放器维护者评估）

适用于 v1.0.1 对应的 Unity 源工程。公开仓库只有发布资料，以下匹配条件来自 Windows 包的类型和方法信息，尚未对原工程编译。脚本只输出供审阅的 diff，源码结构不匹配时会报错。播放器用户无需运行。

在工程根目录执行，按实际位置调整路径。请在同一个 Git 工作区中使用可编辑的 URP 包。

```sh
python /path/to/patches/live.py . Packages/com.unity.render-pipelines.universal > live.diff
git apply --check live.diff
```

确认以下条件再执行 `git apply live.diff`，用 Unity 生成新文件的 .meta，重新构建 Windows IL2CPP 发行版。

## GakuMotion fork-v5.0.13

两次启动日志都显示同一个插件先成功注册 OnNodeWillChange，随后在相同地址注册 OnNodeDidChange 时返回 -5。[CaptureGuard](https://github.com/54yq/GakuMotion/blob/fork-v5.0.13/src/GkCaptureGuard.hpp#L603-L632) 随即回滚，无法继续安装 Live 拍照保护。LiveProbe 此后仍能识别演出和暂停状态。

补丁为 OutGameScenePresenter 的三个回调分别写入不同的 volatile 状态，防止相同实现被折叠到一个地址。保留原方法体以及加载器的冲突检查。请确认这些方法在发布构建中保留独立入口，必要时在三个方法上加 NoInlining。

- 冷启动后确认三个 OutGame 入口地址各不相同，状态均为 0，LiveGuard 输出 manual_metadata=1、auto_metadata=1、installed=1。
- 分别从播放与暂停状态接管、退出，确认角色动作和原播放状态恢复。拍照期间仍应拒绝接管。返回曲库再换歌测试。

## 自由镜头

假设失焦来自 Live 时间轴驱动的 VLDOF。请确认 DirectorCamera.Begin 在实际覆盖视图后设置 viewApplied，且自由模式值为 free。确认 DoVLDOF 返回 false 时调用方继续使用源图像，并且没有必须初始化的输出。若条件不符，请按真实渲染路径调整插入点。

仅为当前帧的自由镜头跳过 VLDOF。End 和释放视图时清除标记，保留原分镜焦点参数与其他后处理。若 URP 是独立仓库，可将 LiveFreeCameraDof.cs 放在该包 Runtime 下，再手工移植三个源文件的改动。

- 找到原演出有明显焦点切换的段落，反复测试切入自由镜头、拖动进度、暂停和恢复，检查角色近景。
- 切回原镜头，确认同一时刻景深与未修改版本一致。检查拍摄模式、其他相机、插件运镜和下一场演出不受影响。
