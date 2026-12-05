# 产业技术与运营证据比较
资料截止：2026 年 12 月 4 日。企业技术发布、现场试验与运营统计按其实际证据环境分别使用。

## 模型、数据与环境

### NVIDIA Cosmos：开发平台与模型适配
NVIDIA 于 2026 年 5 月发布 Cosmos 3，官方材料将视觉推理、世界生成与动作预测放在统一模型体系中。其产业定位涉及模型、数据处理和下游开发工具。当前存档为[官方发布原文](https://nvidianews.nvidia.com/news/nvidia-launches-cosmos-3-the-open-frontier-foundation-model-for-physical-ai)；技术报告单独登记，未将发布稿视为全文评测。

需要追踪的是：通用能力进入特定任务后，需要多少专有数据、训练、工程与验证工作。平台提供的能力与最终作业系统的责任和效果应分别评价。[官方来源](https://nvidianews.nvidia.com/news/nvidia-launches-cosmos-3-the-open-frontier-foundation-model-for-physical-ai)。

### Google DeepMind：机器人模型与交互世界
2026 年 11 月 Gemini Robotics 2.5 发布材料报告了多任务评测和生产线概念验证。其 96% 成功率对应特定的汽车零件拣取包装验证，不能直接用作长期运行的完整任务可靠性。[原始网页](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)、[官方来源](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)。

Genie 3 与 Genie 4 属于交互世界生成路线。Genie 3 发布稿说明了持续交互等限制；2026 年 11 月的 Genie 4 模型卡加入同步音频，并以视觉、环境、音频和控制响应等维度说明评测。两代的限制与能力需按各自版本使用。现有披露尚不能替代面向工程动力学或具体设备训练收益的独立验证。[Genie 3 原文](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/)、[Genie 4 模型卡](https://deepmind.google/models/model-cards/genie-4/)。

### Physical Intelligence：跨数据来源的机器人泛化
π0.5 技术论文提供训练数据组合、分层动作和消融，是比演示视频更可核查的技术证据。其产业问题是数据采集、标注、适配和运行支持如何共同决定成本；新家庭中的实验也需要与长期收费服务区分。[论文与精读](#doc/p10)、[官方发布](https://www.pi.website/blog/pi05)。

### Meta V-JEPA 2：观察与少量交互数据的结合
官方研究摘要描述以大规模视频学习表示，再以机器人交互数据适配动作条件模型，并在两个实验室演示目标图像驱动的操作。它提供潜在状态预测与规划的技术线索。本轮未取得技术论文全文，结论限于官方摘要所述范围。[存档](https://ai.meta.com/research/publications/v-jepa-2-self-supervised-video-models-enable-understanding-prediction-and-planning/)、[论文](https://arxiv.org/abs/2506.09985)。

### AlphaEarth：交付可复用的数据表示
AlphaEarth 将多种地球观测资料映射为统一表示，并通过 Earth Engine 发布年度嵌入数据。其价值路径包含下游分类、制图与监测复用。年度表示应按其时间粒度使用，不能直接作为实时状态估计。[原始网页](https://deepmind.google/blog/alphaearth-foundations-helps-map-our-planet-in-unprecedented-detail/)、[官方来源](https://deepmind.google/blog/alphaearth-foundations-helps-map-our-planet-in-unprecedented-detail/)。

## 专业软件与工业作业

### Siemens：生产候选生成、孪生验证与现场应用
Erlangen 工厂案例描述：接收订单后生成生产候选，显示指标差异，在生产设施的数字孪生中验证，再支持实施。它把专业软件、设备状态与决策流程连接起来，值得研究接口与可行性检查如何组织。

发布稿中的节约比例含有“最高可达”等条件，不能当作所有客户的已实现收益。进一步核查应覆盖对照条件、运行周期、人工工作量与跨工厂复制。[原始网页](https://press.siemens.com/global/en/pressrelease/siemens-partners-nvidia-advance-ai-driven-autonomous-factories)、[官方来源](https://press.siemens.com/global/en/pressrelease/siemens-partners-nvidia-advance-ai-driven-autonomous-factories)。

### 华为与南钢：机理、学习与优化共同参与生产
“元冶”案例涉及炉况预测、工艺、质检和能源。供应商资料将学习模型、机理分析和运筹求解结合起来描述。这有助于研究各类模型的职责与业务接口；其中的多模型“群体智能”与机器人运动集群应区分。

生产改善与经济收益目前按供应商披露使用，尚缺独立客户核验及单项系统贡献分解。下一步应核对哪些收益来自 AI、流程改造、设备或数据基础建设。[原始网页](https://www.huawei.com/cn/news/2026/10/nisco-yuanye-steelmodel)、[官方来源](https://www.huawei.com/cn/news/2026/10/nisco-yuanye-steelmodel)。

## 持续运营与系统级价值

### Waymo：用运行暴露量和比较基线报告安全结果
截至页面所列的 2026 年 6 月，Waymo 报告约 2.713 亿 rider-only 英里，并提供城市、事故类型、基线和部分可下载数据。其资料价值在于把系统能力放到持续运营与暴露量中衡量。

这些结果是运营方在其运行区域和方法下的统计比较，不能直接外推至所有城市，也不能据此推导盈利能力。研究时需核对比较环境、事故定义、报告机制及置信区间。[原始网页](https://waymo.com/safety/impact/)、[官方数据页](https://waymo.com/safety/impact/)。

### AI 数据中心与电网：计算服务也可成为调节对象
Nature Energy 的研究摘要报告了 256-GPU 设施上持续三小时降低功率 25% 的现场示范，并说明服务质量约束。正式在线发表于 2025 年 12 月，卷期归入 2026 年。该例说明 AI 产业自身也产生资源协调研究对象；本轮取得摘要与题录，未将其列入全文精读。[期刊入口](https://doi.org/10.1038/s41560-025-01927-1)、[存档](https://doi.org/10.1038/s41560-025-01927-1)。

## 跨案例比较

模型平台、数据表示、专业工作流和持续运营是不同的交付对象。它们分别需要适配、集成、现场验证和长期维护证据。完整任务的单位成本、人工干预、可用性和复制代价，是连接技术能力与经营价值的共同问题。

本组资料支持比较产业技术组织方式，尚不足以建立统一的收入、利润或投入回报排名。
