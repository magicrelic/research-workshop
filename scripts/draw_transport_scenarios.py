"""Draw each scene as a single comparison of its three operating mechanisms."""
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
    road = (path("M48 444H205V380H275V444H432V508H275V558H205V508H48Z",
                 "none", fill="#e7edf1")
            + path("M48 444H205V380 M275 380V444H432 M432 508H275V558 M205 558V508H48",
                   "#bdcbd3", 1.6)
            + path("M55 476h144m82 0h144M240 384v54m0 76v38", "#b4c0ca", 1.6, "8 7"))
    # Top views have different silhouettes as well as different colors.
    bus = (box(-20,-9,40,18,PASSENGER_BLUE,"white",5,1.2)
           + box(9,-6,7,12,"#dce7f1",radius=2)
           + box(-12,-5,15,10,"#b9ccde",radius=2)
           + path("M-12 -9h7m-7 18h7m15-18h5m-5 18h5","#213d5b",1.5))
    truck = (box(-20,-9,27,18,FREIGHT_TEAL,"white",2.3,1.2)
             + box(8,-8,13,16,FREIGHT_TEAL,"white",3,1.2)
             + box(14,-5,4,10,"#d9ede9",radius=1)
             + path("M-15 -5H2m-17 5H2m-17 5H2","#8bc1bb",1.3))
    return (f'<defs><g id="junction">{road}</g><g id="bus-plan">{bus}</g>'
            f'<g id="truck-plan">{truck}</g></defs>')


def vehicle(symbol, x, y, angle=0, opacity=1):
    return f'<use href="#{symbol}" transform="translate({x} {y}) rotate({angle})" opacity="{opacity}"/>'


def light(x, y, green):
    items = [box(x-8,y-19,16,38,"#344b5a","white",4,1.3)]
    for i, fill in enumerate(("#dc766a" if not green else "#64747d", "#667780",
                              "#74c7a5" if green else "#64747d")):
        items.append(circle(x,y-11+11*i,4.1,fill))
    return "".join(items)


def control_box(stage):
    if stage == 3:
        a, b, y = 184, 296, 232
        return (diagram_text(240,216,"通行协商",18,FREIGHT_TEAL,670)
                + pointer(f"M{a+3} {y}H{b}", FREIGHT_TEAL,(b,y))
                + pointer(f"M{b-3} {y}H{a}", FREIGHT_TEAL,(a,y),180))
    automatic = stage == 2
    color = PASSENGER_BLUE if automatic else HUMAN_TEXT
    label = "自主交通运行调控" if automatic else "人工管理与局部信控"
    x, y = 128, 320
    if automatic:
        icon = (box(x+14,y+9,21,19,"white",color,3,1.6)
                + path(f"M{x+11} {y+14}h4m-4 8h4m19-8h5m-5 8h5m-20-16v4m10-4v4m-10 18v5m10-5v5",color,1.4)
                + path(f"M{x+19} {y+19}l4 4 7-8",color,1.8))
    else:
        icon = (circle(x+24,y+13,4.1,"none",color,1.6)
                + path(f"M{x+15} {y+29}v-3q0-7 9-7t9 7v3Z",color,1.6))
    lead = pointer("M240 359v12H190v30",color,(190,401),90)
    return (box(x,y,224,39,"#e8f0f9" if automatic else HUMAN_FILL,color,6,1.5)
            + icon + diagram_text(255,346,label,18,color,650) + lead)


