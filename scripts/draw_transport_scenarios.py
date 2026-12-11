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


def write_comparison(stem, title, desc, subtitles, defs, draw_column, extra_height=0, legend_key=None):
    headings = [diagram_text(i*480+240,43,stage,30,DECISION_INK,730)
                + diagram_text(i*480+240,73,subtitles[i],18,HUMAN_TEXT) for i,stage in enumerate(PHASES)]
    for x, label, color in [(480,"自主范围扩大",PASSENGER_BLUE),(960,"运行机制改变",FREIGHT_TEAL)]:
        headings += [diagram_text(x,32,label,17,color,660),
                     pointer(f"M{x-80} 48h160","#8899a5",(x+80,48))]
    elements = [box(0,0,1440,646+extra_height,"white"),*headings,
                box(16,93,1408,32,"#eff3f5",radius=5),
                diagram_text(720,115,"公共规则与安全约束",17,"#516675",620)]
    if legend_key:
        elements.append(diagram_text(1200,115,"安全监督与例外处置",15,HUMAN_TEXT,570))
    for stage in (1,2,3):
        column = draw_column(stage)
        elements.append(f'<g data-stage="{stage}" transform="translate({480*(stage-1)} 0)">'
                        + ''.join(column) + '</g>')
    for x in (480,960):
        elements.append(path(f"M{x} 144v{448+extra_height}","#d2dbe0",1.3,"4 7"))
    if legend_key:
        legend = [path("M16 607h1408","#d6dee3",1), path("M80 630h32",HUMAN_TEXT,2,"4 4"),
                  diagram_text(122,636,"人工衔接",16,HUMAN_TEXT,540,"start"),
                  pointer("M316 630h32",PASSENGER_BLUE,(348,630)),
                  diagram_text(362,636,"委托与执行",16,HUMAN_TEXT,540,"start"),
                  double_arrow(592,632,630,FREIGHT_TEAL),
                  diagram_text(646,636,"协商与反馈",16,HUMAN_TEXT,540,"start"),
                  diagram_text(1398,636,legend_key,16,HUMAN_TEXT,550,"end")]
    else:
        inks = (PASSENGER_BLUE,FREIGHT_TEAL)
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


BLUE, TEAL, PLUM = PASSENGER_BLUE, FREIGHT_TEAL, "#795981"
ROUTE_COLORS = (BLUE, TEAL, PLUM)


def double_arrow(left, right, y, color=TEAL):
    return (path(f"M{left} {y}H{right}",color,2)
            + path(f"M{left+6} {y-4}l-6 4 6 4m{right-left-12} -8 6 4-6 4",color,1.8))


def vertical_link(x, top, bottom, color, both=False):
    result = pointer(f"M{x} {top}V{bottom}",color,(x,bottom),90)
    if both:
        result += path(f"M{x-4} {top+7}l4-7 4 7",color,2)
    return result


def actor(x, y, w, title, job, color):
    # Keep the party and its decision together. The same party stays in the same position.
    return (box(x,y,w,57,"#f7f9fa","#d0dbe1",6,1.2)
            + box(x,y+5,3,47,color,radius=1.5)
            + diagram_text(x+w/2,y+23,title,17,DECISION_INK,690)
            + diagram_text(x+w/2,y+46,job,15,color,570))


def role_row(y, roles):
    margin, gap = 16, 10
    w = (480-2*margin-gap*(len(roles)-1))/len(roles)
    return ''.join(actor(margin+i*(w+gap),y,w,*role) for i,role in enumerate(roles))


