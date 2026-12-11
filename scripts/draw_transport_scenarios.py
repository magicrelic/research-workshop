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
    "houses": plate("M3 50V22l17-14 17 14v28ZM40 50V9h28v41Z") + line("M1 23l19-16 18 16M12 50V34h12v16M46 17h5m6 0h5m-16 8h5m6 0h5m-16 8h5m6 0h5M1 51h74"),
    "office": plate("M5 50V17h21v33ZM29 50V4h25v46ZM57 50V22h16v28Z") + line("M11 24h8m-8 8h8m16-20h13m-13 8h13m-13 8h13m-13 8h13m15-6h4M2 51h74"),
    "hospital": plate("M7 50V17h18V5h32v12h17v33Z") + line("M40 11v16m-8-8h16",5)+line("M14 26h7m-7 9h7m38-9h8m-8 9h8M33 50V34h15v16M3 51h74"),
    "bus": plate("M4 41V16q0-6 6-6h52l12 11v20Z") + line("M11 18h43v10H11ZM62 17l7 8h-7Z") + circle(18,43,5,C)+circle(60,43,5,C),
    "train": plate("M2 39V22q2-8 12-10h39q6 0 12 6l12 14q4 7-5 7Z") + line("M12 20h39l9 8H12ZM5 46h68") + circle(21,40,3.8,C)+circle(57,40,3.8,C),
    "accessible": plate("M3 40V17q0-5 5-5h45l12 12v16Z")+line("M10 18h20v10H10Zm27 0h12l8 9H37Zm23 19 12 9h6")+circle(15,42,4.6,C)+circle(49,42,4.6,C),
    "truck": plate("M3 36V12h44v24Zm47 0V21h13l9 10v7H50Z")+line("M10 18h29m-29 6h29M54 25h7l6 7H54Z")+circle(17,39,5,C)+circle(56,39,5,C),
    "bridge": line("M2 35h76M2 40h76M14 34V10m48 24V10M10 41v11m57-11v11M14 12q23 33 48 0M3 31l11-19m48 0 15 20M24 23v10m12-5v5m14-11v11",3),
    "server": box(9,7,52,42,W,C,3,2.5)+line("M13 20h44m-44 14h44M27 14h23m-23 13h23m-23 14h23")+circle(18,14,2,C)+circle(18,27,2,C)+circle(18,41,2,C),
    "robot": plate("M7 43h50l9 6H5Z")+line("M20 42l2-14 17-12 13 3m-3-4 9-5 5 4m-11 4 10-1 5 6",4)+circle(22,28,4,W,C)+circle(39,16,4,W,C)+circle(17,50,3,C)+circle(48,50,3,C),
    "power": plate("M10 51V24l13-6v7l16-9v10h14v25Z")+line("M56 49l8-42 8 42m-19-27h22M57 13h14M55 32h18M3 51h73M17 34h12m-12 7h12"),
    "charger": box(12,7,36,42,W,C,4,2.8)+box(18,12,23,10,W,C,1)+line("M31 26l-7 9h9l-6 9M46 17h7q6 0 6 8v10q0 8 7 8t7-9V22l-5-6M8 51h45"),
    "battery": box(4,16,59,28,W,C,3,2.8)+box(63,23,6,12,C)+line("M14 23v13m11-13v13m11-13v13m11-13v13",4),
    "depot": plate("M2 24L39 7l37 17ZM9 26h58v25H9Z")+line("M18 49V32h39v17m-33-12h24m-24 5h24M3 51h72"),
    "port": line("M4 49h70M13 47V9h6v38M9 10h57l-6-5H16m3 13 18-8m10 1v13m-3 0h6") + plate("M27 33h30v12H27Z") + line("M33 36v6m7-6v6m7-6v6"),
    "factory": plate("M4 50V23l18-10v11l19-11v12h9V8h9l2 17h11v25Z") + line("M11 33h11m6 0h11m6 0h10m-44 8h11m6 0h11m6 0h10"),
    "shop": plate("M7 23l7-13h50l8 13ZM12 24v26h55V24Z") + line("M25 12l-4 10m17-10-1 10m14-10 3 10M20 31h19v12H20Zm28 18V31h12v18"),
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
    # Both approaches and both exits keep their positions when the control mechanism changes.
    road = (path("M78 424l24-34 138 99 138-99 24 34-126 91 126 91-24 34-138-99-138 99-24-34 126-91Z",
                 "#c3cfd6",1.4,fill="#e7edf1")
            + path("M94 410l121 87m50 36 121 87M386 410l-121 87m-50 36-121 87",
                   "#b5c3cd",1.5,"7 7"))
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


