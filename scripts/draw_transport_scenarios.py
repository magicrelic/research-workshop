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
    "plane": plate("M4 29l26-6 15-20 7 1-7 21 21-2 8-6 4 1-5 12-28 5-13 16-6-1 6-16-25 2Z"),
    "truck": plate("M2 38V12h46v26Zm48 0V21h13l12 11v6Z")+line("M55 25h7l6 7H55Z")+circle(15,41,5,C)+circle(61,41,5,C),
    "ferry": plate("M3 34h73L63 46H16Zm11-4V19h48v11ZM23 17V9h26v8Z")+line("M22 23h10m5 0h10m5 0h5M4 50q9-4 18 0t18 0 18 0 16 0"),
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


def write_comparison(stem, title, desc, subtitles, defs, draw_column):
    headings = [diagram_text(i*480+240,43,stage,30,DECISION_INK,730)
                + diagram_text(i*480+240,73,subtitles[i],18,HUMAN_TEXT) for i,stage in enumerate(PHASES)]
    for x, label, color in [(480,"自主范围扩大",PASSENGER_BLUE),(960,"运行机制改变",FREIGHT_TEAL)]:
        headings += [diagram_text(x,32,label,17,color,660),
                     pointer(f"M{x-80} 48h160","#8899a5",(x+80,48))]
    elements = [box(0,0,1440,646,"white"),*headings,
                box(16,93,1408,32,"#eff3f5",radius=5),
                diagram_text(720,115,"公共规则与安全约束",17,"#516675",620)]
    for stage in (1,2,3):
        column = draw_column(stage)
        elements.append(f'<g data-stage="{stage}" transform="translate({480*(stage-1)} 0)">'
                        + ''.join(column) + '</g>')
    for x in (480,960):
        elements.append(path(f"M{x} 144v448","#d2dbe0",1.3,"4 7"))
    inks = (PASSENGER_BLUE,FREIGHT_TEAL)
    legend = [path("M16 607h1408","#d6dee3",1),
              *[box(410+i*18,623,14,14,color,radius=2) for i,color in enumerate(inks)],
              diagram_text(416+len(inks)*18,636,"自主决策与执行",16,HUMAN_TEXT,540,"start"),
              box(816,623,14,14,HUMAN_FILL,HUMAN_EDGE,2,1.2),
              diagram_text(840,636,"人工组织与决策",16,HUMAN_TEXT,540,"start")]
    elements.extend(legend)
    height = 646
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


BLUE, PLUM, JADE = PASSENGER_BLUE, "#98526f", "#007f74"
PAPER, FAINT, SLATE = "#f8fafb", "#dce4e7", "#5d7281"
TASKS = (BLUE, PLUM)


def label(x, y, text, size=16, color=SLATE, weight=550, anchor="middle"):
    return diagram_text(x, y, text, size, color, weight, anchor)


def use_at(name, x, y, scale=1, color=DECISION_INK):
    return f'<use href="#{name}" color="{color}" transform="translate({x} {y}) scale({scale})"/>'


def stroke(points, color, width=4, dashed=False):
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    return path(d, color, width, "4 7" if dashed else None)


def dot(x, y, color, r=6):
    return circle(x,y,r,"white",color,2.8)


def symbols(names):
    drawings = {
        "traveller": circle(0,-7,4.5,C) + path("M-8 12V8q0-8 8-8t8 8v4",C,2.6),
        "warehouse": path("M-16 0L0-12 16 0v16h-32Z",C,2,fill="white")
                     + path("M-7 16V3H7v13M-5 7H5m-10 4H5",C,1.6),
        "power": path("M2-11l-10 13h7l-1 10 10-15H1Z",C,1.6,fill="white"),
        "network": path("M-10-3q10-11 20 0m-16 4q6-7 12 0m-9 3q3-3 6 0",C,2.2)+circle(0,8,1.8,C),
        "compute": box(-7,-7,14,14,"white",C,2,1.7)+box(-3,-3,6,6,"none",C,1,1)
                   +path("M-4-11v4m8-4v4m-8 14v4m8-4v4m-15-15h4m-4 8h4m14-8h4m-4 8h4",C,1.5),
    }
    return "<defs>"+''.join(f'<g id="{k}">{drawings[k]}</g>' for k in names)+"</defs>"


