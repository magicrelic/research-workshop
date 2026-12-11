"""Draw freight, traffic and infrastructure comparisons.

The passenger comparison is maintained directly in images/passenger-service.svg.
"""
from html import escape
from pathlib import Path
from xml.dom.minidom import parseString

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content" / "technology"
PHASES = ("环节自主", "任务自主", "体系自主")


def path(d, stroke, width=2, dash=None, fill="none"):
    pattern = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{pattern}/>'


def circle(x, y, r, fill, stroke="none", width=2):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def box(x, y, w, h, fill, stroke="none", radius=0, width=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def group(name, elements, opacity=1):
    return f'<g data-layer="{name}" opacity="{opacity}">' + "".join(elements) + '</g>'


C, W = "currentColor", "#fafafa"


def line(d, w=2.6):
    return path(d, C, w)


def plate(d):
    return path(d, C, 2.7, fill=W)


# Pictograms use a common 80 × 54 coordinate system and inherit their stage ink.
ICONS = {
    "bus": plate("M4 41V16q0-6 6-6h52l12 11v20Z") + line("M11 18h43v10H11ZM62 17l7 8h-7Z") + circle(18,43,5,C)+circle(60,43,5,C),
    "train": plate("M2 39V22q2-8 12-10h39q6 0 12 6l12 14q4 7-5 7Z") + line("M12 20h39l9 8H12ZM5 46h68") + circle(21,40,3.8,C)+circle(57,40,3.8,C),
    "truck": plate("M3 36V12h44v24Zm47 0V21h13l9 10v7H50Z")+line("M10 18h29m-29 6h29M54 25h7l6 7H54Z")+circle(17,39,5,C)+circle(56,39,5,C),
    "bridge": line("M2 35h76M2 40h76M14 34V10m48 24V10M10 41v11m57-11v11M14 12q23 33 48 0M3 31l11-19m48 0 15 20M24 23v10m12-5v5m14-11v11",3),
    "server": box(9,7,52,42,W,C,3,2.5)+line("M13 20h44m-44 14h44M27 14h23m-23 13h23m-23 14h23")+circle(18,14,2,C)+circle(18,27,2,C)+circle(18,41,2,C),
    "power": plate("M10 51V24l13-6v7l16-9v10h14v25Z")+line("M56 49l8-42 8 42m-19-27h22M57 13h14M55 32h18M3 51h73M17 34h12m-12 7h12"),
    "depot": plate("M2 24L39 7l37 17ZM9 26h58v25H9Z")+line("M18 49V32h39v17m-33-12h24m-24 5h24M3 51h72"),
    "port": line("M4 49h70M13 47V9h6v38M9 10h57l-6-5H16m3 13 18-8m10 1v13m-3 0h6") + plate("M27 33h30v12H27Z") + line("M33 36v6m7-6v6m7-6v6"),
    "radio": line("M40 12v38m-12 0h24M40 20l-11 28m11-28 11 28M30 7q-12 9 0 20m20-20q12 9 0 20M24 2Q3 16 23 33m32-31q19 14 0 31") + circle(40,16,4,C),
    "plane": plate("M4 29l26-6 15-20 7 1-7 21 21-2 8-6 4 1-5 12-28 5-13 16-6-1 6-16-25 2Z"),
    "ferry": plate("M3 34h73L63 46H16Zm11-4V19h48v11ZM23 17V9h26v8Z")+line("M22 23h10m5 0h10m5 0h5M4 50q9-4 18 0t18 0 18 0 16 0"),
    "cargo-ship": plate("M3 33h73L62 45H15Zm6-3V19h18v11Zm21 0V19h17v11Zm20 0V10h14v20Z")+line("M3 50q9-4 18 0t18 0 18 0 16 0M55 15h6"),
    "platform": line("M6 19l10-8h46l10 8ZM15 21v25m47-25v25M6 49h65M23 35h25m-21 0v6m17-6v6"),
    "hub": plate("M3 24L40 6l36 18ZM9 26h61v22H9Z")+line("M19 32h16m-5-4 5 4-5 4m28 5H42m5-4-5 4 5 4M4 51h71"),
}


def icon(kind,x,y,color,scale=1):
    return f'<use href="#{kind}" color="{color}" transform="translate({x-40*scale:g} {y-54*scale:g}) scale({scale:g})"/>'


# All three columns share the same approach lanes, vehicle positions and task order.
PASSENGER_BLUE = "#365f90"
FREIGHT_TEAL = "#087f78"
DECISION_INK = "#273e50"
HUMAN_FILL = "#eef1f3"
HUMAN_EDGE = "#c4cdd3"
HUMAN_TEXT = "#607383"


def diagram_text(x, y, value, size=17, color=DECISION_INK, weight=550, anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}">{escape(value)}</text>')


def pointer(points, color, tip, angle=0, dashed=False):
    x, y = tip
    return (path(points, color, 2.4, "7 5" if dashed else None)
            + f'<path d="M-8 -5L2 0l-10 5Z" fill="{color}" '
              f'transform="translate({x} {y}) rotate({angle})"/>')


def task_stack(x, heading, labels, color, layer, stage, local=1):
    elements = [diagram_text(x+65, 157, heading, 19, DECISION_INK, 690)]
    if stage > 1:
        elements.append(box(x-6, 170, 142, 125, "#f4f9f8" if color == FREIGHT_TEAL else "#f3f6fa", color, 9, 1.7))
    for i, label in enumerate(labels):
        y = 177 + 40*i
        active = stage > 1 or i == local
        if i < 2:
            elements.append(pointer(f"M{x+65} {y+32}v6", color if stage > 1 else "#98a7b0",
                                    (x+65, y+38), 90))
        elements += [box(x, y, 130, 32, color if active else HUMAN_FILL,
                         color if active else HUMAN_EDGE, 5, 1.2),
                     diagram_text(x+65, y+22, label, 17, "white" if active else HUMAN_TEXT, 620)]
    return group(layer, elements)


def intersection_defs():
    road = (path("M94 445L135 397L246 491L357 397L398 445L294 532L398 619L357 667L246 573L135 667L94 619L198 532Z",
                 "#cbd6df", 1.4, fill="#e5ecf1")
            + path("M120 426L211 503M280 562L373 641M372 426L280 503M211 562L119 641",
                   "#bbc8d1", 1.3, "7 7"))
    bus = (box(-19,-9,38,18,PASSENGER_BLUE,radius=3)
           + box(7,-6,8,12,"#e8f0f6",radius=1)
           + box(-11,-5,11,10,"#c0d4e5",radius=1))
    truck = (box(-20,-10,40,20,FREIGHT_TEAL,radius=3)
             + box(-16,-7,23,14,"white",radius=1)
             + box(10,-7,6,14,"#e1f1ee",radius=1))
    return (f'<defs><g id="junction">{road}</g><g id="bus-plan">{bus}</g>'
            f'<g id="truck-plan">{truck}</g></defs>')


def vehicle(symbol, x, y, angle=0):
    return f'<use href="#{symbol}" transform="translate({x} {y}) rotate({angle})"/>'


def light(x, y, green):
    items = [box(x-7,y-17,14,34,"#405463",radius=3)]
    for i, fill in enumerate(("#d46b6c" if not green else "#6d818d", "#71838e",
                              "#59ae93" if green else "#6d818d")):
        items.append(circle(x,y-10+10*i,4,fill))
    return "".join(items)


def traffic_stack(x, heading, need, labels, color, stage):
    items = [diagram_text(x+92,148,heading,20,DECISION_INK,700),
             diagram_text(x+92,175,need,16,color,450),
             box(x,189,184,123,"#eef4f9" if color==PASSENGER_BLUE else "#eaf6f3",
                 color,8,1.5) if stage>1 else box(x,189,184,123,"white","#e1e6ea",8,1)]
    for i,label in enumerate(labels):
        y=197+39*i;active=stage>1 or i==1
        if i<2:
            items.append(pointer(f"M{x+92} {y+29}v8",color if stage>1 else "#9eabb5",(x+92,y+37),90))
        items += [box(x+17,y,150,28,color if active else HUMAN_FILL,
                      color if active else HUMAN_EDGE,3,1),
                  diagram_text(x+92,y+20,label,16,"white" if active else HUMAN_TEXT,650 if active else 450)]
    if stage>1:
        # Each transport service closes its own task loop.
        left=color==PASSENGER_BLUE
        edge=x+8 if left else x+176
        tip=x+17 if left else x+167
        items.append(pointer(f"M{tip} 289H{edge}V211H{tip}",color,(tip,211),0 if left else 180,True))
    return "".join(items)


def control_box(stage):
    if stage==3:
        return (diagram_text(246,201,"通行协商",16,FREIGHT_TEAL,650)
                + pointer("M207 213H283",FREIGHT_TEAL,(283,213))
                + pointer("M283 213H207",FREIGHT_TEAL,(207,213),180)
                + diagram_text(246,369,"共同确定通行安排",19,FREIGHT_TEAL,700))
    color=PASSENGER_BLUE if stage==2 else HUMAN_TEXT
    items=[box(153,343,185,40,"#e8f0f9" if stage==2 else HUMAN_FILL,color,6,1.4),
           diagram_text(245.5,370,"自主交通运行调控" if stage==2 else "路网级信号协调控制",17,color,650),
           pointer("M246 384V482",color,(246,482),90)]
    if stage==2:
        for x,c in [(186,PASSENGER_BLUE),(305,FREIGHT_TEAL)]:
            items += [pointer(f"M{x} 314V340",c,(x,340),90),
                      pointer(f"M{x} 340V314",c,(x,314),-90)]
        items.append(diagram_text(245.5,333,"需求与引导",14,HUMAN_TEXT,450))
    return "".join(items)


def crossing(stage):
    items=['<use href="#junction"/>',
           pointer("M114 313V391",PASSENGER_BLUE,(114,391),90),
           pointer("M377 313V391",FREIGHT_TEAL,(377,391),90),
           diagram_text(89,359,"载运",14,PASSENGER_BLUE,450),
           diagram_text(402,359,"载运",14,FREIGHT_TEAL,450)]
    if stage<3:
        items += [light(170,525,stage==1),light(321,525,stage==2)]
        if stage==1:
            items += [pointer("M190 505L208 520",PASSENGER_BLUE,(208,520),40),
                      vehicle("bus-plan",162,482,40),vehicle("bus-plan",326,620,40),
                      vehicle("truck-plan",326,445,140),vehicle("truck-plan",290,477,140)]
        else:
            items += [pointer("M291 480L275 494",FREIGHT_TEAL,(275,494),140),
                      vehicle("bus-plan",146,468,40),vehicle("bus-plan",184,500,40),
                      vehicle("truck-plan",310,460,140),vehicle("truck-plan",145,598,140)]
    else:
        items += [pointer("M188 501L302 598",PASSENGER_BLUE,(302,598),40,True),
                  pointer("M318 477L172 601",FREIGHT_TEAL,(172,601),140,True),
                  vehicle("bus-plan",162,482,40),vehicle("bus-plan",326,620,40),
                  vehicle("truck-plan",310,456,140),vehicle("truck-plan",146,598,140)]
        for x,n,c in [(187,"1",PASSENGER_BLUE),(303,"2",FREIGHT_TEAL)]:
            items += [circle(x,483,10,"white",c,1.1),diagram_text(x,488,n,14,c,500)]
    return group("road-operation",items)


def detail(x,y,w,h,ix,iy,n,title,description,conditions, *, scene="traffic-intersection"):
    # Target the illustrated object itself. The information mark stays distinct from
    # the two numbers that indicate the negotiated crossing order in the third column.
    return (f'<g data-tech-id="{scene}-{n}" data-tech-code="{n}" data-tech-category="近期研发对象" '
            f'data-tech-conditions="{conditions}" role="button" tabindex="0" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title><desc>{escape(description)}</desc>'
            + box(x,y,w,h,"transparent") + circle(ix,iy,7.8,"white","#657b8c",1.2)
            + diagram_text(ix,iy+4.5,"i",13,"#536979",680)+'</g>')


def write_comparison(stem, title, desc, subtitles, defs, draw_column, extra_height=0, inks=(PASSENGER_BLUE,FREIGHT_TEAL)):
    headings = [diagram_text(i*480+240,43,stage,30,DECISION_INK,730)
                + diagram_text(i*480+240,73,subtitles[i],18,HUMAN_TEXT) for i,stage in enumerate(PHASES)]
    for x, label, color in [(480,"自主范围扩大",PASSENGER_BLUE),(960,"运行机制改变",FREIGHT_TEAL)]:
        headings += [diagram_text(x,32,label,17,color,660),
                     pointer(f"M{x-80} 48h160","#8899a5",(x+80,48))]
    elements = [box(0,0,1440,646+extra_height,"white"),*headings,
                box(16,93,1408,32,"#eff3f5",radius=5),
                diagram_text(720,115,"公共规则与安全约束",17,"#516675",620)]
    for stage in (1,2,3):
        column = draw_column(stage)
        elements.append(f'<g data-stage="{stage}" transform="translate({480*(stage-1)} 0)">'
                        + ''.join(column) + '</g>')
    for x in (480,960):
        elements.append(path(f"M{x} 144v{448+extra_height}","#d2dbe0",1.3,"4 7"))
    legend = [path("M16 607h1408","#d6dee3",1),
              *[box(410+i*18,623,14,14,color,radius=2) for i,color in enumerate(inks)],
              diagram_text(416+len(inks)*18,636,"自主决策与执行",16,HUMAN_TEXT,540,"start"),
              box(816,623,14,14,HUMAN_FILL,HUMAN_EDGE,2,1.2),
              diagram_text(840,636,"人工组织与决策",16,HUMAN_TEXT,540,"start")]
    if extra_height:
        elements.append(f'<g transform="translate(0 {extra_height})">'+''.join(legend)+'</g>')
    else:
        elements.extend(legend)
    height = 646+extra_height
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{height}" viewBox="0 0 1440 {height}" '
           f'role="img" aria-label="{title}"><title>{title}</title><desc>{desc}</desc>{defs}'
           '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">'+''.join(elements)+'</g></svg>')
    (CONTENT/"images"/f"{stem}.svg").write_text(
        parseString(svg).documentElement.toprettyxml(indent="  "), encoding="utf-8")