def traffic_task(x, heading, goal, labels, color, layer, stage):
    # The second and third columns keep the same end-to-end task and verification loop.
    elements = [diagram_text(x+65,149,heading,20,DECISION_INK,690),
                diagram_text(x+65,172,goal,16,color,550),
                box(x-12,181,154,130,("white" if stage==1 else "#f5f8fa"),
                    (HUMAN_EDGE if stage==1 else color),8,1.4)]
    for i,label in enumerate(labels):
        y = 189 + 40*i
        active = stage>1 or i==1
        if i<2:
            elements.append(pointer(f"M{x+65} {y+32}v6",color if stage>1 else HUMAN_EDGE,(x+65,y+38),90))
        elements += [box(x,y,130,32,color if active else HUMAN_FILL,color if active else HUMAN_EDGE,4,1.2),
                     diagram_text(x+65,y+22,label,17,"white" if active else HUMAN_TEXT,650)]
    if stage>1:
        side = x if color==PASSENGER_BLUE else x+130
        dx = -8 if side==x else 8
        elements.append(path(f"M{side} 285h{dx}V205h{-dx}",color,1.4,"3 3"))
        elements.append(path(f"M{side} 205l{dx/2} -3v6Z",color,1,fill=color))
    return group(layer,elements)


def traffic_decisions(stage):
    if stage==3:
        return group("peer-agreement",[
            diagram_text(240,198,"通行协商",17,FREIGHT_TEAL,680),
            pointer("M192 211H287",FREIGHT_TEAL,(287,211)),
            pointer("M288 211H193",FREIGHT_TEAL,(193,211),180),
            diagram_text(240,375,"共同确定通行顺序",20,FREIGHT_TEAL,680)])
    color = HUMAN_TEXT if stage==1 else PASSENGER_BLUE
    label = "路网级信号协调控制" if stage==1 else "自主交通运行调控"
    items = [box(142,345,196,45,HUMAN_FILL if stage==1 else "#e8f0f9",color,6,1.7),
             diagram_text(240,374,label,19,color,680),
             path("M240 390v19",color,2.3),
             pointer("M240 409H183v16",color,(183,425),90),
             pointer("M240 409H297v16",color,(297,425),90)]
    if stage==2:
        for x in (173,307):
            items += [pointer(f"M{x} 315v26",color,(x,341),90),
                      pointer(f"M{x+9} 340v-25",color,(x+9,315),-90)]
        items.append(diagram_text(240,332,"需求与引导",15,HUMAN_TEXT,560))
    return group("network-signal-control",items)


def crossing(stage):
    items = ['<use href="#junction"/>']
    for x,color in [(112,PASSENGER_BLUE),(368,FREIGHT_TEAL)]:
        items.append(pointer(f"M{x} 311v86",color,(x,397),90))
        items.append(diagram_text(x+(-9 if x==112 else 9),365,"载运",15,color,540,
                                  "end" if x==112 else "start"))
    blue,teal = PASSENGER_BLUE,FREIGHT_TEAL
    if stage<3:
        items += [group("signal-heads",[light(183,445,stage==1),light(297,445,stage==2)]),
                  path("M192 466l-18 25m113-25 18 25","white",3)]
        if stage==1:
            items += [vehicle("bus-plan",153,452,36),vehicle("bus-plan",333,582,36),
                      vehicle("truck-plan",312,463,144),vehicle("truck-plan",354,433,144),
                      pointer("M172 466l30 22",blue,(202,488),36)]
        else:
            items += [vehicle("bus-plan",166,462,36),vehicle("bus-plan",125,432,36),
                      vehicle("truck-plan",331,449,144),vehicle("truck-plan",148,581,144),
                      pointer("M310 465l-30 22",teal,(280,487),144)]
    else:
        # The break in the second trajectory and the two time slots denote sequential use.
        items += [pointer("M155 454L348 593",blue,(348,593),36,True),
                  path("M325 454L253 506",teal,2.4,"7 5"),
                  pointer("M228 524L132 593",teal,(132,593),144,True),
                  vehicle("bus-plan",138,442,36),vehicle("truck-plan",342,442,144)]
        for x,label,c in [(182,"① 先行",blue),(298,"② 随后",teal)]:
            items.append(diagram_text(x,431,label,17,c,680))
    return group("road-operation",items)


