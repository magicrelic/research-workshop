## 2.3 交通组织：高容量安全稳定运行

**典型任务：** 综合枢纽早高峰期间，接驳车辆、社会车辆与装卸车辆共同使用道路，一处短时占道引发排队。

### 2.3.1 同一任务的三阶段对照

<div class="scenario-viewer" data-scenario-switcher>
<div class="scenario-toolbar">
<div class="scenario-tabs" role="tablist" aria-label="交通组织运行形态">
<button type="button" role="tab" id="traffic-tab-1" data-phase="current" aria-controls="traffic-panel-1" aria-selected="false" tabindex="-1">环节自主</button>
<button type="button" role="tab" id="traffic-tab-2" data-phase="high" aria-controls="traffic-panel-2" aria-selected="true" tabindex="0">任务自主</button>
<button type="button" role="tab" id="traffic-tab-3" data-phase="full" aria-controls="traffic-panel-3" aria-selected="false" tabindex="-1">体系自主</button>
</div>
<div class="scenario-visions" data-scene-visions="traffic" aria-live="polite"></div>
<div class="scenario-tools" role="group" aria-label="看图工具">
<button type="button" data-viewer-action="expand" aria-pressed="false">全屏看图</button>
</div>
</div>
<section class="scenario-panel" data-phase="current" role="tabpanel" id="traffic-panel-1" aria-labelledby="traffic-tab-1" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/traffic-stage-1.svg" alt="交通组织：环节自主"></div>
</section>
<section class="scenario-panel" data-phase="high" role="tabpanel" id="traffic-panel-2" aria-labelledby="traffic-tab-2">
<div class="scene-technologies" data-scene-techs="traffic-stage-2"></div>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/traffic-stage-2.svg" alt="交通组织：任务自主"></div>
</section>
<section class="scenario-panel" data-phase="full" role="tabpanel" id="traffic-panel-3" aria-labelledby="traffic-tab-3" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/traffic-stage-3.svg" alt="交通组织：体系自主"></div>
</section>
</div>

| 阶段 | 组织与运行机制 | 服务对象获得什么 | 产品与系统形态 |
| --- | --- | --- | --- |
| 环节自主 | 信号、诱导和局部车路协同分别运行，跨路口、跨方式处置由人员协调。 | 获得局部通行引导，运输任务自行适应拥堵。 | 信号控制、路况监测与事件处置系统 |
| 任务自主 | 保障智能体识别扰动，推演信号、速度及路缘调整方案并执行反馈；运输服务系统接收路况和引导后调整行程。 | 交通保障任务形成闭环，兼顾通行效率、安全与恢复。 | 交通运行保障智能体、交通推演决策系统、空间切换控制器 |
| 体系自主 | 大量运输任务在接受服务和选择路径时即协调通行时隙、车道与路缘资源；运行秩序由运输活动共同形成，管理保留规则监督和例外处置。 | 运输承诺与通行资源相匹配，减少常态冲突及外部直接干预。 | 运输任务与通行资源协同运行平台 |

### 2.3.2 近期研发产品

| 产品与装备 | 服务对象与核心功能 |
| --- | --- |
| **交通运行保障智能体** | 面向路网运营和交通管理，完成扰动识别、方案调用、跨设备执行及效果复核。 |
| **交通推演决策系统** | 面向交通运行人员，对信号、限速、车道和诱导动作开展多尺度干预推演。 |
| **空间切换控制器** | 面向路缘、车道和枢纽作业区，核验净空、隔离及过渡条件并执行用途切换。 |

### 2.3.3 能力瓶颈与关键技术

| 能力瓶颈 | 关键技术 | 支撑产品 |
| --- | --- | --- |
| 人驾、自动驾驶与慢行主体响应不同，局部速度优化可能诱发交通波或转移冲突。 | [7 混合交通行为响应与稳定性控制](scenario-technologies.html#tech-7) | 交通运行保障智能体 |
| 空间用途可调整，但行人、排队与现场作业使切换存在安全边界。 | [8 交通空间重构与安全切换](scenario-technologies.html#tech-8) | 空间切换控制器 |
| 局部有效的调控未必改善走廊或网络，干预结果难由相关性预测保证。 | [9 跨尺度交通推演与协同决策](scenario-technologies.html#tech-9) | 交通推演决策系统 |

### 2.3.4 场景验证

固定需求、车辆组成、协同车辆比例及安全条件，联合验证稳定容量、伤人事故暴露与标准扰动恢复。局部控制改善须同时检查邻近区域回溢及行人、慢行影响。

**对应指标：** [M5](expected-metrics.html#M5)、[M6](expected-metrics.html#M6)、[M7](expected-metrics.html#M7)、[M8](expected-metrics.html#M8)。**研究资料：** [[6]](https://highways.dot.gov/sites/fhwa.dot.gov/files/FHWA-HRT-21-008.pdf#page=112) [[12]](https://eta.lbl.gov/publications/traffic-control-connected-and) [[13]](https://ops.fhwa.dot.gov/atdm/approaches/atm.htm) [[14]](https://www.sfmta.com/digital-curb)