def mechanism(stage, top, bottom, allocation, agreements):
    # Top and bottom coordinates are ports on the parties' boxes. An allocation
    # joins requests to a scheduler, while an agreement runs between the parties.
    if stage<3:
        color = HUMAN_TEXT if stage==1 else BLUE
        first,last = min(*top,240),max(*top,240)
        items=[path(f"M{first} 223H{last}",color,1.6),
               pointer("M240 223v13",color,(240,236),90)]
        items += [path(f"M{x} 208v15",color,1.8,"4 3" if stage==1 else None) for x in top]
        items += [box(113,238,254,36,HUMAN_FILL if stage==1 else "#e9f0f8",color,5,1.5),
                  diagram_text(240,262,allocation[stage-1],17,color,660),
                  path(f"M240 274v15M{bottom[0]} 289H{bottom[-1]}",color,2)]
        items += [vertical_link(x,289,308,color) for x in bottom]
        if stage==2:
            items += [pointer("M452 308v-52h-82",TEAL,(370,256),180),
                      diagram_text(409,248,"容量反馈",14,TEAL,560)]
        return group("dispatch",items)
    items = [diagram_text(240,257,agreements,17,TEAL,650)]
    # Feedback goes to the demand-side parties as well as to the operators.
    for x in top:
        items.append(vertical_link(x,208,229,TEAL,True))
    for x in bottom:
        items.append(vertical_link(x,276,308,TEAL,True))
    items += [double_arrow(top[0],top[-1],229),double_arrow(bottom[0],bottom[-1],276),
              path(f"M{top[0]} 229L{bottom[0]} 276M{top[-1]} 229L{bottom[-1]} 276",TEAL,2)]
    return group("direct-agreement",items)


def map_heading(label):
    return (path("M16 389H464","#d4dee3",1)
            + diagram_text(240,414,label,17,DECISION_INK,660))


def ring(x,y,color,r=5):
    return circle(x,y,r,"white",color,2)


def stop_label(x, y, value):
    return diagram_text(x,y,value,15,HUMAN_TEXT,560)


def passenger_network(stage):
    # Each colour follows the same origin/destination pair in all three columns.
    # The third trip keeps its direct route even when the first two share a trunk.
    start,end=47,433
    levels=(464,526,590)
    routes=[]
    for y,dy in zip(levels,(-9,8,-7)):
        routes.append(f"M{start} {y}L125 {y+dy}H355L{end} {y}")
    items=[map_heading("多份出行需求与同一客运网络"),
           stop_label(start,442,"出发"),stop_label(end,442,"到达")]
    items += [path(d,"#e0e6ea",4) for d in routes]
    if stage==3:
        items += [path("M132 498H350","#dce6e9",18),
                  icon("train",242,494,DECISION_INK,.60),
                  diagram_text(240,535,"共用骨干运力",16,DECISION_INK,660)]
    for i,(y,dy,color,d) in enumerate(zip(levels,(-9,8,-7),ROUTE_COLORS,routes)):
        lane=y+dy
        if stage==1:
            items += [path(d,"#b5c2cb",2.5,"5 6"),
                      path(f"M68 {y+dy/4}L125 {lane}h34m73 0h68",color,4)]
        elif stage==3 and i<2:
            trunk=495+i*6
            items += [path(f"M{start} {y}H73L132 {trunk}H350L405 {y}H{end}",color,4),
                      ring(132,trunk,color,4),ring(350,trunk,color,4)]
        else:
            items += [path(d,color,4),ring(125,lane,color),ring(355,lane,color)]
        items += [circle(start,y,6,color),ring(end,y,color,6)]
    if stage<3:
        items += [icon("bus",112,455,BLUE,.50),icon("train",305,455,BLUE,.50),
                  icon("ferry",306,535,TEAL,.48)]
    items.append(icon("plane",245,582,PLUM,.45))
    if stage==1:
        items.append(stop_label(240,498,"旅客自行换乘"))
    if stage==2:
        items.append(stop_label(240,498,"按委托预留接续"))
    return group("journey-map",items)