def detail(x,y,w,h,ix,iy,n,title,description,conditions, *, scene="traffic-intersection"):
    # Target the illustrated object itself. The information mark stays distinct from
    # the two numbers that indicate the negotiated crossing order in the third column.
    return (f'<g data-tech-id="{scene}-{n}" data-tech-code="{n}" data-tech-category="近期研发对象" '
            f'data-tech-conditions="{conditions}" role="button" tabindex="0" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title><desc>{escape(description)}</desc>'
            + box(x,y,w,h,"transparent") + circle(ix,iy,7.8,"white","#657b8c",1.2)
            + diagram_text(ix,iy+4.5,"i",13,"#536979",680)+'</g>')


def write_comparison(stem, title, desc, subtitles, defs, draw_column, *, footer_y=607,
                     transition="运行机制改变", footer_note=None):
    headings = [diagram_text(i*480+240,43,stage,30,DECISION_INK,730)
                + diagram_text(i*480+240,73,subtitles[i],18,HUMAN_TEXT) for i,stage in enumerate(PHASES)]
    for x, label, color in [(480,"自主范围扩大",PASSENGER_BLUE),(960,transition,FREIGHT_TEAL)]:
        headings += [diagram_text(x,32,label,17,color,660),
                     pointer(f"M{x-80} 48h160","#8899a5",(x+80,48))]
    elements = [box(0,0,1440,footer_y+39,"white"),*headings,
                box(16,93,1408,32,"#eff3f5",radius=5),
                diagram_text(720,115,"公共规则与安全约束",17,"#516675",620)]
    for stage in (1,2,3):
        column = draw_column(stage)
        elements.append(f'<g data-stage="{stage}" transform="translate({480*(stage-1)} 0)">'
                        + ''.join(column) + '</g>')
    for x in (480,960):
        elements.append(path(f"M{x} 144v{footer_y-159}","#d2dbe0",1.3,"4 7"))
    key_x = 32 if footer_note else 410
    manual_x = 270 if footer_note else 816
    elements += [path(f"M16 {footer_y}h1408","#d6dee3",1),
                 box(key_x,footer_y+16,14,14,PASSENGER_BLUE,radius=2),
                 box(key_x+18,footer_y+16,14,14,FREIGHT_TEAL,radius=2),
                 diagram_text(key_x+42,footer_y+29,"自主决策与执行",16,HUMAN_TEXT,540,"start"),
                 box(manual_x,footer_y+16,14,14,HUMAN_FILL,HUMAN_EDGE,2,1.2),
                 diagram_text(manual_x+24,footer_y+29,"人工组织或既有控制" if footer_note else "人工组织与决策",
                              16,HUMAN_TEXT,540,"start")]
    if footer_note:
        elements.append(diagram_text(1416,footer_y+29,footer_note,16,HUMAN_TEXT,540,"end"))
    height = footer_y+39
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="{height}" viewBox="0 0 1440 {height}" '
           f'role="img" aria-label="{title}"><title>{title}</title><desc>{desc}</desc>{defs}'
           '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">'+''.join(elements)+'</g></svg>')
    (CONTENT/"images"/f"{stem}.svg").write_text(
        parseString(svg).documentElement.toprettyxml(indent="  "), encoding="utf-8")


def traffic_column(stage):
    column = [traffic_task(48,"客运主体","按时到达",("行程组织","接驳 · 载运","到达核验"),
                           PASSENGER_BLUE,"passenger-task",stage),
              traffic_task(302,"货运主体","按时交付",("运输组织","装卸 · 载运","交付核验"),
                           FREIGHT_TEAL,"freight-task",stage),
              crossing(stage),traffic_decisions(stage)]
    if stage==3:
        column.append(group("public-oversight",[
            path("M111 100l8 3v5q0 6-8 10-8-4-8-10v-5Z",HUMAN_TEXT,1.5),
            path("M107 109l3 3 5-6",HUMAN_TEXT,1.5),
            diagram_text(128,115,"管理侧重安全监督与例外处置",16,HUMAN_TEXT,560,"start")]))
    if stage==2:
        column += [
            detail(48,229,130,32,176,230,1,"车辆协同控制器","接收授权通行时窗，为本车生成可执行的速度和起步指令，反馈实际运行状态。","物理 信息 组织"),
            detail(142,345,196,45,337,347,2,"交通干预推演引擎","结合运输任务的到达需求和路网状态，推演不同信号方案对排队和通行的影响，支撑协调放行。","信息 组织"),
            detail(283,425,29,40,311,432,3,"独立运行时安全控制器","校验冲突方向的放行状态及安全清空条件，执行互锁后切换信号。","物理 信息 规则")]
    caption = ("路网信号协调放行","面向运输任务协调放行","协商时序 · 无信号灯通行")[stage-1]
    column.append(diagram_text(240,663,caption,19,FREIGHT_TEAL if stage==3 else HUMAN_TEXT,680))
    return column


