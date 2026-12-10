## 2.2 货物运输：全过程自主交付

**典型任务：** 产业集群内一批零部件须在一小时内送达工厂；原通道受阻，车辆电量不足以直接完成改道运输。

### 2.2.1 同一任务的三阶段对照

<div class="scenario-viewer" data-scenario-switcher>
<div class="scenario-toolbar">
<div class="scenario-tabs" role="tablist" aria-label="货运运行形态">
<button type="button" role="tab" id="freight-tab-1" data-phase="current" aria-controls="freight-panel-1" aria-selected="false" tabindex="-1">环节自主</button>
<button type="button" role="tab" id="freight-tab-2" data-phase="high" aria-controls="freight-panel-2" aria-selected="true" tabindex="0">任务自主</button>
<button type="button" role="tab" id="freight-tab-3" data-phase="full" aria-controls="freight-panel-3" aria-selected="false" tabindex="-1">体系自主</button>
</div>
<div class="scenario-visions" data-scene-visions="freight" aria-live="polite"></div>
<div class="scenario-tools" role="group" aria-label="看图工具">
<button type="button" data-viewer-action="expand" aria-pressed="false">全屏看图</button>
</div>
</div>
<section class="scenario-panel" data-phase="current" role="tabpanel" id="freight-panel-1" aria-labelledby="freight-tab-1" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/freight-stage-1.svg" alt="货物运输：环节自主"></div>
</section>
<section class="scenario-panel" data-phase="high" role="tabpanel" id="freight-panel-2" aria-labelledby="freight-tab-2">
<div class="scene-technologies" data-scene-techs="freight-stage-2"></div>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/freight-stage-2.svg" alt="货物运输：任务自主"></div>
</section>
<section class="scenario-panel" data-phase="full" role="tabpanel" id="freight-panel-3" aria-labelledby="freight-tab-3" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/freight-stage-3.svg" alt="货物运输：体系自主"></div>
</section>
</div>

| 阶段 | 组织与运行机制 | 服务对象获得什么 | 产品与系统形态 |
| --- | --- | --- | --- |
| 环节自主 | 调度员分配运输、换装和补能任务；局部车辆、仓储或装卸作业可自动完成。 | 分段跟踪订单，人工协调受阻后的运输安排。 | 运输管理、仓储管理与单机自动化装备 |
| 任务自主 | 物流智能体依据交付时限联合安排集拼、换装、改道及补能，装备自主交接并确认签收；路网和场站保持各自保障闭环。 | 一次委托交付目标，运输异常由履约系统连续处理。 | 生产物流履约系统、协同换装装置、货物交接核验终端 |
| 体系自主 | 生产与运输任务共同协调道路、仓储、装卸和能源资源；任务承诺与可用通行能力同步形成，供应网络随扰动调整。 | 供料、运输及共享资源协调运行，持续保障关键交付。 | 生产物流与交通资源协同平台 |

### 2.2.2 近期研发产品

| 产品与装备 | 服务对象与核心功能 |
| --- | --- |
| **生产物流履约系统** | 面向制造企业与物流运营商，将供料时刻、库存和运输需求编成任务，联合安排集拼、路径与补能。 |
| **协同换装装置** | 面向物流枢纽，完成载货单元与车辆、机器人、工位之间的自主对接、移载和锁固。 |
| **货物交接核验终端** | 面向发货、承运与收货方，以实物身份、数量、状态和到位证据确认交接及责任转移。 |

### 2.2.3 能力瓶颈与关键技术

| 能力瓶颈 | 关键技术 | 支撑产品 |
| --- | --- | --- |
| 分散订单的重量、体积、温控与供料时窗不同，集拼效率与限时交付相互制约。 | [4 生产时窗约束的货流聚合与集拼](scenario-technologies.html#tech-4) | 生产物流履约系统 |
| 车辆和机器人各自能运行，仍可能因时序、机械接口及实物状态不一致而无法完成交接。 | [5 异构装备自主对接与协同移载](scenario-technologies.html#tech-5) | 协同换装装置、货物交接核验终端 |
| 改道改变运输时长和能耗，局部重排可能造成换装或供料失约。 | [6 运输、换装与补能联合排程](scenario-technologies.html#tech-6) | 生产物流履约系统 |

### 2.2.4 场景验证

在同一产业集群、货类、服务范围和交付要求下，联合统计一小时送达、全网空驶与全过程自主履约；发运等待、换装、补能和实际签收纳入完整任务时间。

**对应指标：** [M3](expected-metrics.html#M3)、[M4](expected-metrics.html#M4)、[M8](expected-metrics.html#M8)。**研究资料：** [[1]](https://xxgk.mot.gov.cn/2020/jigou/zhghs/202612/t20261204_4229265.html) [[10]](https://www.etp-logistics.eu/from-automated-trucks-to-automated-logistics-key-lessons-from-modi/) [[11]](https://www.etp-logistics.eu/roadmaps-3-2/corridors-hubs-and-synchromodality-2/)