def crossing(stage):
    a = ['<use href="#junction"/>',
         pointer("M48 233H20V492H57",PASSENGER_BLUE,(57,492)),
         pointer("M432 233h28v306H282",FREIGHT_TEAL,(282,539),180)]
    if stage < 3:
        a += [light(190,424,True),light(297,515,False),
              path("M193 478v26m51 12h27","white",3),
              pointer("M151 492h30",PASSENGER_BLUE,(181,492))]
    else:
        a += [pointer("M148 492h179",PASSENGER_BLUE,(327,492),0,True),
              pointer("M258 517v-87",FREIGHT_TEAL,(258,430),-90,True)]
        for x,y,n,c in [(183,473,"1",PASSENGER_BLUE),(283,510,"2",FREIGHT_TEAL)]:
            a += [circle(x,y,9.5,"white",c,1.5),diagram_text(x,y+4.8,n,14,c,700)]
    a += [vehicle("bus-plan",122,492),vehicle("bus-plan",359,492,opacity=.78),
          vehicle("truck-plan",258,538,-90),vehicle("truck-plan",258,406,-90,.78)]
    return group("road-operation",a)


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
    column = [task_stack(48,"客运主体",("行程安排","载客运输","到达确认"),PASSENGER_BLUE,"passenger-task",stage),
              task_stack(302,"货运主体",("运力安排","货物运输","交付确认"),FREIGHT_TEAL,"freight-task",stage),
              control_box(stage),crossing(stage)]
    if stage == 2:
        column += [
            detail(48,217,130,32,170,220,1,"车辆协同控制器","接收授权通行时窗，为本车生成可执行的速度和起步指令，反馈实际运行状态。","物理 信息 组织"),
            detail(128,320,224,39,352,320,2,"交通干预推演引擎","利用客货车流的到达状态，推演不同信号方案对排队和通行的影响，支撑路口自主调控。","信息 组织"),
            detail(165,397,43,47,174,405,3,"独立运行时安全控制器","校验冲突方向的放行状态及安全清空条件，执行互锁后切换信号。","物理 信息 规则")]
    caption = "信号控制通行" if stage < 3 else "协商时序 · 无信号协同通行"
    column.append(diagram_text(240,589,caption,19,FREIGHT_TEAL if stage==3 else HUMAN_TEXT,640))
    return column


def draw_traffic():
    title = "交通组织的三个自主阶段"
    desc = ("同一路口的蓝色客运车辆从西向东行驶，青绿色货运车辆从南向北行驶。"
            "环节自主时只有载运环节自主执行。任务自主时客货分别履约，独立的交通调控系统用信号安排通行。"
            "体系自主时，客货主体在公共规则和安全约束下协商通行时序。图中示例为客车先行、货车随后。")
    write_comparison("traffic-intersection", title, desc, ("交通作业自主执行", "交通任务自主履约", "交通秩序自主形成"), intersection_defs(), traffic_column)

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


PASSENGER_PHASE_INK = ("#386ba8", "#008774", "#7951aa")
PASSENGER_PHASE_TINT = ("#e6effa", "#d6efe7", "#eadef5")
PASSENGER_NEUTRAL = "#596e7c"
PASSENGER_ROUTES = {
    "west-north": "M57 300Q112 300 153 425",
    "west-south": "M57 594Q112 594 153 425",
    "east-north": "M447 425Q488 300 543 300",
    "east-south": "M447 425Q488 594 543 594",
    "road": "M153 425H447",
    "rail": "M153 425Q188 510 247 510H310Q413 510 447 425",
    "water": "M153 425Q165 659 247 659H310Q435 659 447 425",
    "air": "M153 425Q165 269 247 269H310Q435 269 447 425",
    "low-air": "M153 425Q212 349 333 349H377Q424 349 447 425",
    "capsule": "M153 425Q202 582 333 582H377Q424 582 447 425",
}