def agreement(stage, actors, links, action):
    # Actor positions are identical in every panel. The third panel has no allocator.
    color = (SLATE, BLUE, JADE)[stage-1]
    items = [label(x,132,name,17,DECISION_INK,660) for x,name in actors]
    xs = [x for x,_ in actors]
    if stage == 3:
        for left, right in links:
            a,b=xs[left],xs[right]
            # Each arc joins its two decision makers directly.
            left_tip,right_tip=a+8,b-8
            items += [path(f"M{left_tip} 146Q{(a+b)/2} 171 {right_tip} 146",color,2.2),
                      path(f"M{left_tip+3} 153l-3-7 8 1M{right_tip-3} 153l3-7-8 1",color,2.2)]
        items.append(label(220,187,action,18,color,670))
    else:
        items += [path(f"M{xs[0]} 154H{xs[-1]}",color,1.7,"3 6" if stage==1 else None)]
        items += [path(f"M{x} 144v10",color,1.7) for x in xs]
        items += [path("M220 154v9",color,1.7),
                  box(142,162,156,29,"white" if stage==1 else "#eaf1f8",color,5,1.25),
                  label(220,183,action,17,color,630)]
    return group("direct-agreement" if stage==3 else "dispatch",items)


def surface():
    return box(12,207,416,228,PAPER,"#e1e8eb",13,1)


def write_scene(stem, title, subtitles, description, defs, column, legend=""):
    width,height=1320,528 if legend else 500
    items=[box(0,0,width,height,"white"),box(14,73,1292,25,"#f0f4f5",radius=5),
           label(660,91,"公共规则与安全约束",15,SLATE,550)]
    for i in range(3):
        items.append(f'<g data-stage="{i+1}" transform="translate({i*440} 0)">'
                     +label(220,36,PHASES[i],31,DECISION_INK,740)
                     +label(220,61,subtitles[i],18,SLATE,570)
                     +''.join(column(i+1))+'</g>')
    for x in (440,880):
        items += [path(f"M{x} 111v369","#d6e0e5",1.2,"4 7")]
    if legend:
        items.append(legend)
    body=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
          f'viewBox="0 0 {width} {height}" role="img" aria-label="{title}">'
          f'<title>{title}</title><desc>{description}</desc>{defs}'
          '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">'+''.join(items)+'</g></svg>')
    (CONTENT/"images"/f"{stem}.svg").write_text(parseString(body).documentElement.toprettyxml(indent="  "),encoding="utf-8")


def outcome(text, stage):
    return label(220,472,text,20,JADE if stage==3 else DECISION_INK,670)


def passenger_column(stage):
    mode_defs=(("bus","道路",176),("train","轨道",261),("ferry","水路",346))
    ops = (label(50,130,"旅客",17,DECISION_INK,670)+use_at("traveller",50,159,1.05,SLATE)
           +label(261,130,"各方式客运运营方",17,DECISION_INK,670))
    for key,name,x in mode_defs:
        ops+=icon(key,x,162,BLUE if stage==2 else JADE if stage==3 else SLATE,.49)+label(x,183,name,15)
    color=(SLATE,BLUE,JADE)[stage-1]
    ops+=pointer("M73 156h64",color,(137,156),dashed=stage==1)
    if stage==3:
        ops+=pointer("M135 162H74",color,(74,162),180)
        for x in (206,291):
            ops+=path(f"M{x-8} 151h18m-5-4 5 4-5 4m-9-8-5 4 5 4",JADE,1.7)
    ops+=label(103,146,("分段选择","全程委托","供需协商")[stage-1],14,color)
    items=[group("direct-agreement" if stage==3 else "dispatch",[ops]),surface(),
           label(54,233,"两份行程",15),label(389,233,"分别到达",15)]
    ys=(273,371)
    for i,(y,c) in enumerate(zip(ys,TASKS)):
        lane=(285,359)[i]
        route=[(40,y),(83,y),(122,lane),(312,lane),(355,y),(399,y)]
        items.append(stroke(route,FAINT,2.5,True))
        if stage==1:
            items += [stroke([(53,y),(83,y),(100,(y+lane)/2)],c,5),
                      stroke([(150,lane),(262,lane)],c,5),stroke([(366,y),(387,y)],c,5)]
        if stage==2:
            items += [stroke(route,c,5),dot(122,lane,c),dot(312,lane,c)]
        items += [circle(40,y,6.5,c),dot(399,y,c)]
        if stage<3:
            items += [icon("bus" if i==0 else "ferry",78,y-5,c,.42),
                      icon("train",214,lane-6,c,.53)]
    if stage==3:
        items += [path("M126 322H310","#cbe6e1",27),
                  icon("train",196,307,JADE,.73),icon("train",244,307,JADE,.73)]
        for i,(y,c) in enumerate(zip(ys,TASKS)):
            trunk=(318,326)[i]
            items += [stroke([(47,y),(82,y),(126,trunk),(310,trunk),(357,y),(392,y)],c,4.5),
                      dot(126,trunk,c,4),dot(310,trunk,c,4)]
        items += [label(218,355,"共用骨干运力",17,JADE,660),
                  icon("bus",78,266,BLUE,.44),icon("ferry",78,364,PLUM,.44)]
    items.append(outcome(("各段分别载运，旅客自行衔接","每份行程独立贯通多种方式","各方式按共同客流重配运力")[stage-1],stage))
    if stage==2:
        items+=hotspots("passenger-service",[(30,118,106,57,81,122),(155,137,210,50,379,144),(294,267,36,36,328,269)])
    return items