def draw_traffic():
    write_comparison(
        "traffic-intersection","交通组织的三个自主阶段",
        "同一路口，环节自主时路网信号协调放行，任务自主时调控系统接收客货需求并通过信号引导车辆。"
        "体系自主时，客货主体在公共规则与安全约束下直接约定次序。示意路口内客车先行，货车随后，"
        "交通管理侧重公共治理、安全监督与例外处置。",
        ("交通作业自主执行","交通任务自主履约","交通秩序自主形成"),intersection_defs(),traffic_column,
        footer_y=683,transition="组织机制改变",footer_note="无信号灯通行示例限于具备安全协同条件的路口。")


# These three physical settings are repeated at the same scale across the page.
# Only the services, handovers and resource commitments change.



def pictograms(*kinds):
    return '<defs>' + ''.join(f'<g id="{k}">{ICONS[k]}</g>' for k in kinds) + '</defs>'


def place(kind, x, base, label, color="#6e8190"):
    return icon(kind,x,base,color,.75) + diagram_text(x,base+17,label,16,DECISION_INK,600)


def route(d, color, stage):
    return path(d, HUMAN_EDGE if stage == 1 else color, 2.8 if stage == 1 else 4,
                "5 6" if stage == 1 else None)


def stop(x,y,color):
    return circle(x,y,5.5,"white",color,2.5)


def negotiate(label):
    return (diagram_text(240,211,label,16,FREIGHT_TEAL,670)
            + pointer("M187 231H292",FREIGHT_TEAL,(292,231))
            + pointer("M293 231H188",FREIGHT_TEAL,(188,231),180))


def shared_shuttle():
    # Blue and teal passengers occupy the same physical vehicle on the shared leg.
    x, y = 205, 410
    return (box(x,y,69,33,"#eef5f7",DECISION_INK,7,2)
            + box(x+5,y+6,10,11,PASSENGER_BLUE,radius=2)
            + box(x+18,y+6,10,11,PASSENGER_BLUE,radius=2)
            + box(x+31,y+6,10,11,FREIGHT_TEAL,radius=2)
            + box(x+44,y+6,10,11,FREIGHT_TEAL,radius=2)
            + path("M263 418h6v10h-6M213 435h32",DECISION_INK,1.7)
            + circle(x+13,y+33,4.6,DECISION_INK) + circle(x+55,y+33,4.6,DECISION_INK))


def passenger_map(stage):
    blue,teal = PASSENGER_BLUE,FREIGHT_TEAL
    items = [place("houses",56,375,"居住区"),place("office",424,375,"就业园区"),
             place("houses",56,517,"居住区"),place("hospital",424,517,"医院")]
    if stage < 3:
        items += [route("M86 365H109L160 410H320L371 365H393",blue,stage),
                  route("M86 504H110L160 472H320L370 504H393",teal,stage)]
        for y, color, kind in [(410,blue,"bus"),(472,teal,"accessible")]:
            edge = HUMAN_EDGE if stage==1 else color
            items += [stop(160,y,edge),stop(320,y,edge),
                      path(f"M214 {y}h52",color,4),icon(kind,240,y-2,color,.72)]
        items += [diagram_text(240,433,"通勤接驳",16,blue),
                  diagram_text(240,499,"无障碍接送",16,teal)]
    else:
        items += [route("M86 365H109L167 450",blue,stage),route("M313 450L371 365H393",blue,stage),
                  route("M86 504H110L167 450",teal,stage),route("M313 450L370 504H393",teal,stage),
                  path("M167 450H313","#d5e4e8",13),
                  path("M167 450H313",DECISION_INK,2.2),stop(167,450,DECISION_INK),stop(313,450,DECISION_INK),
                  shared_shuttle(),diagram_text(240,481,"共用无障碍接驳班次",17,DECISION_INK,680)]
    items += [icon("train",344,369,"#657988",.54),diagram_text(344,343,"换乘轨道",14,HUMAN_TEXT)]
    return items