def passenger_symbol_defs():
    # New silhouettes distinguish the planned equipment from existing buses and aircraft.
    pod = (plate("M5 39V21Q5 7 22 7h30q15 0 18 17v15Z")
           +line("M13 16h47v16H13ZM38 16v16")
           +circle(19,42,5,C)+circle(58,42,5,C))
    express = (plate("M3 38V22q0-11 18-11h29q9 0 14 7l13 15q4 5-5 5Z")
               +line("M12 18h36l12 11H12ZM6 45h68")
               +circle(21,39,3.5,C)+circle(57,39,3.5,C))
    autonomous_ferry = (ICONS["ferry"]+line("M36 8V2m-7 1q7-6 14 0",1.8))
    vtol = (plate("M22 30l9-16h18l9 16-10 10H32Z")
            +line("M29 23 9 12m42 11 20-11M29 33 9 44m42-11 20 11M8 6v12m-7-6h14"
                   "M71 6v12m-7-6h14M8 38v12m-7-6h14M71 38v12m-7-6h14",2.2))
    capsule = (plate("M9 38V24q0-14 20-14h22q20 0 20 14v14Z")
               +line("M20 18h39v13H20ZM5 44h70",2.5))
    icons = {"pod":pod,"express":express,"autonomous-ferry":autonomous_ferry,"vtol":vtol,"capsule":capsule}
    return ("<defs>"+''.join(f'<g id="{key}">{drawing}</g>' for key,drawing in icons.items())
            +'<marker id="peer-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
             '<path d="M1 1L9 5 1 9Z" fill="#7951aa"/></marker></defs>')


def passenger_person(x,y,color):
    return circle(x,y-9,5,"white",color,2)+path(f"M{x-9} {y+11}v-5q0-10 9-10t9 10v5",color,2)


def passenger_base():
    items=[box(15,106,570,658,"#f2f4f5",radius=17)]
    for x,y,w,h in ((32,355,58,40),(32,476,62,51),(107,236,35,46),
                    (489,355,71,35),(499,476,59,50),(456,240,42,35)):
        items.append(box(x,y,w,h,"#e8edef",radius=5))
    items.append(path("M138 669Q273 630 459 665L469 683Q282 654 128 691Z","none",fill="#e3ebee"))
    for key,d in PASSENGER_ROUTES.items():
        if key in ("low-air","capsule"):
            items.append(path(d,"#eaedef",2,"4 8"))
        else:
            items.append(path(d,"#d9e1e5",10 if key=="road" else 4 if key=="air" else 7,
                              "6 7" if key=="air" else None))
    return '<g id="passenger-base">'+''.join(items)+'</g>'


def passenger_peer(d):
    return (f'<path d="{d}" fill="none" stroke="white" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{PASSENGER_PHASE_INK[2]}" stroke-width="3.2" '
            'stroke-linejoin="round" marker-start="url(#peer-arrow)" marker-end="url(#peer-arrow)"/>')


def passenger_label(x,y,text,color,width=112,fill="white"):
    return box(x-width/2,y-17,width,34,fill,color,6,1.5)+diagram_text(x,y+7,text,20,color,650)


def passenger_equipment(stage,color):
    neutral=PASSENGER_NEUTRAL
    # All four established modes retain the same readable contrast in the first stage.
    modes=[
        ("plane","民航",274,260),
        ("bus" if stage==1 else "pod","道路客运" if stage==1 else "自主接驳",274,416),
        ("train" if stage==1 else "express","轨道客运" if stage==1 else "高速运输",274,501),
        ("ferry" if stage==1 else "autonomous-ferry","水路客运" if stage==1 else "自主水运",274,650),
    ]
    if stage>1:
        modes += [("vtol","低空载运",362,340),("capsule","胶囊接驳",362,573)]
    items=[]
    for kind,name,x,y in modes:
        ink=neutral if stage==1 else color
        items.append(box(x-61,y-60,122,66,"#fafbfc", "#c1ccd3" if stage==1 else color,8,1.3))
        if stage==3 and kind in ("pod","express","capsule"):
            # Visible composition changes express capacity adjustment.
            count=3 if kind=="express" else 2
            spacing=32 if count==3 else 43
            scale=.43 if count==3 else .53
            for i in range(count):
                items.append(icon(kind,x+(i-(count-1)/2)*spacing,y-21,ink,scale))
            items.append(path(f"M{x-36} {y-17}h72",ink,1.5))
        else:
            items.append(icon(kind,x,y-21,ink,.66))
        items.append(diagram_text(x,y+1,name,19,ink,650))
    return items