def traffic_column(stage):
    column=[traffic_stack(22,"客运主体","按时到达",("行程组织","接驳与载运","到达核验"),PASSENGER_BLUE,stage),
            traffic_stack(285,"货运主体","按时交付",("运输组织","装卸与载运","交付核验"),FREIGHT_TEAL,stage),
            crossing(stage),control_box(stage)]
    if stage==2:
        column += [
            detail(39,236,150,28,199,244,1,"车辆协同控制器","接收授权通行时窗，为本车生成可执行的速度和起步指令，反馈实际运行状态。","物理 信息 组织"),
            detail(153,343,185,40,346,344,2,"交通干预推演引擎","利用客货车流的到达状态，推演不同信号方案对排队和通行的影响，支撑路口自主调控。","信息 组织"),
            detail(160,506,20,38,151,535,3,"独立运行时安全控制器","校验冲突方向的放行状态及安全清空条件，执行互锁后切换信号。","物理 信息 规则")]
    caption=("路网信号协调放行","面向运输任务的协调放行","协商时序，无信号灯通行")[stage-1]
    column.append(diagram_text(246,678,caption,19,FREIGHT_TEAL if stage==3 else PASSENGER_BLUE if stage==2 else HUMAN_TEXT,650))
    return "".join(column)


def draw_traffic():
    title="交通组织的三个自主阶段"
    desc=("同一交叉口的客运、货运主体分别从局部载运自主演进到完整任务自主履约。"
          "前两个阶段通过路网信号协调放行及面向运输任务的自主调控组织通行。"
          "体系自主阶段，客货主体在公共规则与安全约束下协商时序，共同确定通行安排。"
          "无信号灯通行为具备安全协同条件的限定运行域示意。")
    items=[box(0,0,1536,740,"white"),box(18,102,1500,28,"#eff3f5",radius=4),
           diagram_text(768,122,"公共规则与安全约束",16,"#7b8a96",450)]
    for i,phase in enumerate(PHASES):
        x=246+512*i
        items += [diagram_text(x,49,phase,34,DECISION_INK,730),
                  diagram_text(x,88,("交通作业自主执行","交通任务自主履约","交通秩序自主形成")[i],20,"#7a8994",450),
                  f'<g data-stage="{i+1}" transform="translate({512*i} 0)">'+traffic_column(i+1)+'</g>']
    for x,label,c in [(501,"自主范围扩大",PASSENGER_BLUE),(1013,"组织机制改变",FREIGHT_TEAL)]:
        items += [diagram_text(x,39,label,18,c,650),
                  pointer(f"M{x-90} 55H{x+90}","#8999a5",(x+90,55)),
                  path(f"M{x} 147V677","#cdd7df",1.2,"4 6")]
    items += [path("M18 697H1518","#cbd5dc",1),
              box(34,708,14,14,PASSENGER_BLUE,radius=2),box(55,708,14,14,FREIGHT_TEAL,radius=2),
              diagram_text(81,720,"自主决策与执行",15,"#7b8a96",450,"start"),
              box(247,708,15,14,HUMAN_FILL,HUMAN_EDGE,2,1),
              diagram_text(273,720,"人工组织或既有控制",15,"#7b8a96",450,"start"),
              diagram_text(1518,720,"无信号灯通行：具备安全协同条件的限定运行域示意",14,"#7b8a96",450,"end")]
    svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="740" viewBox="0 0 1536 740" '
         f'role="img" aria-label="{title}" font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">'
         f'<title>{title}</title><desc>{desc}</desc>'+intersection_defs()+"".join(items)+'</svg>')
    (CONTENT/"images/traffic-intersection.svg").write_text(parseString(svg).documentElement.toprettyxml(indent="  "),encoding="utf-8")


