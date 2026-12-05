# 企业技术突破

资料更新：2026 年 12 月 5 日。按技术机制和实验依据比较企业研究。官方研究发布、技术报告、模型卡与经过同行评议的论文分别标注；同一研究的多个入口关联使用。

## 推理训练与模型内部机制

### OpenAI：强化学习与推理计算扩展

2024 年 o1 研究发布报告：强化学习训练与推理时计算均能改善复杂推理表现。这把能力扩展问题从预训练计算延伸到后训练和测试时计算。比较实验需要同时固定计算预算、样本数和答案选择规则；单次生成、多样本投票与重排序对应不同协议。[官方研究](https://openai.com/index/learning-to-reason-with-llms/)、[存档](https://openai.com/index/learning-to-reason-with-llms/)。

本项作为推理模型演进的起点。后续重点追踪可核查的训练方法、计算扩展曲线和独立评测；当前登记为官方发布正文阅读。

### Anthropic：从可解释特征走向计算回路

2025 年研究将可解释特征连接成归因图，在 Claude 3.5 Haiku 的短任务上分析多语言表征、提前规划与输出解释的忠实性。其方法价值在于通过内部计算和干预研究机制。归因图只覆盖部分计算，解释还受替代模型与人工分析影响。[官方研究](https://www.anthropic.com/research/tracing-thoughts-language-model)、[存档](https://www.anthropic.com/research/tracing-thoughts-language-model)。

重点阅读其关联的 Circuit Tracing 方法论文与案例论文，检查替代模型保真度、干预实验及机制解释的覆盖范围。当前取得官方发布正文，关联论文待精读。

## 自动驾驶的模型与仿真研究

### Waymo EMMA：统一多模态任务表征

EMMA 在多模态大模型基础上，将导航、车辆状态、轨迹和三维位置等编码为文本，联合训练规划、检测和道路图任务。官方摘要报告联合训练的增益，同时指出图像历史长度、三维传感器输入与计算开销限制。[研究摘要与论文入口](https://waymo.com/research/emma/)、[存档](https://waymo.com/research/emma/)。

研究重点是统一输出表示是否提高跨任务知识复用，以及离线规划指标与闭环控制实验的关系。当前阅读范围为官方摘要。

### Waymo World Model：可控的多传感器世界生成

2026 年 2 月官方披露以 Genie 3 为基础，通过领域后训练生成相机与激光雷达数据，并提供驾驶动作、场景布局和语言三类控制。其研究问题是视频预训练知识怎样迁移到三维传感器，以及动作改变后的场景如何保持一致。[官方技术披露](https://waymo.com/blog/2026/02/the-waymo-world-model-a-new-frontier-for-autonomous-driving-simulation/)、[存档](https://waymo.com/blog/2026/02/the-waymo-world-model-a-new-frontier-for-autonomous-driving-simulation/)。

当前证据为官方方法说明与演示，后续需核对多传感器一致性、长时误差和闭环评测的量化结果。

## 世界模型与空间表征

### NVIDIA Cosmos 3：多模态世界建模

官方发布将视觉推理、世界生成和动作预测纳入统一体系。重点研究这些任务共享哪些表征、训练目标和数据，以及动作条件建模的实验增益。当前取得发布正文，技术报告尚未取得全文。[官方发布](https://nvidianews.nvidia.com/news/nvidia-launches-cosmos-3-the-open-frontier-foundation-model-for-physical-ai)、[存档](https://nvidianews.nvidia.com/news/nvidia-launches-cosmos-3-the-open-frontier-foundation-model-for-physical-ai)。

### Google DeepMind Genie 3：交互式环境生成

Genie 3 是交互世界生成路线的重要研究入口，研究重点包括控制条件、时序一致性和生成环境的可交互性。其发布说明中的持续时间与交互限制只对应该版本。[官方发布](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/)、[存档](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/)。

### Google DeepMind Genie 4：同步音频与交互评测

2026 年 11 月模型卡加入同步音频，并按视觉、环境、音频和控制响应说明评测。应进一步区分感知质量、动作可控性与动力学准确性；模型卡所述维度需要对应到量化协议。[官方模型卡](https://deepmind.google/models/model-cards/genie-4/)、[存档](https://deepmind.google/models/model-cards/genie-4/)。

### Meta V-JEPA 2：视频表示与动作条件预测

官方研究摘要描述先用大规模视频学习表示，再用机器人交互数据适配动作条件模型，研究表示、预测与规划之间的连接。当前阅读范围为官方摘要，技术论文全文待取得。[官方研究](https://ai.meta.com/research/publications/v-jepa-2-self-supervised-video-models-enable-understanding-prediction-and-planning/)、[存档](https://ai.meta.com/research/publications/v-jepa-2-self-supervised-video-models-enable-understanding-prediction-and-planning/)。

### Google DeepMind AlphaEarth：多源地球观测的统一表示

AlphaEarth 将多源地球观测压缩为统一嵌入，值得比较模态融合、空间尺度、监督目标与下游迁移。年度表示的时间粒度需要与动态状态预测区分。[官方研究](https://deepmind.google/blog/alphaearth-foundations-helps-map-our-planet-in-unprecedented-detail/)、[存档](https://deepmind.google/blog/alphaearth-foundations-helps-map-our-planet-in-unprecedented-detail/)。

## 机器人学习与跨环境泛化

### Google DeepMind Gemini Robotics 2.5：视觉语言动作能力

研究重点是模型如何结合视觉、语言与动作，跨机器人和任务的数据如何组织，以及多任务评测如何控制训练覆盖与测试条件。当前取得官方研究发布正文，技术机制和评测细节继续沿技术报告核查。[官方研究发布](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)、[存档](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/)。

### Physical Intelligence π0.5：异构数据联合训练

π0.5 论文提供数据组合、分层动作与消融实验，重点比较跨本体数据、语义任务分解和训练程序对泛化的贡献。完整任务、子任务进度和未见物体指令分别评价。[官方研究](https://www.pi.website/blog/pi05)、[论文精读](#doc/p10)。

[返回前沿研究](#research)。
