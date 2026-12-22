# Gakuverse 1.0.1 插件兼容性

GV03 在 Windows 上实测恢复了 GakuSRM 实体拾取和 GakuMotion Live 接管。**自由镜头仍会偶发失焦**，本次不改渲染管线。以下记录区分实际测试的版本与维护者需要集成的代码。

| 项目 | GV03 实测 | 发布时需要做的事 |
|---|---|---|
| GakuSRM 版本 | 基于 0.4.1，支持每日检查更新 | 将仓库的 Tools/plugins.csv 同步到发行包，保留原安装校验 |
| 实体拾取 | 兼容构建 0.4.1+gv.03 恢复精确拾取 | 在 GakuSRM 仓库应用补丁并构建。官方 v0.4.1 ZIP 尚未包含这项改动 |
| Live 接管 | 分开原生回调入口后可接管 | 将下述等效修改集成到播放器 Unity 源工程，再验证发行构建 |

## GakuSRM 拾取

v1.0.1 缺少 MeshFilter.get_sharedMesh、SkinnedMeshRenderer.BakeMesh 和 GraphicsBuffer.GetData 等托管入口。没有可验证的三角形时，插件只能列出包围盒候选。补丁在 TrueEnd.exe 下尝试使用 Unity 内部网格接口和 AsyncGPUReadback，保留现有读取路径及手选兜底。首次 GPU 回读可能短暂停顿。内部接口与 Unity 版本相关，升级播放器后应重测。

在 [GakuSRM 指定提交](https://github.com/yunjiansky-a11y/GakuSRM/commit/d11846bca8638445d049de0f8a070ea857751b52) 的干净工作树中运行以下命令，将路径换为补丁实际位置。

```sh
git apply --check /path/to/GakuSRM-GV03.patch
git apply /path/to/GakuSRM-GV03.patch
g++ -std=c++20 tests/trueend_pick.cpp -o trueend_pick
./trueend_pick
```

在 Windows 使用该仓库的 build.ps1 构建。若另发兼容版，请单独登记新包的版本、URL、大小和 SHA-256，避免替换同名正式包。测试时确认加载 0.4.1+gv.03，点击角色、服装、静态道具和轮廓外的空白区域，检查遮挡与分割遮罩。排查时查看 GakuLoader/plugins/GakuSRM.log 中的 [GV03] 记录。

## GakuMotion fork-v5.0.13 接管

两个 OutGame 事件共用原生入口。OnNodeWillChange 注册成功后，OnNodeDidChange 返回 -5，导致 [CaptureGuard](https://github.com/54yq/GakuMotion/blob/fork-v5.0.13/src/GkCaptureGuard.hpp#L603-L632) 回滚。此时 LiveProbe 仍能显示播放状态。

GV03 测试包将这两个回调分配到独立入口，保留原有空操作语义。公开仓库没有播放器源工程，live.py 提供供维护者审阅的 C# 等效方案，尚未在原工程编译。脚本为两个回调及 OnDestroy 写入不同的 volatile 状态，避免相同方法体被合并。它保留原方法逻辑和拍照保护，只输出差异，不写入工程。

在 Unity 工程根目录用 Python 3 生成补丁，先审阅再应用。Windows 下可使用 cmd.exe 重定向输出。

```sh
python /path/to/patches/live.py . > live.diff
git apply --check live.diff
git apply live.diff
```

若实际源码结构不同，请手工将三个不同的状态写入对应方法。运行 python patches/test_live.py 可验证模拟工程的补丁生成与应用。

Windows IL2CPP 发行构建应确认三个入口地址不同、注册状态均为 0，LiveGuard 报告 installed=1。分别从播放和暂停进入接管，退出后核对角色与原播放状态。拍照时保持保护，返回曲库后换歌复测。

## 未解决的自由镜头失焦

GV03 尝试只在自由镜头下跳过 VLDOF，实机仍能复现。后续请记录曲目、时间点、渲染模式，以及同一帧切换原镜头和自由镜头的对比。当前没有证据能确认唯一原因。