def pictograms(*kinds):
    return '<defs>' + ''.join(f'<g id="{k}">{ICONS[k]}</g>' for k in kinds) + '</defs>'


def route(d, color, stage):
    return path(d,HUMAN_EDGE if stage==1 else color,3.2,"5 6" if stage==1 else None)


def assignment(stage, labels):
    # Above the same two routes, the first two stages allocate through a dispatcher.
    # In the third, both parties commit directly and execute on their own routes.
    if stage==3:
        return group("direct-agreement",[
            diagram_text(240,207,labels[2],16,FREIGHT_TEAL,680),
            pointer("M188 228H292",FREIGHT_TEAL,(292,228)),
            pointer("M292 228H188",FREIGHT_TEAL,(188,228),180),
            pointer("M113 296v124",PASSENGER_BLUE,(113,420),90),
            pointer("M367 296v124",FREIGHT_TEAL,(367,420),90)])
    color = HUMAN_TEXT if stage==1 else PASSENGER_BLUE
    # Two incoming requests and a forked allocation make the decision point visible.
    items = [pointer("M113 296v39h19",color,(132,335)),
             pointer("M367 296v39h-19",color,(348,335),180),
             box(135,315,210,41,HUMAN_FILL if stage==1 else "#e7eff8",color,6,1.8),
             diagram_text(240,342,labels[stage-1],18,color,660),
             path("M240 356v18",color,2.5),circle(240,374,3,color),
             pointer("M240 374H113v46",color,(113,420),90),
             pointer("M240 374H367v46",color,(367,420),90)]
    return group("dispatch",items)


