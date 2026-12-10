## 2.4 交通设施：任务驱动的资源保障

**典型任务：** 枢纽连接道路需要检修，客货运输仍须连续运行；作业期间通信、算力和补能资源同时受到约束。

### 2.4.1 同一任务的三阶段对照

<div class="scenario-viewer" data-scenario-switcher>
<div class="scenario-toolbar">
<div class="scenario-tabs" role="tablist" aria-label="交通设施运行形态">
<button type="button" role="tab" id="infrastructure-tab-1" data-phase="current" aria-controls="infrastructure-panel-1" aria-selected="false" tabindex="-1">环节自主</button>
<button type="button" role="tab" id="infrastructure-tab-2" data-phase="high" aria-controls="infrastructure-panel-2" aria-selected="true" tabindex="0">任务自主</button>
<button type="button" role="tab" id="infrastructure-tab-3" data-phase="full" aria-controls="infrastructure-panel-3" aria-selected="false" tabindex="-1">体系自主</button>
</div>
<div class="scenario-visions" data-scene-visions="infrastructure" aria-live="polite"></div>
<div class="scenario-tools" role="group" aria-label="看图工具">
<button type="button" data-viewer-action="expand" aria-pressed="false">全屏看图</button>
</div>
</div>
<section class="scenario-panel" data-phase="current" role="tabpanel" id="infrastructure-panel-1" aria-labelledby="infrastructure-tab-1" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/infrastructure-stage-1.svg" alt="交通设施：环节自主"></div>
</section>
<section class="scenario-panel" data-phase="high" role="tabpanel" id="infrastructure-panel-2" aria-labelledby="infrastructure-tab-2">
<div class="scene-technologies" data-scene-techs="infrastructure-stage-2"></div>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/infrastructure-stage-2.svg" alt="交通设施：任务自主"></div>
</section>
<section class="scenario-panel" data-phase="full" role="tabpanel" id="infrastructure-panel-3" aria-labelledby="infrastructure-tab-3" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/infrastructure-stage-3.svg" alt="交通设施：体系自主"></div>
</section>
</div>

| 阶段 | 组织与运行机制 | 服务对象获得什么 | 产品与系统形态 |
| --- | --- | --- | --- |
| 环节自主 | 道路、通信、计算和能源各自监测维护，作业计划和保通安排由人员协调。 | 获得分系统的资源供给，运输方自行处理不可用影响。 | 设施监测、养护管理与资源运维系统 |
| 任务自主 | 保障智能体将设施状态转为可用容量，联合安排维护、保通和算网能资源，执行后核验服务恢复。 | 运输任务能够获得明确的容量、资源和维护窗口承诺。 | 设施容量评估系统、资源保障智能体、自主维护作业系统 |
| 体系自主 | 设施运营者与运输任务共同决定容量供给、资源配置及维护窗口，跨网失效时协同调整任务和资源，维持关键服务。 | 设施供给随交通需求、退化及风险持续适配。 | 交通设施与多资源协同运行平台 |

### 2.4.2 近期研发产品

| 产品与装备 | 服务对象与核心功能 |
| --- | --- |
| **设施容量评估系统** | 面向设施运营方，将材料、结构、荷载与环境状态转换为实际可用容量及养护条件。 |
| **资源保障智能体** | 面向枢纽及道路运营方，联合预留感知通信、算力、能源与作业资源，履行保障任务。 |
| **自主维护作业系统** | 面向养护单位，将巡检、作业装备、保通与复检贯通，验证实际恢复的服务能力。 |

### 2.4.3 能力瓶颈与关键技术

| 能力瓶颈 | 关键技术 | 支撑产品 |
| --- | --- | --- |
| 材料和结构监测量无法直接说明能够承载多少服务、何时必须维护。 | [10 材料结构状态感知与有效容量辨识](scenario-technologies.html#tech-10) | 设施容量评估系统 |
| 各类资源分别充足不代表同一任务能够在同一时空获得持续保障。 | [11 感知通信算力与能源联合配置](scenario-technologies.html#tech-11) | 资源保障智能体 |
| 检修和局部故障可能沿交通、通信、算力与能源依赖关系扩散。 | [12 多网失效推演与服务恢复优化](scenario-technologies.html#tech-12) | 自主维护作业系统、资源保障智能体 |

### 2.4.4 场景验证

在同一运输需求、维护任务和资源预算下，检验设施容量、资源承诺及实际作业完成情况；开展资源失效与替代试验，核验关键客货服务是否持续。

**对应指标：** [M6](expected-metrics.html#M6)、[M8](expected-metrics.html#M8)。**研究资料：** [[15]](https://cordis.europa.eu/article/id/459627-improving-road-worker-safety-with-automated-robotic-systems) [[16]](https://www.nist.gov/publications/advancing-resilience-across-lifeline-infrastructure-systems-need-consistent-guidance)