def passenger_operators(stage):
    labels=("道路","轨道","水路","航空")
    chips=[box(16,310,264,57,"#f7f9fa","#d0dbe1",6,1.2),
           diagram_text(148,333,"各方式客运运营方",17,DECISION_INK,690)]
    for i,label in enumerate(labels):
        x=24+63*i
        chips += [box(x,339,57,22,"#e9eff4",radius=4),
                  diagram_text(x+28.5,355,label,14,BLUE,630)]
    chips.append(actor(290,310,174,"枢纽与交通资源方",
                       ("既有接续与通行规则","预留接续与通行时窗","协商枢纽与通道容量")[stage-1],TEAL))
    return group("operating-parties",chips)


def passenger_column(stage):
    service = ("分段服务受理","受托组织全程","联合承诺到达")[stage-1]
    items=[role_row(150,[("旅客","起讫点与到达要求",BLUE),("客运服务方",service,TEAL)]),
           mechanism(stage,(123,357),(148,377),("旅客选择并衔接各段服务","按合作协议组织每份行程"),
                     "共定运力、空间与接续"),
           passenger_operators(stage),
           passenger_network(stage)]
    captions=("各方式分段供给，旅客组合行程","每份委托形成一条可兑现的行程","多份行程共享运力，分别兑现到达")
    items.append(diagram_text(240,652,captions[stage-1],19,TEAL if stage==3 else HUMAN_TEXT,650))
    if stage==2:
        items += [
            detail(16,150,219,57,226,154,1,"个体出行服务智能体","把旅客的到达时限、起讫点与换乘偏好转化为可核验的出行委托。","信息 规则",scene="passenger-service"),
            detail(113,238,254,36,364,240,2,"客运网络动态重构引擎","在既有合作网络内匹配运力与接续容量，依据运行状态滚动调整受托行程。","物理 信息 组织",scene="passenger-service"),
            detail(290,310,174,57,458,314,3,"人车站接续联锁装置","核验旅客、载具与站点的到位状态，按现场联锁条件确认乘降与接续完成。","信息 组织 规则",scene="passenger-service")]
    return items


def draw_passenger():
    write_comparison("passenger-service","客运的三个自主阶段",
        "固定三组起讫点。环节自主时旅客自行组合分段服务；任务自主时服务方组合多方式运力逐份履约；"
        "体系自主时服务方、各方式运营方与交通资源运营方根据多份需求和可用容量直接协商，"
        "两条行程共享骨干运力后分流，另一条保持直达。",
        ("分方式运营","全程按需服务","开放协同客运"),pictograms("bus","train","ferry","plane"),
        passenger_column,extra_height=72,legend_key="三种线路颜色对应三组起讫点")


def cargo_lot(x, y, colors, split=False):
    pieces=[]
    for i,color in enumerate(colors):
        dx=x+15*i+(7 if split and i>0 else 0)
        pieces += [box(dx,y,12,13,color,radius=1),path(f"M{dx+6} {y+1}v4","white",1)]
    return ''.join(pieces)


def loaded_vehicle(x,y,colors):
    body = (box(x-36,y-20,56,32,"white","#617282",3,1.6)
            + path(f"M{x+20} {y-9}h12l9 12v9h-21Z","#617282",1.6,fill="#e7edf1")
            + circle(x-23,y+13,5,"#536778") + circle(x+29,y+13,5,"#536778"))
    return body + cargo_lot(x-31,y-12,colors)


def freight_flows(stage):
    items=[map_heading("发运批次、运输配载与收货窗口")]
    for x,caption in [(65,"发运"),(240,"运储交接"),(410,"收货")]:
        items.append(stop_label(x,444,caption))
    for row,(y,color) in enumerate([(485,BLUE),(553,TEAL)]):
        if stage==3:
            # Both shipments keep their identities while available capacity is pooled.
            other=553 if row==0 else 485
            items += [path(f"M102 {y}H198m91 0h90",color,2.3),
                      path(f"M130 {y}L188 {other}H198M287 {other}h13l54 {y-other}h25",color,1.7,"5 4")]
            load=(BLUE,BLUE,TEAL) if row==0 else (BLUE,TEAL,TEAL)
        else:
            load=(color,)*3
            items.append(path(f"M100 {y}H200m87 0h89",HUMAN_EDGE if stage==1 else color,2.7,
                              "5 6" if stage==1 else None))
        items += [cargo_lot(40,y-7,(color,)*3,stage==3),loaded_vehicle(240,y,load),
                  path(f"M383 {y-12}v25h57v-25","#81929c",1.8),cargo_lot(390,y-5,(color,)*3)]
    if stage==3:
        items += [pointer("M411 573v33H66v-31",TEAL,(66,575),-90),
                  box(115,593,250,24,"white"),
                  diagram_text(240,610,"库容与收货窗口反馈至发运",16,TEAL,640)]
    else:
        items.append(stop_label(240,609,"各段人工核对交接" if stage==1 else "每份委托跟踪至实物签收"))
    return group("cargo-flows",items)