def node(x,y,color,r=5):
    return circle(x,y,r,"white",color,2)


def infra_map(stage):
    blue,teal=PASSENGER_BLUE,FREIGHT_TEAL
    # The upper row contains independently operated resources; the lower row their services.
    items=[route("M57 470v24h109v-24M113 494v51",blue,stage),
           route("M282 470v24h152v-24m-66 24v-24m0 24v51",teal,stage)]
    for x,kind,label,color in [(57,"bridge","交通空间",blue),(166,"depot","场站设施",blue),
                                (282,"radio","通信",teal),(368,"server","算力",teal),(434,"power","能源",teal)]:
        items += [icon(kind,x,452,color,.60),diagram_text(x,472,label,15,color,630)]
    if stage==2:
        items += [path("M166 494H282","#a7b6c1",2,"4 5"),
                  diagram_text(222,484,"协议接口",14,HUMAN_TEXT)]
    if stage==3:
        items += [path("M166 494H282",teal,2.8),
                  diagram_text(222,484,"容量互认",14,DECISION_INK,630),
                  path("M113 494Q180 508 356 552",blue,2.8),
                  path("M368 494Q296 511 125 552",teal,2.8)]
    for x,label,color in [(113,"客货运输",blue),(368,"交通运行",teal)]:
        items += [node(x,550,color),diagram_text(x,582,label,18,DECISION_INK,665)]
    return items


