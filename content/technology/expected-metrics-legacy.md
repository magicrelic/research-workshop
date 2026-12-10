# 第四章　预期指标

## 指标总表（旧）

<table>
<thead>
<tr><th scope="col">分类</th><th scope="col">指标</th><th scope="col">现阶段（参考工况）</th><th scope="col">中阶段目标</th><th scope="col">远阶段目标</th></tr>
</thead>
<tbody>
<tr><th scope="rowgroup" rowspan="4">通行能力</th><td>单车道稳定通行能力</td><td>2200 pcu/(h·车道)（120 km/h基准） <a href="https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/other/pjjsdz/202406/W020240607549192973426.pdf#page=34" target="_blank" rel="noopener" title="HJ 1358—2024，表C.3、C.4" aria-label="来源1：HJ 1358—2024，表C.3、C.4">[1]</a></td><td>2600 pcu/(h·车道)</td><td>3000+ pcu/(h·车道)</td></tr>
<tr><td>路口单车道饱和流率</td><td>1900 pcu/(绿灯小时·车道)（理想基准） <a href="https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter3.htm" target="_blank" rel="noopener" title="FHWA交通信号配时手册，饱和流率" aria-label="来源2：FHWA交通信号配时手册，饱和流率">[2]</a></td><td>2400 pcu/(绿灯小时·车道)</td><td>3000 pcu/(绿灯小时·车道)</td></tr>
<tr><td>单个都市圈低空同时在空规模</td><td>百架以下（低密度情景） <a href="https://ntrs.nasa.gov/api/citations/20205010189/downloads/UML%20Paper%20SciTech%202021.pdf#page=2" target="_blank" rel="noopener" title="NASA城市空中交通成熟度情景" aria-label="来源3：NASA城市空中交通成熟度情景">[3]</a></td><td>百架级</td><td>千架级</td></tr>
<tr><td>混合交通流扰动传播增益</td><td>G＞1，扰动逐车放大（不稳定工况） <a href="https://pure.tue.nl/ws/portalfiles/portal/73899058/Ploeg_2011_Design_and_Experimental_Evaluation_of_Cooperative_Adaptive_Cruise_Control.pdf#page=7" target="_blank" rel="noopener" title="Ploeg等：协同自适应巡航设计与实车试验" aria-label="来源4：Ploeg等：协同自适应巡航设计与实车试验">[4]</a></td><td>G≤1，扰动不再放大</td><td>G＜1，扰动持续衰减</td></tr>
</tbody>
<tbody>
<tr><th scope="rowgroup" rowspan="4">运行性能</th><td>高速轮轨运输运营速度</td><td>350 km/h（京津城际参照） <a href="https://ipc.fmprc.gov.cn/hdjc/200807/t20080724_784514.htm" target="_blank" rel="noopener" title="外交部：京津城际列车运行指标" aria-label="来源5：外交部：京津城际列车运行指标">[5]</a></td><td>400 km/h</td><td>450 km/h</td></tr>
<tr><td>高速公路容量状态下平均车头时距</td><td>约1.64秒（按2200折算） <a href="https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/other/pjjsdz/202406/W020240607549192973426.pdf#page=34" target="_blank" rel="noopener" title="HJ 1358—2024，表C.3、C.4" aria-label="来源1：HJ 1358—2024，表C.3、C.4">[1]</a></td><td>约1.38秒</td><td>≤1.2秒</td></tr>
<tr><td>高速铁路最小追踪间隔</td><td>180秒（京津城际参照） <a href="https://ipc.fmprc.gov.cn/hdjc/200807/t20080724_784514.htm" target="_blank" rel="noopener" title="外交部：京津城际列车运行指标" aria-label="来源5：外交部：京津城际列车运行指标">[5]</a></td><td>≤120秒</td><td>≤90秒</td></tr>
<tr><td>城市轨道最小行车间隔</td><td>115秒（深圳地铁1号线参照） <a href="https://www.szmc.net/SMARTC/upload/file/20250627/1750987437011054199.pdf#page=60" target="_blank" rel="noopener" title="深圳地铁2024年年报：1号线115秒行车间隔" aria-label="来源6：深圳地铁2024年年报：1号线115秒行车间隔">[6]</a></td><td>≤90秒</td><td>≤60秒</td></tr>
</tbody>
<tbody>
<tr><th scope="rowgroup" rowspan="4">时空组织</th><td>专用或受控道路车道宽度</td><td>3.75米（高速公路基准） <a href="https://www.mee.gov.cn/ywgz/fgbz/bz/bzwb/other/pjjsdz/202406/W020240607549192973426.pdf#page=34" target="_blank" rel="noopener" title="HJ 1358—2024，表C.3、C.4" aria-label="来源1：HJ 1358—2024，表C.3、C.4">[1]</a></td><td>3.0米</td><td>2.75米</td></tr>
<tr><td>路口通行资源分配粒度（受控交通）</td><td>信号相位级 <a href="https://www.cs.utexas.edu/~aim/papers/AAMAS04-kurt.pdf" target="_blank" rel="noopener" title="Dresner与Stone：基于预约的路口控制" aria-label="来源7：Dresner与Stone：基于预约的路口控制">[7]</a></td><td>车辆通行时隙级</td><td>单车轨迹时空占用单元级</td></tr>
<tr><td>客运跨方式接续额外等待时间（P90）</td><td>10分钟（设定） <a href="https://www.oecd.org/content/dam/oecd/en/publications/reports/2021/10/integrating-public-transport-into-mobility-as-a-service_1ef153c8/94052f32-en.pdf" target="_blank" rel="noopener" title="ITF：公共交通与MaaS一体化" aria-label="来源8：ITF：公共交通与MaaS一体化">[8]</a></td><td>≤3分钟</td><td>≤1分钟</td></tr>
<tr><td>多式联运货物换装时间（P90）</td><td>60分钟（设定） <a href="https://www.etp-logistics.eu/roadmaps-3-2/corridors-hubs-and-synchromodality-2/" target="_blank" rel="noopener" title="ALICE：运输通道、枢纽与同步联运" aria-label="来源9：ALICE：运输通道、枢纽与同步联运">[9]</a></td><td>≤30分钟</td><td>≤15分钟</td></tr>
</tbody>
<tbody>
<tr><th scope="rowgroup" rowspan="3">运营效能</th><td>满载重卡单位货运周转量电耗（载荷25t）</td><td>0.06 kWh/(t·km)（设定） <a href="https://www.oeko.de/fileadmin/oekodoc/Hacker_EVS-38_ELV-LIVE_Real_World_Data.pdf" target="_blank" rel="noopener" title="Öko-Institut：电动重卡真实运行数据分析" aria-label="来源10：Öko-Institut：电动重卡真实运行数据分析">[10]</a></td><td>≤0.04 kWh/(t·km)</td><td>≤0.03 kWh/(t·km)</td></tr>
<tr><td>无人货运装备每日有效运输时间</td><td>10小时（设定） <a href="https://xxgk.mot.gov.cn/jigou/kjs/202509/t20250925_4177256.html" target="_blank" rel="noopener" title="交通运输部等：人工智能+交通运输实施意见" aria-label="来源11：交通运输部等：人工智能+交通运输实施意见">[11]</a></td><td>≥16小时</td><td>≥20小时</td></tr>
<tr><td>单名远程监管人员服务无人货运车辆数</td><td>1辆/人（设定） <a href="https://xxgk.mot.gov.cn/jigou/kjs/202509/t20250925_4177256.html" target="_blank" rel="noopener" title="交通运输部等：人工智能+交通运输实施意见" aria-label="来源11：交通运输部等：人工智能+交通运输实施意见">[11]</a></td><td>≥50辆/人</td><td>≥100辆/人</td></tr>
</tbody>
<tbody>
<tr><th scope="rowgroup" rowspan="4">智能调控</th><td>区域交通状态更新周期（同空间粒度）</td><td>5分钟（设定） <a href="https://xxgk.mot.gov.cn/jigou/kjs/202509/t20250925_4177256.html" target="_blank" rel="noopener" title="交通运输部等：人工智能+交通运输实施意见" aria-label="来源11：交通运输部等：人工智能+交通运输实施意见">[11]</a></td><td>≤10秒</td><td>≤1秒</td></tr>
<tr><td>车辆协同控制端到端时延</td><td>100毫秒（设定） <a href="https://pure.tue.nl/ws/portalfiles/portal/73899058/Ploeg_2011_Design_and_Experimental_Evaluation_of_Cooperative_Adaptive_Cruise_Control.pdf#page=7" target="_blank" rel="noopener" title="Ploeg等：协同自适应巡航设计与实车试验" aria-label="来源4：Ploeg等：协同自适应巡航设计与实车试验">[4]</a></td><td>≤20毫秒</td><td>≤10毫秒</td></tr>
<tr><td>异构运行主体自主协同能力</td><td>单系统、预设协同（设定） <a href="https://www.linuxfoundation.org/press/linux-foundation-launches-the-agent2agent-protocol-project-to-enable-secure-intelligent-communication-between-ai-agents" target="_blank" rel="noopener" title="Linux Foundation：A2A智能体互联协议" aria-label="来源12：Linux Foundation：A2A智能体互联协议">[12]</a></td><td>千级主体，10秒内形成可执行安排</td><td>万级主体，10秒内形成可执行安排</td></tr>
<tr><td>交通系统在线干预推演能力</td><td>万级主体、接近实时推演（设定） <a href="https://arxiv.org/abs/1905.05217" target="_blank" rel="noopener" title="CityFlow城市级多智能体交通仿真" aria-label="来源13：CityFlow城市级多智能体交通仿真">[13]</a></td><td>百万级主体，60秒内推演未来30分钟</td><td>千万级主体，60秒内推演未来1小时</td></tr>
</tbody>
<tbody>
<tr><th scope="rowgroup" rowspan="4">运行保障</th><td>高速公路沥青路面结构设计使用年限</td><td>15年（设计基准） <a href="https://xxgk.mot.gov.cn/jigou/glj/202006/P020230330591480828800.pdf" target="_blank" rel="noopener" title="公路沥青路面设计规范JTG D50—2017" aria-label="来源14：公路沥青路面设计规范JTG D50—2017">[14]</a></td><td>30年</td><td>40年</td></tr>
<tr><td>交通异常事件发现时间</td><td>5分钟（设定） <a href="https://xxgk.mot.gov.cn/jigou/kjs/202509/t20250925_4177256.html" target="_blank" rel="noopener" title="交通运输部等：人工智能+交通运输实施意见" aria-label="来源11：交通运输部等：人工智能+交通运输实施意见">[11]</a></td><td>≤5秒</td><td>≤1秒</td></tr>
<tr><td>通道失效后的替代运输方案生成时间</td><td>30分钟（设定） <a href="https://www.nist.gov/publications/advancing-resilience-across-lifeline-infrastructure-systems-need-consistent-guidance" target="_blank" rel="noopener" title="NIST：生命线基础设施功能恢复" aria-label="来源15：NIST：生命线基础设施功能恢复">[15]</a></td><td>≤1分钟</td><td>≤10秒</td></tr>
<tr><td>具备替代资源时的必要运输功能恢复时间</td><td>2小时（设定） <a href="https://www.nist.gov/publications/advancing-resilience-across-lifeline-infrastructure-systems-need-consistent-guidance" target="_blank" rel="noopener" title="NIST：生命线基础设施功能恢复" aria-label="来源15：NIST：生命线基础设施功能恢复">[15]</a></td><td>≤30分钟</td><td>≤10分钟</td></tr>
</tbody>
</table>