def cargo(x,y,color):
    return box(x,y,11,12,color,radius=1)+path(f"M{x+5.5} {y+1}v4","white",1.2)


def lorry(x,y,load):
    ink=JADE if len(set(load))>1 else load[0]
    body=box(x-28,y-12,58,22,"white",ink,3,2)
    body+=path(f"M{x+30} {y-6}h11l8 9v7h-19Z",ink,1.8,fill="white")
    for dx in (-17,37):
        body+=circle(x+dx,y+12,4,ink)
    return body+''.join(cargo(x-23+i*13,y-7,c) for i,c in enumerate(load))


def freight_column(stage):
    parties=((53,"收发货方"),(163,"物流服务方"),(273,"承运方"),(375,"仓储转运方"))
    items=[agreement(stage,parties,[(0,1),(1,2),(2,3)],("人工联系各段","按单组织全程","协商配载与收发批次")[stage-1]),
           surface(), label(59,235,"两批货发运",15),label(220,235,"仓储转运",15),label(389,235,"分别签收",15)]
    for i,(y,c) in enumerate(zip((277,365),TASKS)):
        items+=[stroke([(51,y),(391,y)],FAINT,2.2,True)]
        if stage==1:
            items+=[path(f"M81 {y}h39m193 0h35",c,5)]
        elif stage==2:
            items+=[stroke([(52,y),(386,y)],c,4.6),dot(120,y,c),dot(314,y,c)]
        else:
            trunk=319+i*6
            items+=[stroke([(52,y),(104,y),(161,trunk),(279,trunk),(338,y),(385,y)],c,4.6)]
        items += [cargo(31,y-6,c),cargo(44,y-6,c),
                  box(375,y-12,31,26,"white",c,3,1.5),cargo(379,y-6,c),cargo(392,y-6,c)]
        if stage<3:
            items += [lorry(161,y,[c,c]),use_at("warehouse",263,y-2,1,c)]
    if stage==3:
        items += [lorry(196,322,[BLUE,BLUE,PLUM,PLUM]),use_at("warehouse",267,318,1,JADE),
                  label(220,368,"两批货共同配载",17,JADE,650),
                  pointer("M394 385v21H48v-21",JADE,(48,385),-90),
                  box(140,395,160,20,PAPER),label(220,411,"接货能力反馈至发运",15,JADE,590)]
    items += [outcome(("载运、仓储各自作业，人工交接","每批货从发运到签收独立履约","共同使用运力，协商收发计划")[stage-1],stage)]
    if stage==2:
        items+=hotspots("freight-service",[(119,112,87,30,207,113),(142,162,156,29,301,165),(242,254,42,47,287,257)])
    return items


def service_node(x,y,slots,ink,equipment,local=None):
    # The four doors show opened facility capacity, separate from the support networks.
    items=[box(x-49,y-19,98,38,"white",ink,6,1.7)]
    for i in range(4):
        items.append(box(x-40+i*21,y-9,16,18,ink if i<slots else "#e5ebee",radius=2))
    for i,name in enumerate(("power","network","compute")):
        px=x-31+i*31
        color=JADE if i==local else equipment
        items += [circle(px,y+40,12,"#d6f0e8" if i==local else "white",color,1.3),
                  use_at(name,px,y+40,.75,color)]
    return ''.join(items)


