# 第二部分　未来交通场景、关键技术与研发地图

## 2.3 交通组织：高容量安全稳定运行

**指标牵引：[M5](part-two-overview.html#M5)、[M6](part-two-overview.html#M6)、[M7](part-two-overview.html#M7)、[M8](part-two-overview.html#M8)。** 以交通系统能够承载更多客货运输服务为目标，将传统设施间接调控扩展至自主载具、现场设施和动态交通空间的安全联合运行。交通世界模型提供干预预测，垂域科学计算大模型与专业求解器生成受约束策略，具身智能体及独立实时控制器落实现场运动与空间组织。

### 2.3.1 场景演进与新运行机制

<div class="scenario-viewer" data-scenario-switcher>
<div class="scenario-toolbar" style="display:flex;justify-content:flex-end">
<div class="scenario-tools" role="group" aria-label="看图工具">
<button type="button" data-viewer-action="expand" aria-pressed="false">全屏看图</button>
</div>
</div>
<section class="scenario-panel" aria-label="交通组织三阶段对照">
<div class="scenario-canvas" tabindex="0" aria-label="交通组织三阶段对照图"><img src="images/traffic-intersection.svg" alt="交通组织的三个自主阶段：同一路口从路网信号协调放行，到调控系统按运输需求放行，再到客货主体直接协商通行顺序。"></div>
</section>
</div>

| 环节自主 | 任务自主 | 体系自主 |
| --- | --- | --- |
| 人员安排行程和运力、核验交付，车辆自主执行载运作业。路网信号协调各方向的放行。 | 客运与货运分别对按时到达、按时交付负责。两方将通行需求报给自主交通运行调控系统，系统结合路网状态安排信号时序，并向车辆反馈通行引导。 | 在具备安全协同条件的运行域内，客货主体依据公共规则直接协商通行顺序。图中客车先行，货车随后。常态通行安排由运输主体共同确定，交通管理侧重公共治理、安全监督与例外处置。 |

![图2-4 交通组织关键技术支撑链](images/part2-traffic-system.png)

*图2-4 交通组织阶段演进及关键技术支撑链*

### 2.3.2 能力约束与关键技术推导

缩短运行间隔可能同时提高通行能力和风险；高负荷运行会压缩扰动后的疏散余量。传统单点控制难以协调多尺度交互及可控主体。需要可信状态、混合流机理、行动条件推演、受安全约束的策略生成以及能够真实执行的车路空间装备共同支撑容量、安全、韧性的联合突破。

**技术体系：** K15获取可信状态，K16确定异质主体响应及容量边界，K19推演干预结果；K20生成并校验候选策略，K17和K18执行车辆运动及空间切换，独立安全控制器限制模型输出。运行数据进入虚实校准，验证高负荷条件下的联合效能。

| 关键技术（条件） | 能力瓶颈 | 任务自主：研发内容 | 体系自主：深化方向 | 技术及装备产出 | 支撑指标 / 地图节点 |
| --- | --- | --- | --- | --- | --- |
| <span id="K15"></span>**K15 交通多模态认知大模型**（P/I） | 稀疏感知与多源时钟、坐标不一致，无法连续获得车辆交互和空间占用。 | 以路侧视频、雷达、车端状态、轨迹和低空感知为输入开展时空对齐、预训练、稀疏观测补全及可信度校准；通过端侧多模态模型输出带置信度的主体状态和空间占用。 | 研究跨方式、跨区域开放环境的多模态认知泛化与观测资源自主配置，保持结构化状态的时空连续性。 | 交通多模态认知模型、雷视融合感知装备、边缘认知计算节点。 | [M5](part-two-overview.html#M5)、[M6](part-two-overview.html#M6)、[M7](part-two-overview.html#M7)；[T406](research-map-complete.html#T406)、[T401](research-map-complete.html#T401)、[T501](research-map-complete.html#T501) |
| <span id="K16"></span>**K16 异质主体行为响应学习**（I/O） | 传统单一跟驰模型难刻画车辆组成、协同行为与交通波的相互作用。 | 以真实轨迹和干预试验学习人驾、自主车辆、行人及非机动车对速度、信号和路权的条件响应；融合跟驰、换道、冲突及串稳定性机理，辨识混合流安全容量。 | 研究复杂混合主体的协作行为演化和跨运行域泛化，揭示主体组成、排列及通信条件改变后的容量、风险和失稳边界。 | 异质主体响应模型、混合交通流安全容量理论、干预实验数据。 | [M5](part-two-overview.html#M5)、[M6](part-two-overview.html#M6)、[M7](part-two-overview.html#M7)；[T402](research-map-complete.html#T402)、[T404](research-map-complete.html#T404)、[T304](research-map-complete.html#T304)、[T406](research-map-complete.html#T406) |
| <span id="K17"></span>**K17 具身智能体车路运动协同**（P/I/O/R） | 车辆无法共享可信意图或接受安全协同任务；通信时延与丢包影响控制。 | 研发可嵌入自主载具和路侧设施的具身智能体执行模组、受限运动作业技能及车端安全控制接口；利用既有车路通信交换状态和意图，开展安全协同跟驰、汇入及编组。 | 研究异构车辆智能体跨域能力互认、动态运动协作及断连安全退化；在公共交通规则和各装备运行域内组织群体行为。 | 车路具身智能体协同执行模组、车辆协同控制器、运动任务接口。 | [M5](part-two-overview.html#M5)、[M6](part-two-overview.html#M6)、[M7](part-two-overview.html#M7)；[T503](research-map-complete.html#T503)、[T502](research-map-complete.html#T502)、[T508](research-map-complete.html#T508)、[T304](research-map-complete.html#T304)、[T507](research-map-complete.html#T507) |
| <span id="K18"></span>**K18 可重构交通空间控制装备**（P/I/O/R） | 车道、路缘及装卸接驳空间用途固定，动态需求变化难以调整，现场切换存在安全风险。 | 研发可变车道、动态路缘、接驳泊位的现场切换装置；研究净空核验、机械锁止、指示联动、独立安全联锁及具身智能体任务执行。 | 研究跨区域、跨方式时空资源的动态组织，通过授权、可识别指示和物理联锁落实新的空间使用安排。 | 可重构交通空间切换装备、泊位控制装置、空间切换联锁系统。 | [M5](part-two-overview.html#M5)、[M6](part-two-overview.html#M6)；[T606](research-map-complete.html#T606)、[T503](research-map-complete.html#T503)、[T508](research-map-complete.html#T508)、[T602](research-map-complete.html#T602)、[T304](research-map-complete.html#T304) |
| <span id="K19"></span>**K19 可干预跨尺度交通世界模型**（I/O） | 单点控制无法估计对下游瓶颈、区域路网和其他方式的影响。 | 兼容既有世界模型研究，以交通时空原生表征和异质主体响应为基础融合交通流机理；学习车辆、路段、枢纽及区域的行动条件演化，进行干预反事实推演并以真实反馈校准。 | 研究跨交通方式及资源网络的联合演化、干预泛化与失效传播，为开放运输网络和跨域协同提供行动结果预测。 | 可干预交通世界模型、干预推演引擎、跨尺度模型校准数据。 | [M5](part-two-overview.html#M5)、[M6](part-two-overview.html#M6)、[M7](part-two-overview.html#M7)；[T403](research-map-complete.html#T403)、[T401](research-map-complete.html#T401)、[T402](research-map-complete.html#T402)、[T405](research-map-complete.html#T405)、[T305](research-map-complete.html#T305) |
| <span id="K20"></span>**K20 混合交通安全约束生成式控制**（P/I/O/R） | 安全约束、控制冲突和通信故障可能导致局部风险扩散；常规应急预案难实时闭环。 | 利用垂域大模型生成候选控制和恢复策略，结合世界模型、专业求解器及独立安全校验确定可执行方案；以实时控制器实施运动协同、交通波抑制、安全中止和异常恢复。 | 研究跨主体控制冲突消解、区域失稳传播阻断及多网络替代运行；由恢复智能体组织授权内资源，按规定安全降级。 | 智能策略生成引擎、独立运行时安全控制器、交通服务异常恢复智能体。 | [M5](part-two-overview.html#M5)、[M6](part-two-overview.html#M6)、[M7](part-two-overview.html#M7)、[M8](part-two-overview.html#M8)；[T304](research-map-complete.html#T304)、[T305](research-map-complete.html#T305)、[T205](research-map-complete.html#T205)、[T203](research-map-complete.html#T203)、[T508](research-map-complete.html#T508) |

**场景定位：为客货服务提供共同运行保障，形成可嵌入自主载具、枢纽和道路设施的协同执行、安全联锁及恢复能力。交通管控是服务安全与时效的支撑，不单独作为新一轮攻关主线。**

### 2.3.3 系统效能联合验证

同一连续流路段、车辆构成、限速及需求条件下联合验证容量和安全代理量；在标准短时占道扰动后测量排队消散及再稳定时间。进一步进行实车与车路云在环验证；实际伤人事故率须通过足够暴露量的运营统计验证，不以仿真冲突率替代。

**研究依据：** CIRCLES开放道路联网车辆试验、FHWA主动交通管理和SFMTA路缘数字化为车路协同及空间组织提供案例。FHWA协同跟驰、速度协调和汇入研究提供容量外推参照。[[6]](https://highways.dot.gov/sites/fhwa.dot.gov/files/FHWA-HRT-21-008.pdf#page=112) [[12]](https://eta.lbl.gov/publications/traffic-control-connected-and) [[13]](https://ops.fhwa.dot.gov/atdm/approaches/atm.htm) [[14]](https://www.sfmta.com/digital-curb)
