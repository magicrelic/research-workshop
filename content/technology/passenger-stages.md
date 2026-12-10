## 2.1 客运：全程按需服务

**典型任务：** 一位需要无障碍接驳的旅客，委托交通服务在上午9点前从居住地送达另一城市的医院；途中列车晚点。

### 2.1.1 同一任务的三阶段对照

<div class="scenario-viewer" data-scenario-switcher>
<div class="scenario-toolbar">
<div class="scenario-tabs" role="tablist" aria-label="客运运行形态">
<button type="button" role="tab" id="passenger-tab-1" data-phase="current" aria-controls="passenger-panel-1" aria-selected="false" tabindex="-1">环节自主</button>
<button type="button" role="tab" id="passenger-tab-2" data-phase="high" aria-controls="passenger-panel-2" aria-selected="true" tabindex="0">任务自主</button>
<button type="button" role="tab" id="passenger-tab-3" data-phase="full" aria-controls="passenger-panel-3" aria-selected="false" tabindex="-1">体系自主</button>
</div>
<div class="scenario-visions" data-scene-visions="passenger" aria-live="polite"></div>
<div class="scenario-tools" role="group" aria-label="看图工具">
<button type="button" data-viewer-action="expand" aria-pressed="false">全屏看图</button>
</div>
</div>
<section class="scenario-panel" data-phase="current" role="tabpanel" id="passenger-panel-1" aria-labelledby="passenger-tab-1" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/passenger-stage-1.svg" alt="客运：环节自主"></div>
</section>
<section class="scenario-panel" data-phase="high" role="tabpanel" id="passenger-panel-2" aria-labelledby="passenger-tab-2">
<div class="scene-technologies" data-scene-techs="passenger-stage-2"></div>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/passenger-stage-2.svg" alt="客运：任务自主"></div>
</section>
<section class="scenario-panel" data-phase="full" role="tabpanel" id="passenger-panel-3" aria-labelledby="passenger-tab-3" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/passenger-stage-3.svg" alt="客运：体系自主"></div>
</section>
</div>

| 阶段 | 组织与运行机制 | 服务对象获得什么 | 产品与系统形态 |
| --- | --- | --- | --- |
| 环节自主 | 旅客分别购票、叫车并安排无障碍服务；晚点后自行联系改接。 | 获得各段运输产品，承担接续协调。 | 导航、售票、网约车与站内服务系统 |
| 任务自主 | 服务智能体联合安排接驳、班次和辅助服务；根据晚点重排已承诺资源，核验实际送达。交通管理独立保障路网运行。 | 一次委托到达目标，持续获得接送及改接服务。 | 全程出行服务智能体、联程履约系统、接驳联锁装置 |
| 体系自主 | 大量出行任务在生成服务承诺时共同协调道路、站台和接驳时隙；需求、运力与通行安排同步调整，管理侧实施公共治理与例外干预。 | 个人行程与全网运行相互适配，保持到达保障。 | 运输服务与交通运行协同平台 |

### 2.1.2 近期研发产品

| 产品与装备 | 服务对象与核心功能 |
| --- | --- |
| **全程出行服务智能体** | 面向旅客与枢纽服务方，接受到达时限、费用和无障碍需求，形成可核验的联程委托。 |
| **联程履约系统** | 面向联运运营商，联合落实座位、接驳和辅助服务；晚点后执行改接并确认到达。 |
| **接驳联锁装置** | 面向车站与接驳车辆，完成精准停靠、乘客到位识别及车门、坡板联动。 |

### 2.1.3 能力瓶颈与关键技术

| 能力瓶颈 | 关键技术 | 支撑产品 |
| --- | --- | --- |
| 出发地和目的地不足以表达到达时限、辅助服务及合乘接受条件。 | [1 出行意图识别与行为响应学习](scenario-technologies.html#tech-1) | 全程出行服务智能体 |
| 分方式派单难以同时兼顾服务覆盖、候车时间与车辆利用。 | [2 多方式运力与个体需求动态匹配](scenario-technologies.html#tech-2) | 联程履约系统 |
| 行程计算可行不等于乘客、车辆、站点和辅助设施能够同步就绪。 | [3 跨方式时空同步与可靠接续](scenario-technologies.html#tech-3) | 联程履约系统、接驳联锁装置 |

### 2.1.4 场景验证

在相同需求覆盖、运力规模和服务范围下，对照独立运营与联合运营，同时检验接续兑现、车辆利用和实际自主履约；平均候车不超过5分钟，并固定可接受绕行条件。

**对应指标：** [M1](expected-metrics.html#M1)、[M2](expected-metrics.html#M2)、[M8](expected-metrics.html#M8)。**研究资料：** [[3]](https://pmc.ncbi.nlm.nih.gov/articles/PMC5255617/) [[8]](https://xxgk.mot.gov.cn/2020/jigou/ysfws/202308/t20230802_3879207.html) [[9]](https://www.dlr.de/en/research-and-transfer/projects-and-missions/u-shift)