def infrastructure_column(stage):
    parties=((68,"运输与运行方"),(207,"交通设施运营方"),(361,"能源与信息运营方"))
    items=[agreement(stage,parties,[(0,1),(1,2)],("各专业分别配置","按任务预留资源","协商运输流向与供给能力")[stage-1]),surface(),
           label(58,233,"运输需求",15),label(365,233,"设施与配套资源",15)]
    source=(276,358)
    sites=(264,357)
    dests=(0,1) if stage!=2 else (0,0)
    for y in source:
        for dest in sites:
            items.append(stroke([(63,y),(112,y),(214,dest),(255,dest)],FAINT,1.8,True))
    for i,(y,c) in enumerate(zip(source,TASKS)):
        end_y=sites[dests[i]] + (6 if i==1 and stage==2 else 0)
        pts=[(63,y),(112,y),(214,end_y),(255,end_y)]
        if stage>1:
            items += [stroke(pts,c,4.8),pointer(f"M237 {end_y}h18",c,(255,end_y))]
        items += [icon("bus" if i==0 else "truck",61,y-5,c,.48),circle(63,y,5,c)]
    capacities=((1,1),(4,1),(2,3))[stage-1]
    for i,y in enumerate(sites):
        ink=(SLATE if stage==1 else (BLUE,"#a7b8bf")[i] if stage==2 else JADE)
        if stage==1:
            equip=SLATE
        else:
            equip=ink
            for x in (282,313,344):
                items.append(path(f"M{x} {y+19}v9",ink,1.5))
        items += [service_node(313,y,capacities[i],ink,equip,local=i if stage==1 else None),
                  label(386,y+5,("节点甲","节点乙")[i],15)]
    items += [outcome(("局部监测与供给，各网分别运行","各网按同一任务预留保障能力","运输分流，节点同步调整开放容量")[stage-1],stage)]
    if stage==2:
        items+=hotspots("infrastructure-supply",[(262,241,97,43,358,246),(269,289,88,29,359,290),(261,333,99,45,358,339)])
    return items


# The task-stage research objects retain their identifiers, titles and source descriptions.
HOTSPOTS = {
    "passenger-service": (
        ("个体出行服务智能体","把旅客的到达时限、起讫点与换乘偏好转化为可核验的出行委托。","信息 规则"),
        ("客运网络动态重构引擎","在既有合作网络内匹配运力与接续容量，依据运行状态滚动调整受托行程。","物理 信息 组织"),
        ("人车站接续联锁装置","核验旅客、载具与站点的到位状态，按现场联锁条件确认乘降与接续完成。","信息 组织 规则")),
    "freight-service": (
        ("生产物流履约智能体","把发运批量、库存约束、接货能力与交付时限合成同一份委托，跟踪至实物签收。","信息 组织"),
        ("运输与场站联合排程系统","在约定的承运和场站网络内，把运力、库位、工位及补能时窗排入同一份计划。","信息 组织"),
        ("协同换装装置与交接核验终端","核对运单、载货单元与交接状态，确认移载锁固和实物转移。","信息 组织")),
    "infrastructure-supply": (
        ("自感知可更换设施构件","以嵌入式感知识别构件状态，使设施运营方能够核定并更新可供任务使用的容量。","物理 信息"),
        ("算网能保障智能体","综合时延、计算负荷和能源需求，联合预留资源并核验一项保障任务实际获得的能力。","物理 信息 组织"),
        ("自主巡检维护机器人","在授权时窗内执行检测与维护作业，复检并反馈设施恢复的有效服务能力。","物理 信息 组织")),
}


def hotspots(stem, areas):
    return [detail(*area,n,*data,scene=stem) for n,(area,data) in enumerate(zip(areas,HOTSPOTS[stem],strict=True),1)]


def draw_passenger():
    defs=(symbols(["traveller"])+pictograms("bus","train","ferry"))
    write_scene("passenger-service","客运的三个自主阶段",
                ("旅客分段选择服务","多方式完成一次出行","多份行程共同组织运力"),
                "蓝色和紫色分别代表两份出行需求。分段载运逐步连成两条完整行程。各方式运营方与旅客协商后，两份行程共用骨干运力，分别接续到达。",
                defs,passenger_column)


def draw_freight():
    write_scene("freight-service","货运的三个自主阶段",
                ("分段发运与交接","按单全程交付","跨订单协商交付"),
                "两种颜色代表两批货。载运和仓储由人工逐段衔接，继而按单自主履约。体系自主时两批货在场站共同配载，收货能力反馈至发运端，各方共同调整批次。",
                symbols(["warehouse"]),freight_column)


def draw_infrastructure():
    legend=box(421,495,16,16,JADE,radius=2)+label(447,509,"开放容量",15,SLATE,570,"start")
    for i,(name,caption) in enumerate(zip(("power","network","compute"),("能源","通信","算力"))):
        x=558+109*i
        legend+=use_at(name,x,502,.82,SLATE)+label(x+16,509,caption,15,SLATE,570,"start")
    write_scene("infrastructure-supply","交通设施的三个自主阶段",
                ("各网分别供给","面向任务联合保障","运输与各网协商供给"),
                "两个运输任务使用同一对设施节点。节点内实色单元表示开放容量，节点下分别为能源、通信、算力。各网先独立供给，再按任务预留资源。运输与供给方协商后，部分运输转到另一节点，两处设施和配套资源共同调整供给。",
                symbols(["power","network","compute"])+pictograms("bus","truck"),infrastructure_column,legend)


if __name__ == "__main__":
    draw_passenger()
    draw_freight()
    draw_traffic()
    draw_infrastructure()
