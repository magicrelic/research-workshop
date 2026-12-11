# 第二部分　未来交通场景、关键技术与研发地图

## 2.4 交通设施：任务驱动的资源保障

**指标牵引：[M8](part-two-overview.html#M8)；支撑 [M1](part-two-overview.html#M1)—[M7](part-two-overview.html#M7)。** 以道路、枢纽及新型交通空间为载体，将新材料与感知构件形成的设施能力，以及通信、算力、能源等资源，转化为可核验、可承诺的供给能力。通过自感知设施构件、维护机器人、自动供能装置形成物理供给能力，由保障智能体组织算网能资源，利用世界模型与专业计算实现关联失效下的服务恢复。

### 2.4.1 场景演进与新运行机制

客货运输服务方提出运输作业需求，交通运行组织方提出容量和安全保障需求。供给侧由设施运营、设施运维、能源、通信和算力运营方组成，分别掌握开放容量、运维窗口、功率、带宽和计算能力。

<div class="scenario-viewer" data-scenario-switcher>
<div class="scenario-toolbar" style="display:flex;justify-content:flex-end">
<div class="scenario-tools" role="group" aria-label="看图工具">
<button type="button" data-viewer-action="expand" aria-pressed="false">全屏看图</button>
</div>
</div>
<section class="scenario-panel" aria-label="交通设施三阶段对照">
<div class="scenario-canvas" tabindex="0" aria-label="交通设施三阶段对照图"><img src="images/infrastructure-supply.svg" alt="同一批运输及运行需求与各专业资源对照。左栏各自配置，中栏围绕任务联合预留，右栏需求时段、设施开放和运维安排随多网容量共同调整，部分计算与通信保障由替代节点接续。"></div>
</section>
</div>

| 阶段 | 谁组织保障 | 运输需求与资源供给的关系 |
| --- | --- | --- |
| 环节自主 | 各专业分别运营设施与网络，构件感知、设备监测、现场作业可局部自主执行。人员核对各项条件并衔接保障。 | 运输和运行使用既有开放时段与资源，单个专业的可用能力还需与其他专业逐项匹配。 |
| 任务自主 | 围绕一份运输或运行保障任务，保障服务方按既定接口联合预留空间、作业时窗、供能、通信与算力。运维方确认设施可用状态。 | 任务需要的资源在同一服务时段内兑现，并按实际获得的容量和服务质量核验。各网按授权规则处理容量竞争。 |
| 体系自主 | 运输、运行与各资源运营方直接协商。运输方调整运力投放和作业时段，设施运营与运维方调整开放及维护窗口，能源、通信和算力方重配负荷或启用替代节点。 | 可用容量约束运输承诺，汇集的运输需求也改变各网供给安排。跨网协商承担日常资源协调，公共治理保留安全边界、监督和例外处置。 |

![图2-5 交通设施关键技术支撑链](images/part2-infrastructure-system.png)

*图2-5 交通设施阶段演进及关键技术支撑链*

### 2.4.2 能力约束与关键技术推导

同一运输任务同时受通行空间、通信可靠性、算力与能源余量约束。设施状态会改变实际运输能力，多个资源网络存在关联失效。只有设施自身具备感知、作业及安全切换能力，智能体才能形成真实的资源供给和恢复服务，而不是停留在告警及调度建议。

**技术体系：** K21提供可感知、可更换的物理设施，K23识别其有效容量；K24组织任务所需算网能资源，K26推演并组织跨资源替代方案；K22和K25完成维护、补能及实体作业。故障、交付和恢复证据用于虚实联合失效试验。

| 关键技术（条件） | 能力瓶颈 | 任务自主：研发内容 | 体系自主：深化方向 | 技术及装备产出 | 支撑指标 / 地图节点 |
| --- | --- | --- | --- | --- | --- |
| <span id="K21"></span>**K21 自感知可更换交通设施**（P/I） | 传统结构、交通装备及感知设施分别设计，施工和维护占用运行空间。 | 研究高耐久材料、嵌入式传感、模块化构件及其与自主作业装备的物理兼容；将状态可观测性、部件可更换性和运行安全纳入设施工程设计。 | 面向立体交通和自主载具形成可重构、可快速更换的设施节点，开展地空共享转运及模块化维护适配。 | 自感知设施样件、模块化构件、嵌入式感知部件、转运节点工程方案。 | [M5](part-two-overview.html#M5)、[M6](part-two-overview.html#M6)、[M8](part-two-overview.html#M8)；[T607](research-map-complete.html#T607)、[T605](research-map-complete.html#T605) |
| <span id="K22"></span>**K22 交通设施自主维护作业装备**（P/I/O） | 巡检间隔长、隐蔽损伤难识别、人工维护影响通行安全和能力。 | 融合多模态认知大模型和自主巡检设备，研究缺陷定位、交通具身VLA大模型适配及限定域维护技能习得；开发检测、作业和安全隔离部件，核验实际维护结果。 | 研究跨设施维护智能体的任务自主组织、模块化部件更换和异常恢复，形成连续运行条件下的自主维护服务。 | 自主巡检维护机器人、缺陷识别模型、作业功能模组、实体维护核验装置。 | [M6](part-two-overview.html#M6)、[M7](part-two-overview.html#M7)、[M8](part-two-overview.html#M8)；[T608](research-map-complete.html#T608)、[T406](research-map-complete.html#T406)、[T506](research-map-complete.html#T506)、[T507](research-map-complete.html#T507) |
| <span id="K23"></span>**K23 交通设施有效容量认知模型**（P/I） | 静态设计容量与实际结构状态、环境、运行条件和设施可用性不一致。 | 融合结构、环境、交通荷载及设备感知，利用多模态认知模型和世界模型辨识可用通行能力、作业窗口及风险等级，在线校准设施状态到服务能力的映射。 | 研究跨设施、跨方式能力的联合认知及风险传播，以可验证的服务能力描述接入交通智能体互联网。 | 设施有效容量认知模型、可调用资源状态接口、边缘认知终端。 | [M5](part-two-overview.html#M5)、[M6](part-two-overview.html#M6)、[M7](part-two-overview.html#M7)；[T406](research-map-complete.html#T406)、[T403](research-map-complete.html#T403)、[T405](research-map-complete.html#T405)、[T501](research-map-complete.html#T501)、[T607](research-map-complete.html#T607) |
| <span id="K24"></span>**K24 算网能保障智能体**（P/I/R） | 通信覆盖、时延、算力和装备接口各自配置，难以保证交通任务实时执行。 | 研发云边端实时执行模组、现场资源状态感知及确定性调度接口；智能体根据服务任务的控制周期、时延、能量及安全需求预留算力、网络和能源资源，验证断连及故障切换。 | 研究跨独立资源网络的能力互认、动态供给及多路径替代，依据实际任务约束开展自治协商与安全降级。 | 算网能保障智能体、具身执行模组、边缘实时计算控制装备。 | [M1](part-two-overview.html#M1)—[M8](part-two-overview.html#M8)；[T505](research-map-complete.html#T505)、[T503](research-map-complete.html#T503)、[T502](research-map-complete.html#T502)、[T202](research-map-complete.html#T202)、[T508](research-map-complete.html#T508) |
| <span id="K25"></span>**K25 运输装备双向供能装置**（P/I/O） | 运输任务与充换电、供能功率和配电负荷不协调，补能等待占用运输时间。 | 研发自主充换电的定位对接、功率控制及电气安全保护装置，结合保障智能体核验电量、工位和补能承诺，将补能融入运输时窗求解。 | 在电网许可、安全和运输服务优先约束下，研究跨场站自动供能、移动储能及充储放电双向协同。 | 自动补能装置、供能控制器、能源状态传感接口、算网能保障智能体。 | [M3](part-two-overview.html#M3)、[M4](part-two-overview.html#M4)、[M8](part-two-overview.html#M8)；[T609](research-map-complete.html#T609)、[T505](research-map-complete.html#T505)、[T202](research-map-complete.html#T202)、[T306](research-map-complete.html#T306) |
| <span id="K26"></span>**K26 异构资源网络自主重构**（P/I/O/R） | 交通、通信、算力及能源之间的失效传播不可独立分析，单资源恢复不保证运输功能恢复。 | 利用跨资源网络失效传播模型和世界模型推演交通任务受损范围；异常恢复智能体通过垂域科学计算调用替代资源，执行故障隔离、降级和服务恢复并核验结果。 | 研究多个独立资源运营主体在交通智能体互联网中的动态组网、跨网络资源承诺及联合恢复，优先保障必要运输服务。 | 资源网络重构引擎、保障恢复智能体、备用资源安全切换控制器。 | [M6](part-two-overview.html#M6)、[M7](part-two-overview.html#M7)、[M8](part-two-overview.html#M8)；[T306](research-map-complete.html#T306)、[T405](research-map-complete.html#T405)、[T205](research-map-complete.html#T205)、[T204](research-map-complete.html#T204)、[T403](research-map-complete.html#T403)、[T508](research-map-complete.html#T508) |

**设施保障以运输及运行任务实际获得的可用空间、通信、算力和能源验收，并核验资源切换后的服务连续性。**

### 2.4.3 系统效能联合验证

将资源保障作为四类任务联合试验条件：在交通高峰及通信下降、计算节点故障、充电资源不足、设施局部关闭时，验证资源发现、预留、切换与安全降级是否成功；检查四类任务各自的M8及对M1—M7的影响。不把5分钟道路排队消散外推为所有基础设施的修复时间。

**研究依据：** InfraROB机器人养护与NIST生命线基础设施韧性研究，分别支撑物理装备能力及多网络服务连续性研究。[[15]](https://cordis.europa.eu/article/id/459627-improving-road-worker-safety-with-automated-robotic-systems) [[16]](https://www.nist.gov/publications/advancing-resilience-across-lifeline-infrastructure-systems-need-consistent-guidance)
