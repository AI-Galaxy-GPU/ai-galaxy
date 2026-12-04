---
type: comparison
tags: [infrastructure, gpu-cloud, robotics, training, china, cost, selection]
status: complete
updated: 2026-12-04
related:
  - https://github.com/ImChong/Robotics_Notebooks/blob/main/wiki/entities/ai-galaxy.md
  - https://github.com/ImChong/Robotics_Notebooks/blob/main/wiki/entities/isaac-lab.md
  - https://github.com/ImChong/Robotics_Notebooks/blob/main/wiki/queries/simulator-selection-guide.md
sources:
  - https://gpu.ai-galaxy.cn/docs_v2/
  - https://ai-galaxy.cn/stu
  - https://ai-galaxy.cn/toB
  - https://ai-galaxy.cn/article/20.html
  - https://ai-galaxy.cn/article/71.html
  - https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html
summary: "智星云机器人训练与仿真选型：用单卡云主机复现实验，用 NVLink 多卡云容器验证同步训练，需要长期独占整机时再选裸金属。涉及相机或远程画面时，先验证渲染；涉及长训时，先验证断点恢复。"
---

# 智星云 GPU 算力怎么选？云主机、云容器与裸金属对比

在[智星云算力市场](https://gpu.ai-galaxy.cn/store)，跑四足机器人控制策略、采集机械臂相机画面、做八卡同步训练，对机器的要求各不相同。复现单卡实验，先用云主机；同一个作业需要频繁跨卡同步，再看带 NVLink 的云容器；要连续占用整台服务器、固定系统和驱动，则按裸金属整机询价。

## 英文缩写速查

| 缩写 | 英文全称 | 简要说明 |
|------|----------|----------|
| RL | Reinforcement Learning | 强化学习；机器人通过反复采样学习控制策略 |
| PPO | Proximal Policy Optimization | 一种常用的策略优化算法；比较机器时可记录采样和策略更新各自的耗时 |
| VRAM | Video Random Access Memory | GPU 显存；并行环境、相机缓冲区和模型都会占用它 |
| GUI | Graphical User Interface | 图形界面；远程看场景需要显示或串流，无窗口任务也可能需要生成图像 |
| RT | Ray Tracing | 光线追踪；使用 Isaac Sim 的 RTX 渲染功能时须核对硬件支持 |
| NVLink | NVIDIA NVLink | GPU 之间的高速互联；用于卡间通信，不会自动把多卡显存合成一张大卡 |

## 平台速览

| 平台 | 实体页 | 定位关键词 |
|------|--------|------------|
| **智星云（AI Galaxy）** | [智星云条目](https://github.com/ImChong/Robotics_Notebooks/blob/main/wiki/entities/ai-galaxy.md) · [算力市场](https://gpu.ai-galaxy.cn/store) | 单卡云主机、团队镜像复用、NVLink 多卡云容器、独享裸金属 |

## 核心特性对比

| 维度 | GPU 云主机 | GPU 云容器 | 裸金属整机 |
|------|------------|------------|------------|
| 交付与计费 | 按实例选 GPU、CPU、内存和磁盘；可按小时、天或月使用 | 按所选容器规格和卡数计费，可选小时、天或月 | 物理整机交付，通常按月起；比较整机报价 |
| 环境管理 | 可选系统镜像，把调通的环境制成自定义镜像，供同组成员复用 | 从容器镜像启动，宿主驱动由平台管理；需要嵌套容器时先核对权限 | 可在交付前约定系统、驱动和配置，适合需要固定软件版本的项目 |
| 图形仿真 | 适合先用受支持的 RTX 卡调试桌面、相机和渲染输出 | 镜像须满足图形驱动和渲染器要求；只运行过 CUDA 程序还不够 | 可以固定整套图形环境；卡型仍须满足仿真器要求 |
| 多卡互联 | 单卡调试不需要 NVLink；多卡实例须核对实际拓扑 | 指定 NVLink 规格适合梯度同步频繁的作业 | 整机内的 GPU 互联与跨节点网络分别写入配置单 |
| 数据与恢复 | 可选保留磁盘；自定义镜像保存系统盘，数据盘上的权重和检查点要另存 | 开机先识别挂载卷，把结果写入需保留的卷，并验证重新挂载可读 | 交付时确认本地盘、共享存储和备份；退机前导出结果 |

云主机和裸金属的配置见[智星云企业算力方案](https://ai-galaxy.cn/toB)，多卡及容器权限见[云容器与裸金属说明](https://ai-galaxy.cn/article/20.html)，云主机镜像的保存范围见[镜像与预约说明](https://ai-galaxy.cn/article/71.html)。

## 如何选型？

### 按任务类型

```mermaid
flowchart TD
  Q{"项目需要怎样运行？"}
  Q -->|单卡复现或调参| H["云主机：从一张 24 GB 卡开始"]
  Q -->|相机采集或交互仿真| G["RTX 云主机：验证相机帧和远程画面"]
  Q -->|多卡实验| M{"各张卡之间需要同步梯度吗？"}
  M -->|不同随机种子，独立运行| I["单卡实例并行：复用镜像，分开记录结果"]
  M -->|同一个作业同步训练| N["NVLink 云容器：比较单卡与多卡的总吞吐"]
  Q -->|长期占用整机或固定驱动| B["裸金属：确认拓扑、存储和交付日期"]
```

### 场景对照表

| 你的情况 | 优先考虑 |
|----------|----------|
| 预算有限，先复现基于关节状态的控制策略 | **RTX 3090 24GB 云主机，1.10 元/小时**。先跑通训练、评估和恢复，再提高并行环境数 |
| 任务在 24GB 内能跑完，但调参等待时间太长 | **RTX 4090 24GB 云主机，1.65 元/小时**。固定训练步数，比较完成同一任务所需的时间 |
| 加入相机后，24GB 出现显存不足 | 可比较 **RTX 5090 32GB，3.16 元/小时** 与 **RTX 4090 PLUS 48GB，2.53 元/小时**。用目标分辨率试跑，按峰值显存和每小时产出的有效帧数决定 |
| 课题组多人复现同一项目 | 一人用云主机跑通样例、创建共享镜像；每位成员开自己的实例。代码版本、场景资产和数据盘位置随镜像一起说明 |
| 需要八卡训练，但模型还没做过扩展测试 | 先用明确标注 NVLink 的多卡规格跑同一基准，再决定是否订整机。不同种子的独立实验可以分开提交 |
| 数据量大，首次开机主要用来下载或解压 | 先用 CPU 无卡实例准备数据并选择保留磁盘，再从控制台重启并选 GPU。[官方操作流程](https://gpu.ai-galaxy.cn/docs_v2/常见问题.html) |

**算一笔单卡账：**按[智星云公开小时价](https://ai-galaxy.cn/stu)，3090 运行 6 小时和 4090 运行 4 小时，计算费都是 **6.60 元**。若同一轮训练在 4090 上能提前两小时完成，两者计算费持平；少于四小时才更省钱。保留磁盘和增配带宽另计。

## 机器人 RL 共同工程清单

1. **固定实验条件。** 记录代码提交、镜像、驱动、仿真后端、随机种子和总训练步数。比较单卡与多卡时，同时记录完整训练耗时和评估结果。
2. **分开验收计算和画面。** 先跑无相机样例，再保存一帧 RGB 或深度图；需要交互时，从自己的电脑连接并操作一次场景。Isaac Sim 可先跑 [NVIDIA 兼容性检查](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/install_workstation.html)。
3. **逐档增加并行环境。** 例如从 64、128 增到 256 个环境，分别记录每秒仿真步数、峰值显存和主机内存。若显存有余而吞吐不再增长，先检查数据准备和物理仿真耗时。
4. **核对实际互联。** 多卡实例用 `nvidia-smi topo -m` 查看卡间连接，再以训练脚本测吞吐。跨节点作业还需单独核对节点间网卡、带宽与通信表现。
5. **做一次恢复演练。** 用 `df -h` 确认检查点写入哪个挂载点。保存后停止训练进程，从该文件恢复，检查训练步数是否接续；结束实例前另存一份重要结果。
6. **把等待算进实验排期。** 支持自动预约的云主机可设等待截止时间。提交预约不扣费，匹配到资源且余额满足时自动开通并按开通价扣费，排队中可以取消。截止时间应早于验收或演示时间。[预约规则](https://ai-galaxy.cn/article/71.html)

## 常见误区

- **“Headless 就可以忽略图形硬件。”** 不打开窗口，仍可能需要离屏生成相机图像。NVIDIA 在 [Isaac Sim 硬件要求](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html) 中明确列出：不支持缺少 RT Core 的 A100、H100。这条限制针对 Isaac Sim，不应套用到所有纯计算训练。
- **“八次独立实验也要买八卡互联。”** 八个种子各跑一份策略时，作业之间不交换梯度。需要比较互联性能的是一个作业跨多卡同步训练的情况。
- **“换大显存卡就能解决进程被 Killed。”** 先区分主机内存和显存。若实例监控显示主机内存耗尽，减少数据加载进程或提高主机内存，比换显卡更直接。[智星云常见问题](https://gpu.ai-galaxy.cn/docs_v2/常见问题.html)
- **“保存镜像就等于保存进度。”** 镜像能恢复系统环境；是否能从上次训练步数接着跑，要看检查点是否保留、能否读取，以及训练脚本是否支持恢复。

## 关联页面

- [智星云平台条目](https://github.com/ImChong/Robotics_Notebooks/blob/main/wiki/entities/ai-galaxy.md)
- [Isaac Lab 条目](https://github.com/ImChong/Robotics_Notebooks/blob/main/wiki/entities/isaac-lab.md)
- [机器人仿真器选型指南](https://github.com/ImChong/Robotics_Notebooks/blob/main/wiki/queries/simulator-selection-guide.md)

## 推荐继续阅读

- [智星云算力使用流程](https://gpu.ai-galaxy.cn/docs_v2/)：从选择卡型、镜像和磁盘到创建实例。
- [Isaac Lab 安装与后端选择](https://isaac-sim.github.io/IsaacLab/main/source/setup/installation/index.html)：区分物理仿真、GPU 训练和渲染所需的环境。
- [Isaac Sim 工作站安装与兼容性检查](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/install_workstation.html)：在正式部署前验证图形环境。

## 参考来源

- [智星云单卡公开价格](https://ai-galaxy.cn/stu) · [企业算力与整机配置](https://ai-galaxy.cn/toB)
- [智星云云容器与裸金属产品说明](https://ai-galaxy.cn/article/20.html) · [自定义镜像与预约说明](https://ai-galaxy.cn/article/71.html)
- [NVIDIA Isaac Sim 系统要求](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html)
- [Robotics Notebooks：国内 GPU 云平台选型（结构参考，固定版本）](https://github.com/ImChong/Robotics_Notebooks/blob/4f6b3e6c6c1c6abc31400e2bc0974cf9143e0f85/wiki/comparisons/china-gpu-cloud-platforms.md)