def passenger_panel(stage):
    color=PASSENGER_PHASE_INK[stage-1]
    secondary="#269ca7" if stage==2 else color
    tint=PASSENGER_PHASE_TINT[stage-1]
    items=['<use href="#passenger-base"/>']
    if stage==3:
        items.append(group("shared-service-network",[
            box(32,198,535,489,"#e8ddf3",radius=55)],.55))
        for key,d in PASSENGER_ROUTES.items():
            items += [path(d,"#e0cfee",15),
                      path(d,color,4,"6 6" if key in ("air","low-air") else None)]
    elif stage==2:
        tasks=[
            (("west-north","rail","air","east-north"),color,"#c7e8dd"),
            (("west-south","water","low-air","capsule","east-south"),secondary,"#d6edf0"),
        ]
        for n,(routes,ink,fill) in enumerate(tasks,1):
            layers=[]
            for key in routes:
                layers += [path(PASSENGER_ROUTES[key],fill,15),
                           path(PASSENGER_ROUTES[key],ink,4,"6 6" if key in ("air","low-air") else None)]
            items.append(group(f"task-{n}",layers))
        items.append(path("M220 425H328",color,4))
    else:
        # Small colored work areas in every existing mode, with complete routes visible behind.
        for y in (269,425,510,659):
            items += [path(f"M232 {y}h88",tint,20),path(f"M232 {y}h88",color,5)]
    for x in (153,447):
        ink=color if stage>1 else PASSENGER_NEUTRAL
        items += [circle(x,425,23,"white",ink,2),icon("hub",x,436,ink,.48),
                  diagram_text(x,468,"枢纽接续",19,ink,620)]
        if stage==3:
            # The two hubs present an agreed capacity allocation with the same symbol.
            for dx in (-15,0,15):
                items.append(box(x+dx-5,482,10,10,color,radius=2))
    for x,y in ((57,300),(57,594),(543,300),(543,594)):
        ink=PASSENGER_NEUTRAL if stage==1 else secondary if y==594 else color
        items += [circle(x,y,6,"white",ink,2),passenger_person(x,y-25,PASSENGER_NEUTRAL)]
    items += [diagram_text(78,284,"出行需求",19,PASSENGER_NEUTRAL,590,"start"),
              diagram_text(522,284,"到达",19,PASSENGER_NEUTRAL,590,"end"),
              diagram_text(78,579,"出行需求",19,PASSENGER_NEUTRAL,590,"start"),
              diagram_text(496,579,"到达",19,PASSENGER_NEUTRAL,590,"end")]

    # Every interaction terminates at an actor or resource boundary, outside equipment labels.
    ink=PASSENGER_NEUTRAL if stage==1 else color
    service_one=passenger_label(99,177,"客运服务",ink,116)
    service_two=passenger_label(99,712,"客运服务",PASSENGER_NEUTRAL if stage==1 else secondary,116)
    operators=passenger_label(298,177,"多方式载运",ink,156)
    resources=passenger_label(487,712,"交通资源",ink,122)
    items += [service_one,service_two,operators,resources]
    if stage<3:
        links=[
            pointer("M159 177h58",ink,(217,177),dashed=stage==1),
            pointer("M99 195Q57 208 57 270",ink,(57,270),90,stage==1),
            pointer("M99 694Q57 682 57 603",PASSENGER_NEUTRAL if stage==1 else secondary,(57,603),-90,stage==1),
            pointer("M568 126H576V712H552",PASSENGER_NEUTRAL,(552,712),180),
            pointer("M526 693V425H472",PASSENGER_NEUTRAL,(472,425),180),
        ]
        if stage==2:
            links += [pointer("M543 260V151H99v7",color,(99,158),90,True),
                      pointer("M543 621V745H99v-15",secondary,(99,730),-90,True)]
        items.append(group("dispatch",links))
    else:
        peers=[
            passenger_peer("M160 177H218"),
            passenger_peer("M378 177H576V712H552"),
            passenger_peer("M39 177H25V712H39"),
            passenger_peer("M160 712H423"),
            passenger_peer("M526 692V425H472"),
            passenger_peer("M99 196Q57 213 57 270"),
            passenger_peer("M99 694Q57 680 57 603"),
            # Operator agreements connect the equipment groups directly through reserved gaps.
            passenger_peer("M337 238H435V309H425"),
            passenger_peer("M336 385H354V470H336"),
            passenger_peer("M336 475H435V544H425"),
            passenger_peer("M425 552H437V622H336"),
        ]
        peers += [diagram_text(189,153,"协商",18,color,650),
                  box(419,159,115,33,"#f2f4f5",radius=4),
                  diagram_text(476,182,"容量协商",20,color,680),
                  box(241,693,111,38,"#f2f4f5",radius=4),
                  diagram_text(296,719,"需求协商",20,color,680)]
        items.append(group("direct-agreement",peers))
    management=("人工交通组织","自主交通调控","公共治理与监督")[stage-1]
    manager_ink="#97a5ad" if stage==3 else PASSENGER_NEUTRAL
    items.append(passenger_label(469,126,management,manager_ink,193,fill="#edf1f3"))
    items+=passenger_equipment(stage,color)
    if stage==2:
        hotspots=[
            ((41,160,116,34,160,162),"个体出行服务智能体","将旅客的起讫地点、到达时限、换乘偏好和服务需求转为可核验的全程委托。","信息 规则"),
            ((220,160,156,34,379,163),"客运网络动态重构引擎","在既定合作范围内为已受理行程落实班次、座位与接续时窗，并根据实际到发调整后续安排。","物理 信息 组织"),
            ((129,401,48,48,178,402),"人车站接续联锁装置","核验旅客、载具和站点的到位状态及设备联锁条件，确认实际乘降和接续结果。","信息 组织 规则"),
        ]
        for n,(target,title,description,conditions) in enumerate(hotspots,1):
            items.append(detail(*target,n,title,description,conditions,scene="passenger-service"))
    return items


