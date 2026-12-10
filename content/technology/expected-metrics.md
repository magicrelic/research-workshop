# 第四章　预期指标

## 预期指标

面向近期示范项目，设置4项效果性指标和3项技术性指标。每项采用一组目标值，以明确工况下的对照试验、运行记录或独立测试集验收；政策、外部实证与工程分解分别说明目标依据。

<table class="metrics-table">
<colgroup><col style="width:8%"><col style="width:18%"><col style="width:15%"><col style="width:29%"><col style="width:30%"></colgroup>
<thead><tr><th scope="col">层次</th><th scope="col">关键指标</th><th scope="col">目标值</th><th scope="col">验收工况与方法</th><th scope="col">目标依据与可达路径</th></tr></thead>
<tbody>
<tr><th scope="rowgroup" rowspan="4">效果性指标</th><td>通行能力：单车道稳定通行能力</td><td class="metric-target">2600 pcu/(h·车道)</td><td>示范高速公路基本路段；保持车道数、车型、天气及协同车辆比例可比。以2200为参考工况，实测稳定通过量并同时核验安全。</td><td>研发目标。相对2200提升18.2%；政策提出示范通道通行效率提升约20%，协同控制研究提供扩容机制依据。效率目标与容量指标分别验收。 <a href="https://xxgk.mot.gov.cn/jigou/zhghs/202405/t20240501_4138079.html" target="_blank" rel="noopener" title="财建〔2024〕96号：示范通道通行效率提升约20%，应急响应效率提升约30%" aria-label="来源1：财建〔2024〕96号：示范通道通行效率提升约20%，应急响应效率提升约30%">[1]</a> <a href="https://highways.dot.gov/sites/fhwa.dot.gov/files/FHWA-HRT-21-008.pdf#page=112" target="_blank" rel="noopener" title="FHWA-HRT-21-008：协同车辆管理车道仿真与小规模现场试验" aria-label="来源2：FHWA-HRT-21-008：协同车辆管理车道仿真与小规模现场试验">[2]</a></td></tr>
<tr><td>安全：示范路口事故率降幅</td><td class="metric-target">≥10%</td><td>选定高风险信号路口；按交通暴露量校正，采用匹配对照或经验贝叶斯法，使用多年度事故样本。</td><td>外部实证标杆。FHWA在弗吉尼亚样本观察到总事故减少13.3%（90%置信水平）；本目标通过风险诊断与针对性控制验证，按场景评估。 <a href="https://www.fhwa.dot.gov/publications/research/safety/20072/index.cfm" target="_blank" rel="noopener" title="FHWA-HRT-20-072：自适应信号控制安全效果的多地区评估" aria-label="来源3：FHWA-HRT-20-072：自适应信号控制安全效果的多地区评估">[3]</a></td></tr>
<tr><td>韧性：道路事件清除时长降幅</td><td class="metric-target">≥20%</td><td>同类、同等级道路事件及可比处置资源；计时从首次获知事件至最后处置人员离场，以平均时长比较。</td><td>外部实证标杆。Oro Valley采用事件管理与计算机辅助调度后，事件清除时间降低32%；以信息联通、联合派遣及过程跟踪支撑20%目标。 <a href="https://www.itskrs.its.dot.gov/briefings/executive-briefing/next-generation-traffic-incident-management" target="_blank" rel="noopener" title="美国交通部：Oro Valley事件清除时间降低32%的案例" aria-label="来源4：美国交通部：Oro Valley事件清除时间降低32%的案例">[4]</a></td></tr>
<tr><td>服务：联程联运准时履约率</td><td class="metric-target">≥95%</td><td>受理时已确认运力、资源与时窗的客货任务；按原始承诺时限考核，受理后取消、改约与交接失败计入未履约。</td><td>工程分解目标。将全程逾期风险预算控制在5%以内，分配至受理、运输、换乘换装、交付四个关键环节；结合资源预留与异常改接逐环节核验。</td></tr>
</tbody>
<tbody>
<tr><th scope="rowgroup" rowspan="3">技术性指标</th><td>15分钟路网速度预测误差（MAPE）</td><td class="metric-target">≤10%</td><td>示范快速路、5分钟聚合；训练与测试按日期分离。分别核验峰谷时段；零速及低速样本另核绝对误差。</td><td>公开算法基准。DCRNN作者实现的METR-LA基准为6.84%；复用集团模型与交通专业数据开展场景适配，以本地独立测试集验收。 <a href="https://github.com/liyaguang/DCRNN#metric-for-different-horizons-and-datasets" target="_blank" rel="noopener" title="DCRNN作者实现：METR-LA的15分钟速度预测MAPE为6.84%" aria-label="来源5：DCRNN作者实现：METR-LA的15分钟速度预测MAPE为6.84%">[5]</a></td></tr>
<tr><td>跨主体任务重排时延（P95）</td><td class="metric-target">≤10秒</td><td>单次扰动影响不超过1000项在途任务、100个资源节点；从状态更新至可执行方案下发，计入资源确认与约束校验。</td><td>工程时延预算。状态与资源更新1秒、分区求解及热启动7秒、校验下发2秒；先以历史扰动回放压测，再开展在线示范。</td></tr>
<tr><td>交通流在线推演加速比</td><td class="metric-target">≥20倍实时</td><td>3000辆同时在网、1秒步长、无图形渲染；固定硬件与已校准模型，计入交通控制和数据接口开销。</td><td>公开性能参照。SUMO复杂路网示例约8万车辆更新/秒，按3000辆折算约26.7倍实时；20倍目标为在线交互预留开销，须以固定工况实测。 <a href="https://sumo.dlr.de/userdoc/FAQ.html#how_fast_can_sumo_run" target="_blank" rel="noopener" title="SUMO官方性能示例：复杂路网约8万车辆更新/秒" aria-label="来源6：SUMO官方性能示例：复杂路网约8万车辆更新/秒">[6]</a></td></tr>
</tbody>
</table>