def freight_map(stage):
    blue,teal = PASSENGER_BLUE,FREIGHT_TEAL
    items = [place("port",55,375,"港区"),place("factory",425,375,"生产园区"),
             place("depot",55,520,"商贸仓库"),place("shop",425,520,"城区门店"),
             route("M86 365H113L177 405H302L369 365H392",blue,stage),
             route("M86 505H113L178 477H302L369 505H392",teal,stage)]
    edge1, edge2 = (HUMAN_EDGE,HUMAN_EDGE) if stage==1 else (blue,teal)
    items += [box(169,384,142,110,"#f7f9fa","#b8c7cf",9,1.4),
              path("M177 405H302",edge1,3),path("M178 477H302",edge2,3),
              box(185,397,19,16,blue,radius=2),box(185,469,19,16,teal,radius=2),
              path("M189 400v8m5-8v8m5-8v8m-10 64v8m5-8v8m5-8v8","white",1),
              diagram_text(240,446,"集配枢纽",17,DECISION_INK,650)]
    if stage < 3:
        items += [icon("truck",275,404,blue,.57),icon("truck",275,476,teal,.57)]
        if stage == 2:
            items += [pointer("M339 384l21-13",blue,(360,371),-31),
                      pointer("M339 493l19 7",teal,(358,500),21)]
    else:
        # A supply truck returns to the hub, takes on replenishment freight, then goes to town.
        items += [pointer("M406 397Q397 432 355 442L311 459",blue,(311,459),159,True),
                  diagram_text(358,420,"返程车",15,blue,650),
                  path("M311 459L285 477",blue,2.6,"5 4"),
                  path("M302 477L369 505H391",blue,6),
                  icon("truck",348,495,blue,.67),
                  box(328,470,24,11,teal,"white",1.5,1),
                  diagram_text(245,520,"换载补货",16,teal,660)]
    return items


def infra_map(stage):
    blue,teal = PASSENGER_BLUE,FREIGHT_TEAL
    items = [place("bridge",59,390,"桥面构件",blue),
             place("robot",415,390,"养护作业点",blue if stage>1 else HUMAN_TEXT),
             place("depot",59,526,"车队场站"),place("charger",415,526,"充电站",teal),
             route("M92 380H383",blue,stage),route("M92 516H383",teal,stage)]
    edge1,edge2 = (HUMAN_EDGE,HUMAN_EDGE) if stage==1 else (blue,teal)
    items += [icon("server",174,378,edge1,.67),icon("power",174,514,edge2,.65),
              diagram_text(173,406,"边缘计算",15,HUMAN_TEXT),
              diagram_text(173,542,"配电节点",15,HUMAN_TEXT),
              stop(106,380,blue),stop(369,516,teal)]
    if stage < 3:
        for y,color in [(380,edge1),(516,edge2)]:
            items += [pointer(f"M267 {y}h35",color,(302,y))]
        items += [diagram_text(292,370,"检测与工单",15,edge1 if stage==2 else HUMAN_TEXT),
                  diagram_text(292,506,"桩位与功率",15,edge2 if stage==2 else HUMAN_TEXT)]
    else:
        items += [box(211,424,109,45,"#eef4f4","#799b9b",6,1.5),
                  icon("battery",235,455,DECISION_INK,.43),
                  diagram_text(281,453,"储能",17,DECISION_INK,650),
                  pointer("M291 424L330 380H376",blue,(376,380)),
                  pointer("M291 469L330 516H376",teal,(376,516)),
                  pointer("M196 512L219 472",teal,(219,472),-60,True),
                  diagram_text(335,366,"养护时窗",15,blue,650),
                  diagram_text(335,543,"补能时窗",15,teal,650),
                  box(34,431,137,38,"#f7f9fa","#cbd5da",5,1),
                  diagram_text(71,451,"先养护",14,blue,650),diagram_text(135,451,"后补能",14,teal,650),
                  path("M42 459h58",blue,4),path("M105 459h57",teal,4)]
    return items


def service_column(stage, tracks, trade, geography, captions, details, stem):
    left,right = tracks
    items = [task_stack(48,left[0],left[1],PASSENGER_BLUE,"first-task",stage,left[2]),
             task_stack(302,right[0],right[1],FREIGHT_TEAL,"second-task",stage,right[2])]
    if stage == 3:
        items.append(negotiate(trade))
    items.append(group("service-operation",geography(stage)))
    if stage == 2:
        for n,(target,title,desc,conditions) in enumerate(details,1):
            items.append(detail(*target,n,title,desc,conditions,scene=stem))
    items.append(diagram_text(240,589,captions[stage-1],19,FREIGHT_TEAL if stage==3 else HUMAN_TEXT,640))
    return items