def draw_service(stem, title, desc, subtitles, tracks, decisions, geography, icons, captions, details):
    def column(stage):
        items = [task_stack(x,heading,steps,color,layer,stage,local)
                 for (heading,steps,local),x,color,layer in zip(tracks,(48,302),
                     (PASSENGER_BLUE,FREIGHT_TEAL),("first-task","second-task"))]
        items += [assignment(stage,decisions),group("service-operation",geography(stage))]
        if stage==2:
            for n,(target,name,description,conditions) in enumerate(details,1):
                items.append(detail(*target,n,name,description,conditions,scene=stem))
        items.append(diagram_text(240,661,captions[stage-1],19,FREIGHT_TEAL if stage==3 else HUMAN_TEXT,650))
        return items
    write_comparison(stem,title,desc,subtitles,pictograms(*icons),column,extra_height=72)


MODE_COLORS = (PASSENGER_BLUE,"#39778c",FREIGHT_TEAL,"#66548b")
MODE_X = (62,180,300,418)


def modal_column(stage, *, freight):
    colors = MODE_COLORS
    if freight:
        actors = ("公路承运人","铁路承运人","水运承运人","航空承运人")
        operations = ("运力安排","载货运输","交接核验")
        demand,contractor = "货主","各段承运人" if stage==1 else "全程承运人或联运经营人"
        scheduler = ("人工协调分段运输","按既有承运协议排程")
        agreement = ("运力互认","节点选择","作业时窗")
        endpoints = ("仓储节点","换装枢纽","集散节点")
        owner = "仓储与场站运营方"
        symbols = ("truck","train","cargo-ship","plane")
        resources = ("depot","port","depot")
        caption = ("分段运输，人工衔接","按既有承运链组织全程交付","按交付目标跨方式重组承运链")
    else:
        actors = ("道路客运方","轨道客运方","水路客运方","航空客运方")
        operations = ("行程安排","旅客载运","到达核验")
        demand,contractor = "旅客","分段选择运输服务" if stage==1 else "联程服务方承诺全程到达"
        scheduler = ("各方式人工排班","按既有联程协议调度")
        agreement = ("班次衔接","运力互认","接续责任")
        endpoints = ("接驳站点","综合枢纽","换乘站点")
        owner = "客运枢纽与站点运营方"
        symbols = ("bus","train","ferry","plane")
        resources = ("platform","hub","platform")
        caption = ("分方式供给，旅客自行衔接","按既有合作关系组织完整行程","多方式共同承诺全程到达")

    if freight:
        items = [diagram_text(54,157,demand,19,DECISION_INK,680),
                 pointer("M82 151h27",HUMAN_TEXT,(109,151)),
                 diagram_text(230,157,contractor,18,DECISION_INK,630),
                 pointer("M350 151h27",HUMAN_TEXT,(377,151)),
                 diagram_text(422,157,"收货方",19,DECISION_INK,680)]
    else:
        items = [diagram_text(128,157,demand,20,DECISION_INK,700,"end"),
                 pointer("M139 151h34",HUMAN_TEXT,(173,151)),
                 diagram_text(186,157,contractor,18,DECISION_INK,630,"start")]
    for x,color,actor in zip(MODE_X,colors,actors):
        items.append(diagram_text(x,197,actor,17,color,680))
        if stage>1:
            items.append(box(x-51,204,102,99,"#f7f9fa",color,6,1.3))
        for i,op in enumerate(operations):
            y=210+i*31
            active=stage>1 or i==1
            items += [box(x-45,y,90,25,color if active else HUMAN_FILL,color if active else HUMAN_EDGE,4,1),
                      diagram_text(x,y+18,op,15,"white" if active else HUMAN_TEXT,610)]
    if stage<3:
        color = HUMAN_TEXT if stage==1 else PASSENGER_BLUE
        control = [path("M62 318H418",color,1.8),pointer("M240 318v12",color,(240,330),90),
                   box(133,332,214,35,HUMAN_FILL if stage==1 else "#e7eff8",color,5,1.5),
                   diagram_text(240,356,scheduler[stage-1],18,color,660),
                   path("M240 368v17M62 385H418",color,2)]
        for x in MODE_X:
            control += [path(f"M{x} 304v14",color,1.8),pointer(f"M{x} 385v36",color,(x,421),90)]
        items.append(group("dispatch",control))
    else:
        direct = []
        for x,color in zip(MODE_X,colors):
            direct += [pointer(f"M{x} 304v117",color,(x,421),90),node(x,326,color,3.7)]
        for a,b,label in zip(MODE_X,MODE_X[1:],agreement):
            direct += [pointer(f"M{a+9} 326H{b-9}",FREIGHT_TEAL,(b-9,326)),
                       pointer(f"M{b-9} 326H{a+9}",FREIGHT_TEAL,(a+9,326),180),
                       diagram_text((a+b)//2,355,label,16,FREIGHT_TEAL,650)]
        # Only the subject-to-subject links and direct execution paths occupy the former dispatch layer.
        items.append(group("direct-agreement",direct))

    sites=(94,240,386)
    service=[]
    for x,color,kind in zip(MODE_X,colors,symbols):
        service += [icon(kind,x,462,color,.67),node(x,468,color)]
    # Known transfer interfaces are available to individual end-to-end tasks in the middle column.
    # Negotiated links make additional nodes available when the actors may revise the service together.
    fixed=((0,0),(1,0),(1,1),(2,1),(3,2))
    for mode,site in fixed:
        x,end=MODE_X[mode],sites[site]
        service.append(route(f"M{x} 474Q{x} 490 {end} 532",colors[mode],stage))
    if stage==3:
        for mode,site in ((0,1),(2,2),(3,1)):
            x,end=MODE_X[mode],sites[site]
            service.append(path(f"M{x} 474Q{x} 497 {end} 532",colors[mode],2.6))
    for x,label,kind in zip(sites,endpoints,resources):
        service += [node(x,536,DECISION_INK),icon(kind,x,572,"#596f7c",.62),
                    diagram_text(x,591,label,16,DECISION_INK,620)]
    service += [path("M62 604v4h356v-4","#b8c4ca",1.4),diagram_text(240,629,owner,17,HUMAN_TEXT,650)]
    items += [group("service-operation",service),diagram_text(240,664,caption[stage-1],19,FREIGHT_TEAL if stage==3 else HUMAN_TEXT,650)]
    if stage==2:
        if freight:
            points=[((32,131,49,32,80,140),"生产物流履约智能体","将货主的货量、交付时限及作业要求转化为全程运输委托，并核验交付结果。","信息 组织"),
                    ((133,332,214,35,346,334),"运输与场站联合排程系统","在既有承运链内匹配各方式运力、仓储和换装窗口，随在途进度更新每份委托的排程。","信息 组织"),
                    ((213,535,60,42,267,545),"协同换装装置与交接核验终端","核对货物和运单，记录跨方式移载、锁固及实物交接状态。","信息 组织")]
        else:
            points=[((78,131,59,32,136,139),"个体出行服务智能体","将旅客的起讫地点、到达时限、换乘偏好和服务需求转为可核验的全程委托。","信息 规则"),
                    ((133,332,214,35,346,334),"客运网络动态重构引擎","在既定合作范围内为已受理行程落实班次、座位与接续时窗，并根据实际到发调整后续安排。","物理 信息 组织"),
                    ((213,535,60,42,267,545),"人车站接续联锁装置","核验旅客、载具和站点的到位状态及设备联锁条件，确认实际乘降和接续结果。","信息 组织 规则")]
        for n,(target,title,desc,conditions) in enumerate(points,1):
            items.append(detail(*target,n,title,desc,conditions,scene="freight-service" if freight else "passenger-service"))
    return items


def draw_freight():
    write_comparison("freight-service","货物运输的三个自主阶段",
                     "货主委托交付目标，联运经营人组织全程运输。公路、铁路、水运、航空等承运人和物流节点运营方从分段作业，"
                     "到在既有承运链内履约，再到跨企业协商运输方式、运力、交接节点和时窗，按实际容量共同组织交付。",
                     ("分段运输","全过程自主履约","开放货运网络"),
                     pictograms("truck","train","cargo-ship","plane","depot","port"),
                     lambda stage: modal_column(stage,freight=True),extra_height=72,inks=MODE_COLORS)


def draw_infrastructure():
    draw_service(
        "infrastructure-supply","交通设施与资源保障的三个自主阶段",
        "交通设施与信息、能源资源从分系统配置，到各自按任务承诺容量并核验供给，再到运营主体依据运输需求和实时容量直接协商跨网供给。",
        ("分系统保障","任务驱动保障","跨网自主供给"),
        (("交通设施运营方",("容量评估","设施运维","可用状态核验"),1),
         ("信息与能源运营方",("资源安排","资源供给","供给质量核验"),1)),
        ("各专业人工配置资源","设施与资源调度","供给协商"),infra_map,("bridge","depot","radio","server","power"),
        ("单项监测与作业，资源分别配置","各网按任务预留容量、核验供给","按运输需求跨网调配可用容量"),
        [((32,415,55,46,82,426),"自感知可更换设施构件","以嵌入式感知获取构件状态，通过模块化接口支持检测、更换和可用能力核验。","物理 信息"),
         ((302,177,130,32,431,178),"算网能保障智能体","根据运输及运行任务的时延、计算负荷和能量需求，预留通信、算力与能源容量，核验实际供给。","物理 信息 组织"),
         ((48,217,130,32,177,218),"自主巡检维护机器人","开展设施状态巡检与授权范围内的维护作业，复检并反馈设施可用状态。","物理 信息 组织")])


if __name__ == "__main__":
    draw_freight()
    draw_traffic()
    draw_infrastructure()