def draw_passenger():
    width,height=1800,814
    items=[box(0,0,width,height,"white")]
    for i in range(3):
        panel=[diagram_text(300,44,PHASES[i],34,DECISION_INK,730),*passenger_panel(i+1)]
        items.append(f'<g data-stage="{i+1}" transform="translate({600*i} 0)">'+''.join(panel)+'</g>')
    items += [box(15,65,1770,27,"#eef2f4",radius=5),
              diagram_text(900,85,"公共规则与安全约束",18,HUMAN_TEXT,600)]
    for x in (600,1200):
        items.append(path(f"M{x} 107V764","#d1dce2",1.2,"4 7"))
    items += [path("M591 794h32",PASSENGER_NEUTRAL,3),
              diagram_text(634,800,"既有运行",18,PASSENGER_NEUTRAL,550,"start"),
              path("M768 794h32",PASSENGER_PHASE_INK[1],5),
              diagram_text(812,800,"自主运行",18,PASSENGER_NEUTRAL,550,"start"),
              passenger_peer("M948 794H985"),
              diagram_text(997,800,"自主协商",18,PASSENGER_NEUTRAL,550,"start")]
    description=("同一浅灰空间底图上的三个阶段均明确呈现道路、轨道、水路与民航。"
                 "第一阶段在四类既有方式中高亮局部自主作业。第二阶段增加自主接驳与高速运输装备、"
                 "限定场景低空载运及局部胶囊接驳，两组任务自主履约并由交通系统协调。"
                 "第三阶段服务、载运、枢纽和交通资源通过双向关系协商需求与容量，"
                 "道路、轨道及胶囊载具按需组合，枢纽协调接续，管理转向公共治理与监督。")
    defs=(pictograms("bus","train","ferry","plane","hub")+passenger_symbol_defs()
          +f"<defs>{passenger_base()}</defs>")
    markup=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            'role="img" aria-label="客运三个自主阶段">'
            f'<title>客运三个自主阶段</title><desc>{description}</desc>{defs}'
            '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">'+''.join(items)+'</g></svg>')
    (CONTENT/"images"/"passenger-service.svg").write_text(
        parseString(markup).documentElement.toprettyxml(indent="  "),encoding="utf-8")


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
    draw_passenger()
    draw_freight()
    draw_traffic()
    draw_infrastructure()