def draw_service(stem, title, desc, subtitles, tracks, trade, geography, icons, captions, details):
    def column(stage):
        return service_column(stage,tracks,trade,geography,captions,details,stem)
    write_comparison(stem,title,desc,subtitles,pictograms(*icons),column)


def draw_passenger():
    draw_service(
        "passenger-service","客运的三个自主阶段",
        "同一片区的通勤和无障碍就医接送，从局部乘车作业到两份行程分别履约，再到两方协商余座，在重叠区段共用无障碍接驳班次。",
        ("乘车作业自主执行","两份行程分别履约","跨线路联合组织运力"),
        (("通勤服务方",("安排行程","检票乘车","确认到达"),1),
         ("就医接送方",("安排接送","无障碍登乘","确认到院"),1)),
        "班次与余座",passenger_map,("houses","office","hospital","bus","train","accessible"),
        ("旅客自行衔接各段行程","通勤与就医各自安排接续","重叠区段合乘，两端分别接续"),
        [((48,177,130,32,177,178),"个体出行服务智能体","将到岗时限或就医所需的无障碍条件转化为一份可核验的出行委托。","信息 规则"),
         ((161,375,158,44,316,399),"客运网络动态重构引擎","在既定合作网络内，为该次行程分别落实座位、接驳车辆和可接受的等待时间。","物理 信息 组织"),
         ((206,439,71,35,279,451),"人车站接续联锁装置","核验车辆到位、坡板和车门联动及乘客上车状态，确认本次接续已完成。","信息 组织 规则")])


def draw_freight():
    draw_service(
        "freight-service","货运的三个自主阶段",
        "在同一港区、商贸仓库、集配枢纽、生产园区及门店之间，两项运输从场内局部作业、按各自的交付承诺履约，演进至园区返程运力换载门店货物。",
        ("场内作业自主执行","供料与补货分别履约","跨货主联合组织运输"),
        (("生产供料承运方",("安排供料","装卸转运","到厂签收"),1),
         ("商贸补货承运方",("安排补货","分拣装车","到店签收"),1)),
        "返程运力",freight_map,("port","factory","depot","shop","truck"),
        ("各场站作业，人工衔接运输","分别预约工位，分别交付","园区车辆返程换载，送货入城"),
        [((48,177,130,32,177,178),"生产物流履约智能体","按每份委托的供料节拍或收货窗口生成运输任务，分别核验到货和签收。","信息 组织"),
         ((170,418,140,37,307,430),"运输与场站联合排程系统","为一项交付任务匹配车辆、班次、装卸工位和补能窗口，根据该任务的进度滚动安排后续作业。","信息 组织"),
         ((178,461,52,30,209,469),"协同换装装置与交接核验终端","换装时核对本任务的货物与运单，记录移载、锁固和实物交接结果，供收货方签认。","信息 组织")])


def draw_infrastructure():
    draw_service(
        "infrastructure-supply","交通设施的三个自主阶段",
        "同一桥面、边缘计算节点、养护作业点、场站及充电站，从局部检测和充电，到按养护工单和车队补能委托分别交付，再到协调道路作业时窗并分时使用储能。",
        ("检测与充电自主执行","养护与补能分别履约","跨网协调设施供给"),
        (("桥面养护方",("检测构件","派工更换","复检放行"),0),
         ("车队补能方",("预约桩位","执行充电","确认可发车"),1)),
        "功率与时窗",infra_map,("bridge","robot","depot","charger","server","power","battery"),
        ("局部检测、单桩充电","一份养护工单，一份补能委托","养护与充电错峰，共用储能"),
        [((31,347,84,52,90,359),"自感知可更换桥面构件","嵌入式传感提供状态，模块化接口支持按检测结果实施更换。","物理 信息"),
         ((302,177,130,32,430,178),"算网能保障智能体","为这次车队任务落实桩位、可用功率和补能时段，以现场传回的电量核验交付。","物理 信息 组织"),
         ((382,343,71,53,446,363),"自主巡检维护机器人","定位缺陷，执行限定范围内的检测与维护作业，记录复检结果。","物理 信息 组织")])


if __name__ == "__main__":
    draw_passenger()
    draw_freight()
    draw_traffic()
    draw_infrastructure()
