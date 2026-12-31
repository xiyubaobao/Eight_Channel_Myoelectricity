<p align="center">
  <img src="assets/readme/logo.png" width="80" alt="肌电波形标志">
</p>

<h1 align="center">八通道肌电机械手控制系统</h1>

<p align="center">Eight Channel Myoelectricity · 从肌电采集、动作识别到机械手控制</p>

> 当前已实现设备采集、离线训练和结果诊断。实时预测页提供交互演示，真实在线推理与机械手控制仍在开发中。

## 界面预览

![八通道监视与采集界面设计参考](assets/readme/monitor-design.png)

*上图为已有界面设计稿，波形、状态和采集数量均为示意，部分控件与当前实现有差异。本地暂无演示视频，后续可用实际录屏替换本节图片。*

## 系统链路

```mermaid
flowchart LR
    A[八通道肌电臂环] --> B[Qt 串口接收与解析]
    B --> C[八通道监视与录制]
    C --> D[带标签 CSV]
    D --> E[Python 切窗与特征]
    E --> F[LDA / SVM 训练]
    F --> G[批次验证与可视化诊断]
    F -. 待接入 .-> H[真实在线推理]
    H -. 待开发 .-> I[机械手控制与反馈]
```

| 已实现 | 开发中 / 待开发 |
|---|---|
| HEX / TEXT 解析、八通道分行与叠加监视 | 真实模型加载与连续在线推理 |
| 手动标注、无标签、可自定义引导录制 | 预测稳定、拒识及延迟评估 |
| LDA / SVM × 三组时域特征、整批留出验证 | 机械手指令、执行反馈与整机联调 |
| 混淆矩阵、特征分布、误判波形回看 | 跨佩戴场次泛化与更多数据验证 |

## 真实训练基线

![六组配置的真实留出验证指标及放松与张手混淆情况](assets/readme/training-baseline.png)

实验来自 `2026-12-13` 保存的报告，使用两个 HEX 引导批次，训练 261 窗、留出 174 窗。配置为 500 Hz、200 ms 窗长、100 ms 步长、首尾各裁剪 500 ms。图中 F1 为便于比较乘以 100 展示。

当前最高准确率为 **63.8%**，对应 SVM + RMS/WL。放松与张开手掌仍明显混淆，现有结果仅代表这次批次划分；窗口重叠，不能把窗口误判率直接当作机械手误动作率。

<details>
<summary>图表数据与生成方式</summary>

展示用的指标摘要保存在 [baseline-summary.json](assets/readme/baseline-summary.json)，已去掉本机绝对路径和原始样本。完整数据、模型和诊断报告保留在本地 `data/`，不随主仓库分发。本图展示既有结果，没有重新训练。

安装 NumPy、matplotlib 后，在主仓库根目录执行即可重新生成图片。

```powershell
python scripts/render_readme_results.py
```

</details>

## 获取与运行

本项目采用一个主仓库和两个 Git 子模块。主仓库固定 Qt 与 Python 的配套提交，两个子项目分别维护源码。

```text
Eight_Channel_Myoelectricity/
├─ README.md
├─ assets/readme/           随仓库保存的展示图片与指标摘要
├─ scripts/                 README 图表生成脚本
├─ EmgViewer/               Qt 子模块
└─ Emg_Machine_Learning/     Python 子模块
```

**远端配置状态：** GitHub 地址由维护者自行绑定，子模块暂按同一 GitHub 账号或组织下的 `EmgViewer`、`Emg_Machine_Learning` 仓库名使用相对地址。首次发布前，需推送两个子仓库的对应提交，再推送主仓库。Qt 原有 Gitee 远端暂时保留。

<details>
<summary>首次绑定 GitHub 时需要注意什么</summary>

- 主仓库和 Python 仓库当前没有远端；Qt 仓库的 `origin` 仍指向 Gitee，可先将它改名为 `gitee`，再添加 GitHub 为 `origin`。
- 当前分支分别为主仓库 `main`、Python `main`、Qt `master`，推送时按各自实际分支处理。
- 主仓库绑定 GitHub `origin` 后，在根目录执行 `git submodule sync --recursive`。初始化时尚无主仓库远端，本地子模块 URL 临时按磁盘路径解析；同步命令会依据新远端重新计算。
- 如果两个子仓库的 GitHub 名称或所属账号与上述约定不同，先修改 `.gitmodules` 中的 URL，再执行同步并提交变更。
- 先推送 Qt 和 Python，再推送主仓库。三个仓库分别推送，不会自动同步。

</details>

远端就绪后，首次获取完整项目：

```powershell
# 将占位地址替换为实际主仓库的 GitHub 地址。
git clone --recurse-submodules "替换为主仓库的GitHub地址"
```

| 部分 | 环境与入口 |
|---|---|
| Qt GUI | Windows x64、Qt 6、MSVC 2022、CMake；Qt 模块需要 Widgets、Serial Port、Concurrent。Qt Creator 打开 `EmgViewer/CMakeLists.txt` |
| Python | Python 3.10+；进入 `Emg_Machine_Learning` 后执行下方安装命令 |
| 设备 | 串口 115200、8N1、无流控；在界面选择实际 COM 口 |

```powershell
cd Emg_Machine_Learning
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[train,plot]"
```

两个子项目保持相邻。开发版默认使用根目录 `data/`；新克隆不含录制数据，需先连接设备录制并保存，或自行准备符合格式的 CSV。训练当前使用 500 Hz HEX 引导数据，标签为放松、握拳、张开手掌；TEXT 可检查与采集，尚未进入正式训练链路。

更多操作见 [Qt 项目说明](EmgViewer/README.md) 和 [Python 项目说明](Emg_Machine_Learning/README.md)。

## 子模块日常使用

```powershell
# 在主仓库根目录同步配套版本。先保存本地修改。
git pull
git submodule update --init --recursive

# 查看主仓库当前固定的两个子模块提交。
git submodule status
```

子模块同步后可能处于 detached HEAD。开发前进入对应子仓库，切换到自己的开发分支。提交时先在子仓库提交并推送，再回主仓库提交子模块版本变化。根目录的提交不会替子仓库保存未提交代码。

## 本地资料约定

`paper/`、`打包资料/`、`docs/`、`C++学习资料/`、`.workbuddy-ai/`、`.memsearch/` 均不纳入主仓库；原始数据、模型、构建产物与本机缓存也保持忽略。目录仍留在本地，需另行备份。README 使用的少量设计素材独立复制到 `assets/readme/`，不依赖被忽略目录。

项目说明、维护注释和新增文档默认使用中文。
