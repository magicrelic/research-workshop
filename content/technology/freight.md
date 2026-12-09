# 全过程低成本高时效无人货运

货物自主交接、补能提前预约、中断后跨方式接运，运输网络随交付需求、生产计划与能源条件共同调整。

<section class="scenario-table" aria-labelledby="scenario-capabilities">
<h2 id="scenario-capabilities">无人货运的发展层次</h2>
<table>
<colgroup><col><col><col></colgroup>
<thead><tr>
<th scope="col">发展层次</th>
<th scope="col">主要特征</th>
<th scope="col">实现的变化</th>
</tr></thead>
<tbody>
<tr><th scope="row">L1：运输工具无人化</th>
<td data-label="主要特征">无人重卡、无人配送车、无人船、货运无人机</td>
<td data-label="实现的变化">单一运输工具自主运行</td>
</tr>
<tr><th scope="row">L2：运输节点无人化</th>
<td data-label="主要特征">自动装卸、自动分拣、自动仓储、自动补能</td>
<td data-label="实现的变化">港口、场站、物流园区自主作业</td>
</tr>
<tr><th scope="row">L3：运输链条无人化</th>
<td data-label="主要特征">干线运输、支线运输、末端配送自主衔接</td>
<td data-label="实现的变化">从发货端到收货端的全过程自动化</td>
</tr>
<tr><th scope="row">L4：运输网络自主协同</th>
<td data-label="主要特征">跨区域、跨方式、跨企业运力动态组织</td>
<td data-label="实现的变化">从局部效率最优走向全网效率最优</td>
</tr>
<tr><th scope="row">L5：交通、能源与产业系统协同</th>
<td data-label="主要特征">货运网络与能源网络、生产网络、供应链联动</td>
<td data-label="实现的变化">全社会资源高效配置与韧性保障</td>
</tr>
</tbody>
</table>
</section>

[![全过程无人货运，P04标注异构装备与作业接续，P05标注生产交付变化下的运输能源优化，P06标注受阻货流与运力重构](figures/scene02_freight_autonomous.svg)](figures/scene02_freight_autonomous.svg)

## 场景运行

一批货物由工厂发出，经区域物流枢纽转运至无人重卡或铁路干线，进入城市配送节点后由无人配送车辆、无人机或其他适宜装备完成末端交付。货物在不同装备之间的交接共同构成完整运输过程。系统根据货物属性、交付承诺、装备实际能力、节点占用、通道状态及补能条件，持续重构运输任务。自动驾驶解除部分驾驶员与车辆的传统绑定，但装备运行设计域、远程支持、维修和补能仍然形成实际能力约束。

装备与节点具备自主作业能力后，系统进一步协调跨区域、跨方式和跨企业的运输任务。生产计划变化触发发运批次、交接时窗与库存安排更新，电网负荷、能源价格和补能服务影响车队排程，实际交付与能耗反馈到下一轮组织。评价覆盖全程成本、等待与空驶、准时交付及中断后的服务保持能力。

干线通道发生中断时，运输任务可在具备转运条件和备用运力的情况下切换至铁路或其他道路。充电站A预计排队40分钟，B站需要额外绕行15分钟但可预约。方案不能仅比较电价或最短路径，而应比较运输任务在交接、补能和通道约束下的总成本、实际到达时间与交付可靠性。城市配送末端根据载重、配送范围、航路和交付条件选择地面或低空运力。

## 关键技术问题

- [P04 异构无人装备的运输能力与作业接续计算](questions-freight.html#P04)
- [P05 运输—能源网络耦合下的运力配置与运行优化](questions-freight.html#P05)
- [P06 运输网络受阻下的货流再分配与运力重构](questions-freight.html#P06)