def freight_column(stage):
    jobs=(("产量与发运要求","收货能力与时限"),
          ("委托发运计划","确认交付条件"),
          ("共同确定发运批次","共同确定接货窗口"))[stage-1]
    items=[role_row(150,[("发货方",jobs[0],BLUE),
                         ("货运服务方",("人工组织各段","承诺全程交付","跨任务组织货流")[stage-1],TEAL),
                         ("收货方",jobs[1],BLUE)]),
           mechanism(stage,(86,240,394),(68,183,297,412),("分段联系运输与作业","运力、库位、作业时窗联合排程"),
                     "收发计划与可用容量共同确定"),
           role_row(310,[("承运方","运力与配载",BLUE),("仓储转运方","库位与工位",TEAL),
                         ("能源供给方","补能能力",PLUM),("交通资源方","通道与时隙",TEAL)]),
           freight_flows(stage)]
    caption=("人员逐段衔接发运与收货","运输、作业和补能围绕委托履约","多份交付共享运力，收发双方调整计划")
    items.append(diagram_text(240,652,caption[stage-1],18,TEAL if stage==3 else HUMAN_TEXT,650))
    if stage==2:
        items += [
            detail(169,150,142,57,307,154,1,"生产物流履约智能体","把发运批量、库存约束、接货能力与交付时限合成同一份委托，跟踪至实物签收。","信息 组织",scene="freight-service"),
            detail(113,238,254,36,364,240,2,"运输与场站联合排程系统","在约定的承运和场站网络内，把运力、库位、工位及补能时窗排入同一份计划。","信息 组织",scene="freight-service"),
            detail(131,310,104,57,231,314,3,"协同换装装置与交接核验终端","核对运单、载货单元与交接状态，确认移载锁固和实物转移。","信息 组织",scene="freight-service")]
    return items


def draw_freight():
    write_comparison("freight-service","货运的三个自主阶段",
        "发货方和收货方各自确定发运与接货条件，货运服务方组织承运、仓储转运、能源和交通资源。"
        "从分段采购到按一份委托排程，再到多份交付共同配载并依据库存、库容和收货能力反向调整批次与时窗。",
        ("分段发运与交接","全程自主交付","生产与物流协同"),"",freight_column,
        extra_height=72,legend_key="货件颜色区分交付任务，方块表示货件")


