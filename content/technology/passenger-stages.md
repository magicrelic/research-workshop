# 第二部分　未来交通场景、关键技术与研发地图

## 2.1 客运：全程按需服务

**指标牵引：[M1](part-two-overview.html#M1)、[M2](part-two-overview.html#M2)、[M8](part-two-overview.html#M8)。** 以出行者的完整活动需求为起点，将小型按需载运装备与大容量骨干交通网络组合，通过交通垂域大模型认知需求及求解行程，由交通智能体互联网组织可承诺的运力资源，以具身装备完成接驳、上下客及实体服务交付。

### 2.1.1 场景演进与新运行机制

<div class="scenario-viewer" data-scenario-switcher>
<div class="scenario-toolbar">
<div class="scenario-tabs" role="tablist" aria-label="客运运行形态">
<button type="button" role="tab" id="passenger-tab-1" data-phase="current" aria-controls="passenger-panel-1" aria-selected="false" tabindex="-1"><svg aria-hidden="true" focusable="false" width="62" height="28" viewBox="0 0 70 33" style="display:block;margin:0 auto 3px"><path d="M4 5h6l11 8h21l12-9h12 M4 29h6l11-12h21l13 12h11" stroke="#bac0c0" stroke-width="1.3" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M42 15l11 5 9-15m-9 15 9 8" stroke="#e0e3e3" stroke-width="1" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="6" cy="5" r="3.4" fill="#f6e6cd" stroke="#ad600f" stroke-width="2"/><circle cx="21" cy="14" r="3.4" fill="#f6e6cd" stroke="#ad600f" stroke-width="2"/><circle cx="43" cy="14" r="3.4" fill="#f6e6cd" stroke="#ad600f" stroke-width="2"/></svg>环节自主</button>
<button type="button" role="tab" id="passenger-tab-2" data-phase="high" aria-controls="passenger-panel-2" aria-selected="true" tabindex="0"><svg aria-hidden="true" focusable="false" width="62" height="28" viewBox="0 0 70 33" style="display:block;margin:0 auto 3px"><path d="M4 5h6l11 8h21l12-9h12 M4 29h6l11-12h21l13 12h11" stroke="#bac0c0" stroke-width="1.3" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M42 15l11 5 9-15m-9 15 9 8" stroke="#e0e3e3" stroke-width="1" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 5h6l11 8h21l12-9h12" stroke="#08786f" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 29h6l11-12h21l13 12h11" stroke="#ae415e" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 29h6l11-12h21l13 12h11" stroke="white" stroke-width="0.8" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 3"/></svg>任务自主</button>
<button type="button" role="tab" id="passenger-tab-3" data-phase="full" aria-controls="passenger-panel-3" aria-selected="false" tabindex="-1"><svg aria-hidden="true" focusable="false" width="62" height="28" viewBox="0 0 70 33" style="display:block;margin:0 auto 3px"><path d="M4 5h6l11 8h21l12-9h12 M4 29h6l11-12h21l13 12h11" stroke="#bac0c0" stroke-width="1.3" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M42 15l11 5 9-15m-9 15 9 8" stroke="#e0e3e3" stroke-width="1" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 5h6l11 8h21l12-9h12" stroke="#70509f" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 29h6l11-12h21l13 12h11" stroke="#70509f" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M4 29h6l11-12h21l13 12h11" stroke="white" stroke-width="0.8" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1 3"/><path d="M42 15l11 5 9-15m-9 15 9 8" stroke="#70509f" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>体系自主</button>
</div>
<div class="scenario-visions" aria-live="polite">
<p class="scenario-vision" data-phase="current" hidden>分方式出行</p>
<p class="scenario-vision" data-phase="high">全程按需客运</p>
<p class="scenario-vision" data-phase="full" hidden>开放客运网络</p>
</div>
<div class="scenario-tools" role="group" aria-label="看图工具">
<button type="button" data-viewer-action="expand" aria-pressed="false">全屏看图</button>
</div>
</div>
<section class="scenario-panel" data-phase="current" role="tabpanel" id="passenger-panel-1" aria-labelledby="passenger-tab-1" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/passenger-stage-1.svg" alt="客运：环节自主"></div>
</section>
<section class="scenario-panel" data-phase="high" role="tabpanel" id="passenger-panel-2" aria-labelledby="passenger-tab-2">
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/passenger-stage-2.svg" alt="客运：任务自主"></div>
</section>
<section class="scenario-panel" data-phase="full" role="tabpanel" id="passenger-panel-3" aria-labelledby="passenger-tab-3" hidden>
<div class="scenario-canvas" tabindex="0" aria-label="场景图"><img src="images/passenger-stage-3.svg" alt="客运：体系自主"></div>
</section>
</div>

| 环节自主 | 任务自主 | 体系自主 |
| --- | --- | --- |
| 分方式出行：固定线路公交、轨道、私家车及网约车分别组织；旅客自行规划、购票、换乘，部分驾驶和服务环节自主化。 | 全程按需客运：自主接驳车辆、新一代高速运输、限定域低空及局部胶囊运输融入既有网络。旅客一次委托，服务智能体组织运力、合乘和接续，现场装备完成实际接送。 | 开放客运网络：独立运营主体根据活动需求动态形成联合服务关系，开放座位、接驳节点和可组合载运单元，共同兑现全程服务。 |

![图2-2 客运关键技术支撑链](images/part2-passenger-system.png)

*图2-2 客运阶段演进及关键技术支撑链*

### 2.1.2 能力约束与关键技术推导

个性化出行要求及时响应，集约运输要求聚合需求；运力规模、车内空间、站内步行和上下客条件共同限制可行方案。数字行程不能保证实际座位、接驳设施和服务责任落实。需要同时改变物理运力、需求表达、专业求解和资源承诺机制，才能在有限运力下实现高可靠性与高载客效率。

**技术体系：** K03识别真实服务委托；K05求解联合运力，K06落实跨主体服务承诺；K04将运力转成可调用资源，K01和K02提供真实载运及接续能力，K07组织全程执行及异常改接。服务证据进入世界模型和虚实训练，修正需求响应及接续策略。

| 关键技术（条件） | 能力瓶颈 | 任务自主：研发内容 | 体系自主：深化方向 | 技术及装备产出 | 支撑指标 / 地图节点 |
| --- | --- | --- | --- | --- | --- |
| <span id="K01"></span>**K01 任务可重构自主客运装备**（P/I/O） | 运力容量、线路与服务边界固定，短途接驳和干线能力错配。 | 在既有自主驾驶底盘上研制可替换的接驳、无障碍服务功能舱及乘员状态传感部件；形成舱体接口、机械锁止、端侧具身执行及车型容量匹配方法。 | 研究异构载运单元的动态组合、编组及跨运营网络适配；按运行域、安全认证及全寿命成本确定机械或电子编组路线。 | 自主接驳载具样机、功能舱、编组控制部件、客运网络设计方法。 | [M2](part-two-overview.html#M2)、[M8](part-two-overview.html#M8)；[T601](research-map-complete.html#T601)、[T301](research-map-complete.html#T301)、[T506](research-map-complete.html#T506)、[T507](research-map-complete.html#T507) |
| <span id="K02"></span>**K02 智能接驳联锁装备**（P/I/O/R） | 站内步行、上下客、停靠及无障碍服务具有时间波动，数字行程不能保证物理接续。 | 研制精准停靠、自动门/坡板联动、乘客到位识别、机械联锁及现场净空确认装置；以具身作业技能学习适配不同车辆和站点。 | 研究共享接驳节点的异构设备自动对接、动态泊位供给及跨方式接续；延伸至地空转运节点。 | 人车站接续联锁装置、无障碍接驳装备、枢纽接续作业控制器。 | [M1](part-two-overview.html#M1)、[M2](part-two-overview.html#M2)、[M8](part-two-overview.html#M8)；[T602](research-map-complete.html#T602)、[T506](research-map-complete.html#T506)、[T507](research-map-complete.html#T507)、[T605](research-map-complete.html#T605) |
| <span id="K03"></span>**K03 个体出行服务智能体**（I/O/R） | OD不能表达真实到达时限和可接受服务集合；方案推荐不等于旅客同意。 | 融合授权的日程、活动地点、语音及出行偏好，利用交通时空原生大模型理解完整活动需求；通过行为响应学习辨识合乘、候车、绕行及换乘接受条件，将意图转为可校验委托。 | 通过交通智能体互联网发现不同服务提供者，持续更新个体任务、偏好和授权，在用户选择及安全边界内形成动态联程服务。 | 多模态服务委托智能体、个人出行智能体、出行需求响应模型、服务触达终端。 | [M1](part-two-overview.html#M1)、[M2](part-two-overview.html#M2)、[M8](part-two-overview.html#M8)；[T101](research-map-complete.html#T101)、[T102](research-map-complete.html#T102)、[T401](research-map-complete.html#T401)、[T402](research-map-complete.html#T402)、[T406](research-map-complete.html#T406) |
| <span id="K04"></span>**K04 异构客运智能体能力互认**（P/I/R） | 车辆、站点、班次、座位及服务权限分散于独立系统，不能实时查询与调用。 | 将车辆座位、站点时隙、运行域、物理接口、乘客服务能力和授权编译为可验证能力描述；通过具身智能体自主执行模组接通实际控制和状态反馈。 | 研究跨运营网络能力自主发现、语义匹配及资源承诺；验证新接入设备的机械兼容性、认证状态和控制边界。 | 装备智能体能力描述、任务编译器、具身智能体执行模组、资源互认组件。 | [M1](part-two-overview.html#M1)、[M2](part-two-overview.html#M2)、[M8](part-two-overview.html#M8)；[T201](research-map-complete.html#T201)、[T502](research-map-complete.html#T502)、[T503](research-map-complete.html#T503)、[T204](research-map-complete.html#T204) |
| <span id="K05"></span>**K05 多方式客运网络动态重构**（I/O） | 独立派单、固定线路和换乘规划割裂；最短行程不一定集约且可靠。 | 利用交通垂域科学计算大模型自动形式化运力、候车、绕行、班次及接续约束；自主合成经验证的专业求解程序，滚动优化合乘、调位、骨干网络接驳及运力配置。 | 研究开放运营网络下的分布式联合求解与运力动态组合；结合实际行为及履约反馈修正供需模型和服务边界。 | 客运网络动态重构引擎、可验证专业计算能力库、联程产品生成智能体。 | [M1](part-two-overview.html#M1)、[M2](part-two-overview.html#M2)；[T301](research-map-complete.html#T301)、[T307](research-map-complete.html#T307)、[T308](research-map-complete.html#T308)、[T104](research-map-complete.html#T104)、[T303](research-map-complete.html#T303) |
| <span id="K06"></span>**K06 联程服务智能体资源承诺**（I/O/R） | 运营商有各自收益、权限和时刻表，算得出组合方案却无法落实座位和服务责任。 | 在既定合作关系内，联程产品生成智能体将分段运输和站内服务转换为可报价、可预订产品；研究座位/时窗锁定、联合服务承诺、清分及违约补偿的可验证机制。 | 利用交通智能体互联网动态组网，按需求匹配运营主体，协商可用运力、收益及接续责任，建立新的联合服务关系。 | 联程产品生成引擎、资源承诺协议、智能体服务交易清分模块。 | [M1](part-two-overview.html#M1)、[M8](part-two-overview.html#M8)；[T104](research-map-complete.html#T104)、[T202](research-map-complete.html#T202)、[T204](research-map-complete.html#T204)、[T105](research-map-complete.html#T105) |
| <span id="K07"></span>**K07 全程客运履约智能体**（P/I/O/R） | 延误、临时停运和乘客状态变化导致既有行程失效；改接建议无法确保执行。 | 研究交通智能体长程自主执行：将已承诺资源下发至车辆、车站和接驳装置；按现场到发、乘客到位及门控反馈进行事件驱动重排，核验实际接送和交付。 | 跨运营主体动态组织替代服务，处理资源撤销和接续失效；在授权及安全边界内自主恢复，保留人工例外接管。 | 全程客运履约智能体、长程执行引擎、实体服务核验终端。 | [M1](part-two-overview.html#M1)、[M8](part-two-overview.html#M8)；[T203](research-map-complete.html#T203)、[T206](research-map-complete.html#T206)、[T205](research-map-complete.html#T205)、[T504](research-map-complete.html#T504)、[T602](research-map-complete.html#T602) |

**典型服务切入点：综合枢纽的自主接驳、无障碍出行和联程保障。以实际接送、接续和交付为服务结果，面向旅客、枢纽运营商及运输企业形成可独立验收的服务单元。**

### 2.1.3 系统效能联合验证

在同一需求样本与固定运力预算下，对照分方式独立运营和联合运营；同时统计联程接续、有效载客、候车、绕行与自主履约。设置延误、接驳泊位冲突、运力撤销和行动不便旅客等工况；从仿真、真实运营平台对接到接驳枢纽和车队试验逐级验证。

**研究依据：** 联程运输服务品牌政策及大湾区城际票务协同是服务组织基础；DLR U-Shift提供模块化装备设计参照。共享客运真实订单仿真说明灵活性和集约化可联合求解。[[3]](https://pmc.ncbi.nlm.nih.gov/articles/PMC5255617/) [[8]](https://xxgk.mot.gov.cn/2020/jigou/ysfws/202308/t20230802_3879207.html) [[9]](https://www.dlr.de/en/research-and-transfer/projects-and-missions/u-shift)
