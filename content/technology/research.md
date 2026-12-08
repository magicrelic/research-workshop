# 科研与技术体系

从十二项技术问题提炼八项研究技术。R01至R07形成三条共性研发主线，R08依托设施数据和结构工程团队开展专项研究。

[![从未来场景、关键问题到共性研发体系](figures/research_system.png)](figures/research_system.png)

## 交通时空原生大模型

### R01 交通时空原生表征与动态约束表达 {#R01}

建立运输过程和交通空间占用的统一表达，保留网络拓扑、时间、物理量与动态规则。人员出行中关联个体需求、分段行程、服务资源与授权约束，使跨方式任务能够连续计算。

**验证路径**　在相同轨迹和路网上比较重构误差、计算效率、跨任务迁移及物理约束保持程度。

**关联问题**　[P01](questions-passenger.html#P01)、[P04](questions-freight.html#P04)、[P07](questions-traffic.html#P07)、[P08](questions-traffic.html#P08)

### R02 多模态交通认知与不完整观测下的状态重构 {#R02}

融合视频、雷达、轨迹、断面和气象观测，在信息缺失时估计交通状态和可信范围，针对事件疑点组织补充核验。面向出行服务，结合授权终端、到发事件和设施状态识别旅客所处分段及衔接条件。

**验证路径**　用留出的路网和真实异常比较重构误差、误警与漏警、核验时间及标定成本。

**关联问题**　[P03](questions-passenger.html#P03)、[P07](questions-traffic.html#P07)、[P08](questions-traffic.html#P08)、[P09](questions-traffic.html#P09)、[P10](questions-resilience.html#P10)、[P11](questions-resilience.html#P11)

### R03 异质主体行为学习与跨尺度交通运行规律建模 {#R03}

从可观测的跟驰、换道、出行选择推断异质主体响应，研究个体行为怎样形成路段与路网的容量变化和扰动传播。面向连续出行，联合授权日程、历史与当前行为预测目的地、出发时刻和方式，校准可信程度，并学习供给调整后的选择变化。

**验证路径**　在主体组成变化和真实干预条件下，与标定后的机理模型比较预测误差和跨场景迁移能力。

**关联问题**　[P01](questions-passenger.html#P01)、[P02](questions-passenger.html#P02)、[P03](questions-passenger.html#P03)、[P05](questions-freight.html#P05)、[P07](questions-traffic.html#P07)、[P09](questions-traffic.html#P09)、[P11](questions-resilience.html#P11)

## 交通科学计算与专业智能体

### R04 实际运输服务能力与动态交通资源计算 {#R04}

根据实时库存、装备运行条件、节点占用、供能和规则计算可用服务能力，给出可行时窗、瓶颈和可信范围。

**验证路径**　以预约回执、实际交接和通行记录验证可用性判断、等待时间和任务可行性。

**关联问题**　[P01](questions-passenger.html#P01)、[P02](questions-passenger.html#P02)、[P03](questions-passenger.html#P03)、[P04](questions-freight.html#P04)、[P05](questions-freight.html#P05)、[P06](questions-freight.html#P06)、[P08](questions-traffic.html#P08)、[P09](questions-traffic.html#P09)、[P11](questions-resilience.html#P11)、[P12](questions-resilience.html#P12)

### R05 交通专业任务计算化与多模型约束求解 {#R05}

把目标转成计算对象、约束和评价条件，调用专业预测模型与优化器组合求解，依据实际回执滚动修正。

**验证路径**　固定数据、工具和计算预算，比较约束满足率、任务完成率、人工复核量与求解时间。

**关联问题**　[P01](questions-passenger.html#P01)、[P02](questions-passenger.html#P02)、[P03](questions-passenger.html#P03)、[P04](questions-freight.html#P04)、[P05](questions-freight.html#P05)、[P06](questions-freight.html#P06)、[P08](questions-traffic.html#P08)、[P09](questions-traffic.html#P09)、[P12](questions-resilience.html#P12)

## 交通世界模型与虚实训练场

### R06 交通世界模型与行动条件化交互推演 {#R06}

学习服务供给、空间分配或调控动作变化后，交通状态如何跨主体、跨节点演化，保持流量和资源约束一致。

**验证路径**　用独立的真实干预记录，对比同一动作在现实与仿真中的响应、持续推演误差及跨尺度一致性。

**关联问题**　[P02](questions-passenger.html#P02)、[P03](questions-passenger.html#P03)、[P04](questions-freight.html#P04)、[P05](questions-freight.html#P05)、[P06](questions-freight.html#P06)、[P07](questions-traffic.html#P07)、[P08](questions-traffic.html#P08)、[P09](questions-traffic.html#P09)、[P11](questions-resilience.html#P11)、[P12](questions-resilience.html#P12)

### R07 交通运行策略训练及虚实一致性验证 {#R07}

在可执行环境中比较策略，训练和检验异常、降级条件下的调控与恢复动作，并用现场反馈确定适用范围。

**验证路径**　从相同初始条件出发，对照专家策略与滚动优化，检验通行效率、约束满足情况、重要服务可达性及恢复时间。全链条出行覆盖意图误判、晚点、资源争抢及交接失败，验证全程履约、改约一致性和群体服务分配。

**关联问题**　[P01](questions-passenger.html#P01)、[P02](questions-passenger.html#P02)、[P03](questions-passenger.html#P03)、[P06](questions-freight.html#P06)、[P09](questions-traffic.html#P09)、[P12](questions-resilience.html#P12)

## 设施专业合作专项

### R08 设施性态反演与服役风险预测（条件性专项） {#R08}

结合结构机理、长期监测和现场复检辨识设施内部性态，区分环境作用与损伤，将经工程确认的结果用于通行和恢复计算。

**验证路径**　与工程检测及长期复测对照，评价反演误差、预警提前量和可信区间覆盖度。前提是具备真实设施数据及结构工程合作方。

**关联问题**　[P10](questions-resilience.html#P10)、[P11](questions-resilience.html#P11)、[P12](questions-resilience.html#P12)