def allocation_plan(stage):
    # A qualitative plan, using the same two demands, resource rows and time horizon.
    # Bar endpoints are illustrative operating windows, not numerical performance targets.
    labels=("需求安排","设施开放","能源供给","通信与算力")
    blue_windows=(((32,98),),((22,124),),((59,103),),((30,90),))
    green_windows=(((158,234),),((145,207),),((164,215),),((151,245),))
    maint=(123,147)
    if stage==2:
        blue_windows=(((32,124),),)*4
        green_windows=(((156,247),),)*4
        maint=(127,151)
    if stage==3:
        blue_windows=(((20,84),(146,184)),((14,88),(143,186)),((16,87),(138,190)),((14,90),(141,188)))
        green_windows=(((192,270),),((189,273),),((190,278),),((188,272),))
        maint=(92,130)
    x0=136
    items=[map_heading("运输安排与各网可用时窗"),
           box(39,431,13,11,BLUE,radius=2),diagram_text(58,441,"客货运输",14,DECISION_INK,570,"start"),
           box(167,431,13,11,TEAL,radius=2),diagram_text(186,441,"交通运行",14,DECISION_INK,570,"start"),
           box(295,431,13,11,"#e5e8eb","#7c8d9a",2,1),diagram_text(314,441,"设施运维占用",14,DECISION_INK,570,"start")]
    for i,label in enumerate(labels):
        y=469+i*30
        items += [diagram_text(124,y+12,label,16,DECISION_INK,560,"end"),
                  box(x0,y,300,15,"#eef2f4",radius=3)]
        for windows,color in [(blue_windows[i],BLUE),(green_windows[i],TEAL)]:
            for a,b in windows:
                items.append(box(x0+a,y,b-a,15,color,radius=3))
        if i==1:
            a,b=maint
            items.append(box(x0+a,y,b-a,15,"#e5e8eb","#7c8d9a",2,1))
            for dx in range(a+3,b-4,6):
                items.append(path(f"M{x0+dx} {y+12}l5-9","#8b99a4",1))
    items += [pointer("M136 590H433",HUMAN_TEXT,(433,590)),stop_label(183,614,"服务时段")]
    if stage==3:
        items += [path("M278 560h44v13h-44Z","white",1.8,"3 3"),
                  path("M298 575v18l15 10","#779099",1.3),
                  diagram_text(320,610,"替代节点供给",15,TEAL,600,"start")]
    return group("capacity-plan",items)


def infrastructure_column(stage):
    items=[role_row(150,[("客货运输服务方",("提出运输需求","委托保障能力","协商运输规模与时段")[stage-1],BLUE),
                         ("交通运行组织方",("提出运行需求","委托运行保障","协商通行容量与时窗")[stage-1],TEAL)]),
           mechanism(stage,(123,357),(56,148,240,332,424),
                     ("专业人员分别配置资源","按保障任务联合预留、核验资源"),
                     "需求与供给双方协商调整"),
           role_row(310,[("设施运营","开放容量",BLUE),("设施运维","作业窗口",BLUE),
                         ("能源运营","可用功率",TEAL),("通信运营","带宽时延",TEAL),
                         ("算力运营","计算负荷",PLUM)]),allocation_plan(stage)]
    caption=("按专业分别安排，人工衔接","各网为同一任务兑现保障窗口","运输计划与跨网供给共同调整")
    items.append(diagram_text(240,652,caption[stage-1],18,TEAL if stage==3 else HUMAN_TEXT,650))
    if stage==2:
        items += [
            detail(16,310,81,57,93,314,1,"自感知可更换设施构件","以嵌入式感知识别构件状态，使设施运营方能够核定并更新可供任务使用的容量。","物理 信息",scene="infrastructure-supply"),
            detail(113,238,254,36,364,240,2,"算网能保障智能体","综合时延、计算负荷和能源需求，联合预留资源并核验一项保障任务实际获得的能力。","物理 信息 组织",scene="infrastructure-supply"),
            detail(108,310,81,57,184,314,3,"自主巡检维护机器人","在授权时窗内执行检测与维护作业，复检并反馈设施恢复的有效服务能力。","物理 信息 组织",scene="infrastructure-supply")]
    return items


def draw_infrastructure():
    write_comparison("infrastructure-supply","交通设施与资源保障的三个自主阶段",
        "客货运输和交通运行提出需求，设施运营与运维、能源、通信和算力运营方提供能力。"
        "从分系统配置到按任务兑现联合保障，再到供需双方协商，重配运输作业、运维占用和跨网供给时窗。",
        ("分系统保障","任务驱动联合保障","跨网自主供给"),"",infrastructure_column,
        extra_height=72,legend_key="时窗为运行机制示意")


if __name__ == "__main__":
    draw_passenger()
    draw_freight()
    draw_traffic()
    draw_infrastructure()
