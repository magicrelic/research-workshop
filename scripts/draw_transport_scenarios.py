"""Draw the three operating stages on a fixed geographic base for each scene."""
from dataclasses import dataclass
from html import escape
from pathlib import Path
from xml.dom.minidom import parseString

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content" / "technology"
BG, INK, LABEL, GRAY = "#f2f3f3", "#34393c", "#606669", "#969b9d"
AMBER, TEAL, ROSE, VIOLET = "#ad600f", "#08786f", "#ae415e", "#70509f"
PHASES = ("环节自主", "任务自主", "体系自主")


def path(d, stroke, width=2, dash=None, fill="none"):
    pattern = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"{pattern}/>'


def circle(x, y, r, fill, stroke="none", width=2):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def box(x, y, w, h, fill, stroke="none", radius=0, width=2):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def text(x, y, value, size=19, color=LABEL, weight=580, anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'stroke="{BG}" stroke-width="3" paint-order="stroke" stroke-linejoin="round">{escape(value)}</text>')


def group(name, elements, opacity=1):
    return f'<g data-layer="{name}" opacity="{opacity}">' + "".join(elements) + '</g>'


def arrow(x, y, angle, color):
    return f'<path transform="translate({x} {y}) rotate({angle})" d="M-10 -7L6 0l-16 7 4-7Z" fill="{color}"/>'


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
    "station": plate("M3 26L38 8l38 18ZM10 29h57v20H10Z") + line("M18 34h8m7 0h8m7 0h8M7 51h65M12 23h54"),
    "interchange": plate("M4 24L38 7l37 17ZM10 27h57v22H10Z") + line("M18 36h17m-5-5 5 5-5 5m29-5H43m5-5-5 5 5 5M5 51h69"),
    "bus": plate("M4 41V16q0-6 6-6h52l12 11v20Z") + line("M11 18h43v10H11ZM62 17l7 8h-7Z") + circle(18,43,5,C)+circle(60,43,5,C),
    "train": plate("M2 39V22q2-8 12-10h39q6 0 12 6l12 14q4 7-5 7Z") + line("M12 20h39l9 8H12ZM5 46h68") + circle(21,40,3.8,C)+circle(57,40,3.8,C),
    "accessible": plate("M3 40V17q0-5 5-5h45l12 12v16Z")+line("M10 18h20v10H10Zm27 0h12l8 9H37Zm23 19 12 9h6")+circle(15,42,4.6,C)+circle(49,42,4.6,C),
    "detector": line("M13 51V10h46M17 14h29M45 10v8M8 51h13")+plate("M34 18h24l-5 8H37Z")+path("M40 30l-4 12m10-12 1 13",C,2,"3 4"),
    "signal": box(21,3,27,37,W,C,5,2.7)+circle(34,11,3,C)+circle(34,21,3,C)+circle(34,31,3,C)+line("M34 41v10M23 51h23"),
    "gantry": line("M8 51V12h61v39M10 17h56M13 13l10 5 10-5 10 5 10-5 9 5")+box(26,20,27,15,W,C,2)+line("M31 27h16m-5-4 5 4-5 4"),
    "bays": plate("M4 26L18 10h54l-5 16Z")+line("M11 26v21m52-21v21M3 51h70M21 41h27m-23-5v6m19-6v6"),
    "car": plate("M4 37l3-10 10-3 9-10h23l12 10 12 4v9Z")+line("M22 24l8-7h17l8 7Z")+circle(20,39,5,C)+circle(58,39,5,C),
    "truck": plate("M3 36V12h44v24Zm47 0V21h13l9 10v7H50Z")+line("M10 18h29m-29 6h29M54 25h7l6 7H54Z")+circle(17,39,5,C)+circle(56,39,5,C),
    "bridge": line("M2 35h76M2 40h76M14 34V10m48 24V10M10 41v11m57-11v11M14 12q23 33 48 0M3 31l11-19m48 0 15 20M24 23v10m12-5v5m14-11v11",3),
    "server": box(9,7,52,42,W,C,3,2.5)+line("M13 20h44m-44 14h44M27 14h23m-23 13h23m-23 14h23")+circle(18,14,2,C)+circle(18,27,2,C)+circle(18,41,2,C),
    "robot": plate("M7 43h50l9 6H5Z")+line("M20 42l2-14 17-12 13 3m-3-4 9-5 5 4m-11 4 10-1 5 6",4)+circle(22,28,4,W,C)+circle(39,16,4,W,C)+circle(17,50,3,C)+circle(48,50,3,C),
    "power": plate("M10 51V24l13-6v7l16-9v10h14v25Z")+line("M56 49l8-42 8 42m-19-27h22M57 13h14M55 32h18M3 51h73M17 34h12m-12 7h12"),
    "charger": box(12,7,36,42,W,C,4,2.8)+box(18,12,23,10,W,C,1)+line("M31 26l-7 9h9l-6 9M46 17h7q6 0 6 8v10q0 8 7 8t7-9V22l-5-6M8 51h45"),
    "battery": box(4,16,59,28,W,C,3,2.8)+box(63,23,6,12,C)+line("M14 23v13m11-13v13m11-13v13m11-13v13",4),
    "depot": plate("M2 24L39 7l37 17ZM9 26h58v25H9Z")+line("M18 49V32h39v17m-33-12h24m-24 5h24M3 51h72"),
}


def icon(kind,x,y,color,scale=1):
    return f'<use href="#{kind}" color="{color}" transform="translate({x-40*scale:g} {y-54*scale:g}) scale({scale:g})"/>'


@dataclass(frozen=True)
class Site:
    key: str
    name: str
    symbol: str
    x: int
    y: int
    lx: int
    ly: int
    future: bool = False
    scale: float = 1.15


def track(d,color,dotted=False,width=8):
    items=[path(d,BG,width+7),path(d,color,width)]
    if dotted:items.append(path(d,W,2,"2 8"))
    return ''.join(items)


def stop(x,y,color,square=False):
    return box(x-5.5,y-5.5,11,11,W,color,2,2.6) if square else circle(x,y,5.5,W,color,2.6)


def finish(x,y,color,square=False):
    badge=box(x-12,y-12,24,24,color,W,4,2.5) if square else circle(x,y,13,color,W,2.5)
    return badge+path(f"M{x-6} {y}l4 4 8-9",W,2.5)


def junction(x,y):
    return circle(x,y,11,W,VIOLET,3)+circle(x,y,4,VIOLET)


def legend(label,x,color,dotted=False):
    if color == AMBER:
        mark = circle(x+16,38,9,"#f6e6cd",AMBER,2.8)
    elif label == "余量反馈":
        mark = path(f"M{x} 38h32",color,3,"5 5")
    else:
        mark = track(f"M{x} 38h32",color,dotted,5)
    return mark+text(x+44,44,label,18,color,650,"start")


def point(key,stage,index,x,y,operation,product,explain):
    category=("环节作业","近期研发对象","体系运行")[stage-1]
    conditions=CONDITIONS[key][stage-1][index-1]
    title=product if stage==2 else operation
    return (f'<g data-tech-id="{key}-scene-{stage}-point-{index}" data-tech-code="{index}" data-tech-category="{category}" '
            f'data-tech-conditions="{conditions}" role="button" tabindex="0" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title><desc>{escape(explain)}</desc>'+circle(x,y,14,("#ab641b","#666d70",VIOLET)[stage-1],W,2)
            +f'<text x="{x}" y="{y+6}" text-anchor="middle" font-size="16" font-weight="720" fill="white">{index}</text></g>')


def backdrop(sites,roads,extra):
    items=[box(0,0,1280,550,BG,radius=8),*extra]
    for d,width,future in roads:
        items.append(path(d,"#e7e9e9" if future else "#dce0e0",width))
        if width>16:items.append(path(d,"#f0f1f1",width-6))
    for site in sites:
        items.append(group("site-"+site.key,[icon(site.symbol,site.x,site.y-6,GRAY,site.scale)],.16 if site.future else .95))
    return group("geographic-union",items)


def place_names(sites,stage):
    return [text(s.lx,s.ly,s.name,18,VIOLET if stage==3 else LABEL,640 if stage==3 else 550)
            for s in sites if stage==3 or not s.future]


def local(site):
    cx,cy=site.x,site.y-30
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="58" ry="42" fill="#f6e6cd" stroke="{AMBER}" stroke-width="3.2"/>'
            +arrow(cx+4,cy-42,0,AMBER)+icon(site.symbol,site.x,site.y-6,AMBER,site.scale))


def labeling(x,y,s,col):
    return text(x,y,s,18,col,655)


CONDITIONS={
    "passenger":[("信息","信息 规则","物理 规则"),("信息 规则","物理 信息 组织","信息 组织 规则"),("信息 组织 规则","物理 信息 组织","信息 组织 规则")],
    "infrastructure":[("物理 信息","物理 信息","物理 信息"),("物理 信息","物理 信息 组织","物理 信息 组织"),("物理 信息 组织","物理 信息 组织","物理 信息 组织")],
}

def passenger():
    sites=[
        Site("north","北区社区","houses",116,168,116,202), Site("south","南区社区","houses",116,413,116,448),
        Site("west","西换乘站","station",365,251,357,312), Site("east","东换乘站","station",735,251,740,313),
        Site("work","就业园区","office",1128,151,1128,194), Site("hospital","医院","hospital",1120,407,1135,449),
        Site("pool","共享接驳站","interchange",918,325,902,369,True,.9)]
    north="M156 164H206Q224 164 242 177L329 244Q338 251 357 251H719Q745 251 767 233L854 160Q870 149 892 149H1082"
    south="M156 410H207Q226 410 242 395L332 286Q344 272 360 272H719Q742 272 761 284L895 394Q909 407 937 407H1084"
    feeder="M734 261Q778 259 816 276L890 315Q905 325 918 325"
    to_work="M918 325Q951 317 960 288L990 202Q999 172 1034 166L1092 157"
    to_hosp="M918 325Q960 329 985 351L1051 395Q1063 404 1082 407"
    terrain=[path("M36 116l200-30 173 69 188-51 84-31m-566 420 267-96 215 34 148-44 264 81", "#e7e9e9",15),
             path("M482 69q-51 82 20 149t14 133q-42 69-7 152","#e3e8e8",33),
             path("M360 262H732","#d4d9d9",37),path("M360 262H732","#e6e9e9",31)]
    base=backdrop(sites,[(north,7,False),(south,7,False),(feeder,5,True),(to_work,5,True),(to_hosp,5,True)],terrain)
    stages=[
      ("旅客逐段安排接送与换乘", "旅客分别叫车、进站和换乘，各方式完成自己的站内作业。",
       [legend("站内作业",1010,AMBER)], [local(sites[i]) for i in (0,2,3)]+[
           labeling(117,82,"查询到站",AMBER),labeling(366,161,"自动检票",AMBER),labeling(735,160,"站台乘降",AMBER),
           icon("bus",250,186,GRAY,.6),icon("train",574,249,GRAY,.75),text(545,346,"旅客自行衔接各段")],
       [(177,108,"查询接驳班次","","旅客查询站点与班次，自行决定何时出发。"),(431,190,"自动检票","","闸机核验票证，本段出行记录由轨道系统管理。"),(796,191,"站台乘降","","站台设备保障上下车，旅客自行寻找下一段接驳。")]),
      ("通勤到岗与无障碍就医分别履约","两份出行委托分别预约座位、换乘和末端接送，分别核验到达。",
       [legend("通勤到岗",907,TEAL),legend("无障碍就医",1071,ROSE,True)],
       [group("work-trip",[track(north,TEAL),*[stop(x,251,TEAL) for x in (356,722)],stop(170,164,TEAL),finish(1063,149,TEAL),
          arrow(291,216,38,TEAL),arrow(603,251,0,TEAL),icon("train",529,246,TEAL,.84),labeling(259,152,"预约接驳",TEAL),labeling(965,126,"按时到岗",TEAL)]),
        group("care-trip",[track(south,ROSE,True),*[stop(x,272,ROSE,True) for x in (356,722)],stop(170,410,ROSE,True),finish(1063,407,ROSE,True),
          arrow(282,348,-48,ROSE),arrow(623,272,0,ROSE),icon("accessible",914,394,ROSE,.7),labeling(259,440,"无障碍上车",ROSE),labeling(984,379,"接送到院",ROSE)])],
       [(192,122,"委托到岗时限","个体出行服务智能体","将到岗时限或就医所需的无障碍条件转化为一份可核验的出行委托。"),
        (425,204,"预约座位和接驳车","客运网络动态重构引擎","在既定合作网络内，为该次行程分别落实座位、接驳车辆和可接受的等待时间。"),
        (815,350,"无障碍接续","人车站接续联锁装置","核验车辆到位、坡板和车门联动及乘客上车状态，确认本次接续已完成。")]),
      ("轨道到发、接驳班次与座位共同安排","东西两端旅客可使用共同的轨道与接驳运力。接驳站据到站客流分配车辆，余座和接驳时段反馈到行程。",
       [legend("联程运力",910,VIOLET),legend("接驳分流",1077,VIOLET,True)],
       [track(north,VIOLET),track(south,VIOLET,True),track(feeder,VIOLET),track(to_work,VIOLET),track(to_hosp,VIOLET,True),
        junction(365,261),junction(735,261),junction(918,325),arrow(577,251,0,VIOLET),arrow(854,296,28,VIOLET),
        arrow(981,225,-71,VIOLET),arrow(1030,381,37,VIOLET),icon("train",527,246,VIOLET,.86),icon("accessible",1033,405,VIOLET,.62),
        labeling(530,195,"跨线开放余座",VIOLET),labeling(847,476,"按到站客流调配接驳车",VIOLET)],
       [(435,216,"跨运营方开放座位","","不同运营方提供可承诺座位，旅客行程随可用运力更新。"),(964,296,"共同安排接驳班次","","共享接驳站根据到站客流安排班次，并为有无障碍需求的旅客预留适配车辆。"),(1037,222,"联程到达承诺","","轨道到发、道路通行条件与可用接驳运力共同决定可承诺的到达窗口。")])]
    return sites,base,stages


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


def task_stack(x, freight, stage):
    color = FREIGHT_TEAL if freight else PASSENGER_BLUE
    heading = "货运主体" if freight else "客运主体"
    labels = ("运力安排", "货物运输", "交付确认") if freight else ("行程安排", "载客运输", "到达确认")
    elements = [diagram_text(x+65, 157, heading, 19, DECISION_INK, 690)]
    if stage > 1:
        elements.append(box(x-6, 170, 142, 125, "#f4f9f8" if freight else "#f3f6fa", color, 9, 1.7))
    for i, label in enumerate(labels):
        y = 177 + 40*i
        active = stage > 1 or i == 1
        if i < 2:
            elements.append(pointer(f"M{x+65} {y+32}v6", color if stage > 1 else "#98a7b0",
                                    (x+65, y+38), 90))
        elements += [box(x, y, 130, 32, color if active else HUMAN_FILL,
                         color if active else HUMAN_EDGE, 5, 1.2),
                     diagram_text(x+65, y+22, label, 17, "white" if active else HUMAN_TEXT, 620)]
    return group("freight-task" if freight else "passenger-task", elements)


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


def detail(x,y,w,h,ix,iy,n,title,description,conditions):
    # Target the illustrated object itself. The information mark stays distinct from
    # the two numbers that indicate the negotiated crossing order in the third column.
    return (f'<g data-tech-id="traffic-intersection-{n}" data-tech-code="{n}" data-tech-category="近期研发对象" '
            f'data-tech-conditions="{conditions}" role="button" tabindex="0" aria-label="{escape(title)}">'
            f'<title>{escape(title)}</title><desc>{escape(description)}</desc>'
            + box(x,y,w,h,"transparent") + circle(ix,iy,7.8,"white","#657b8c",1.2)
            + diagram_text(ix,iy+4.5,"i",13,"#536979",680)+'</g>')


def draw_traffic():
    subtitles = ("交通作业自主执行", "交通任务自主履约", "交通秩序自主形成")
    headings = [diagram_text(i*480+240,43,stage,30,DECISION_INK,730)
                + diagram_text(i*480+240,73,subtitles[i],18,HUMAN_TEXT) for i,stage in enumerate(PHASES)]
    for x, label, color in [(480,"自主范围扩大",PASSENGER_BLUE),(960,"运行机制改变",FREIGHT_TEAL)]:
        headings += [diagram_text(x,32,label,17,color,660),
                     pointer(f"M{x-80} 48h160","#8899a5",(x+80,48))]
    elements = [box(0,0,1440,646,"white"),*headings,
                box(16,93,1408,32,"#eff3f5",radius=5),
                diagram_text(720,115,"公共规则与安全约束",17,"#516675",620)]
    for stage in (1,2,3):
        column = [task_stack(48,False,stage),task_stack(302,True,stage),
                  control_box(stage),crossing(stage)]
        if stage == 2:
            column += [
                detail(48,217,130,32,170,220,1,"车辆协同控制器","接收授权通行时窗，为本车生成可执行的速度和起步指令，反馈实际运行状态。","物理 信息 组织"),
                detail(128,320,224,39,352,320,2,"交通干预推演引擎","利用客货车流的到达状态，推演不同信号方案对排队和通行的影响，支撑路口自主调控。","信息 组织"),
                detail(165,397,43,47,174,405,3,"独立运行时安全控制器","校验冲突方向的放行状态及安全清空条件，执行互锁后切换信号。","物理 信息 规则")]
        caption = "信号控制通行" if stage < 3 else "协商时序 · 无信号协同通行"
        column.append(diagram_text(240,589,caption,19,FREIGHT_TEAL if stage==3 else HUMAN_TEXT,640))
        elements.append(f'<g data-stage="{stage}" transform="translate({480*(stage-1)} 0)">'
                        + ''.join(column) + '</g>')
    for x in (480,960):
        elements.append(path(f"M{x} 144v448","#d2dbe0",1.3,"4 7"))
    elements += [path("M16 607h1408","#d6dee3",1),
                 box(410,623,14,14,PASSENGER_BLUE,radius=2),box(428,623,14,14,FREIGHT_TEAL,radius=2),
                 diagram_text(452,636,"自主决策与执行",16,HUMAN_TEXT,540,"start"),
                 box(816,623,14,14,HUMAN_FILL,HUMAN_EDGE,2,1.2),
                 diagram_text(840,636,"人工组织与决策",16,HUMAN_TEXT,540,"start")]
    title = "交通组织的三个自主阶段"
    desc = ("同一路口的蓝色客运车辆从西向东行驶，青绿色货运车辆从南向北行驶。"
            "环节自主时只有载运环节自主执行。任务自主时客货分别履约，独立的交通调控系统用信号安排通行。"
            "体系自主时，客货主体在公共规则和安全约束下协商通行时序。图中示例为客车先行、货车随后。")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="646" viewBox="0 0 1440 646" '
           f'role="img" aria-label="{title}"><title>{title}</title><desc>{desc}</desc>{intersection_defs()}'
           '<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">'+''.join(elements)+'</g></svg>')
    (CONTENT/"images"/"traffic-intersection.svg").write_text(
        parseString(svg).documentElement.toprettyxml(indent="  "), encoding="utf-8")


def infrastructure():
    sites=[
      Site("bridge","桥面构件","bridge",153,173,151,209,False,1.50),Site("edge","边缘机房","server",499,160,499,193),
      Site("depot","养护工区","robot",866,164,871,197),Site("fleet","车队场站","depot",147,421,147,456),
      Site("power","配电站","power",536,384,534,418),Site("charge","枢纽充电站","charger",871,414,870,453),
      Site("exit","发车口","bus",1152,414,1157,453),Site("reserve","共享储能站","battery",1085,282,1126,315,True)]
    report="M152 171Q201 139 260 140H455Q480 140 499 155H849"
    work="M849 155L866 166Q903 192 881 223Q869 239 835 239H274Q217 239 173 192L154 174"
    fleet="M149 422H348Q377 422 397 436Q410 445 442 445H692Q717 445 744 427Q765 414 794 414H1148"
    power="M536 378Q549 341 590 341H735Q776 341 799 366L857 409"
    power_depot="M540 375Q574 292 642 277L774 250Q826 238 858 172"
    reserve="M864 165Q901 200 966 215L1039 235Q1067 242 1085 280Q1085 350 1012 376L884 413"
    edge="M498 158Q495 224 543 252L658 316Q705 341 735 341"
    terrain=[path("M15 98q90 0 161 63t134 83q88 35 71 72t-39 87q-12 42 36 96","#e1e7e8",46),
             path("M40 172H302","#d8dcdc",18),path("M40 169H302","#ebecec",11),
             path("M923 83l89 50 227 20m-223 273 140 60M39 311l147-41 131 10","#e3e6e6",12)]
    base=backdrop(sites,[(report,5,False),(work,9,False),(fleet,16,False),(power,5,False),
                          (power_depot,4,True),(reserve,4,True),(edge,4,True)],terrain)
    stages=[
      ("构件、机房与充电设备各自监测","桥面传感器、机房和充电设备分别提供本地状态，由养护和场站人员安排后续作业。",
       [legend("设备本地作业",990,AMBER)],[local(sites[i]) for i in (0,1,5)]+[
        labeling(147,82,"材料应变检测",AMBER),labeling(496,76,"机房状态监测",AMBER),labeling(867,325,"充电桩自检",AMBER)],
       [(219,108,"自感知材料检测","","嵌入式传感部件采集桥面构件的局部应变与状态。"),(556,102,"机房设备监测","","边缘机房独立监测设备负载与通信状态。"),(932,352,"充电设备自检","","充电设备核验可用状态，车队人员安排车辆和补能次序。")]),
      ("桥面按工单养护，车队按班次补能","桥面检测经边缘诊断形成工单，作业装备返回桥面更换构件并验收。车队另行预约充电，达到发车所需电量后离站。",
       [legend("桥面养护",910,TEAL),legend("车队补能",1071,ROSE,True)],
       [group("bridge-work",[track(report,TEAL),track(work,TEAL),stop(499,155,TEAL),stop(849,155,TEAL),finish(198,212,TEAL),
           arrow(360,140,0,TEAL),arrow(663,155,0,TEAL),arrow(455,239,180,TEAL),
           labeling(354,116,"回传构件状态",TEAL),labeling(670,122,"诊断派工",TEAL),labeling(528,268,"更换构件后复检",TEAL)]),
        group("fleet-energy",[track(fleet,ROSE,True),path(power,ROSE,3,"4 6"),stop(149,422,ROSE,True),stop(871,414,ROSE,True),finish(1111,414,ROSE,True),
          arrow(369,427,18,ROSE),arrow(951,414,0,ROSE),labeling(302,389,"预约补能",ROSE),labeling(990,378,"电量达标发车",ROSE)])],
       [(225,122,"构件状态感知","自感知可更换桥面构件","嵌入式传感提供状态，模块化接口支持按检测结果实施更换。"),
        (925,352,"充电与发车窗口","算网能保障智能体","为这次车队任务落实桩位、可用功率和补能时段，以现场传回的电量核验交付。"),
        (918,121,"工区领单、返回桥面作业","自主巡检维护机器人","定位缺陷，执行限定范围内的检测与维护作业，记录复检结果。")]),
      ("养护与补能按通行、发车窗口调配资源","边缘算力与储能在养护工区和充电站之间调配。桥面可通行时段与车辆出车窗口共同约束保障任务。",
       [legend("作业与供给",886,VIOLET),legend("资源调配",1069,VIOLET,True)],
       [track(report,VIOLET),track(work,VIOLET),track(fleet,VIOLET),track(power,VIOLET,True),track(power_depot,VIOLET,True),
        track(reserve,VIOLET,True),path(edge,VIOLET,3.5,"5 6"),junction(536,378),junction(865,166),junction(871,414),junction(1085,280),
        arrow(604,155,0,VIOLET),arrow(676,270,-13,VIOLET),arrow(996,223,196,VIOLET),arrow(1005,380,162,VIOLET),
        labeling(686,108,"按通行窗口安排养护",VIOLET),labeling(668,317,"算力按需分配",VIOLET),labeling(986,493,"储能支援工区与充电站",VIOLET)],
       [(300,211,"设施状态约束通行与作业窗口","","桥面可用容量进入运输和养护安排，工区与车队据此确认可用时窗。"),(1030,268,"跨站储能供给","","储能运营方根据发车需求和工区用能安排分时供电。"),(596,285,"跨网服务保障","","算力、通信和供能运营方共同落实资源承诺，随可用容量调整供给。")])]
    return sites,base,stages


SCENES={"passenger":("客运",passenger),"infrastructure":("交通设施",infrastructure)}


def generate():
    draw_traffic()
    for key,(name,make_scene) in SCENES.items():
        sites,base,stages=make_scene()
        for number,(heading,description,keys,drawing,points) in enumerate(stages,1):
            title=f"{name} · {PHASES[number-1]}"
            body=[base, text(33,46,heading,30,INK,720,"start"),*keys,*drawing]
            if number==3:
                body.extend(icon(s.symbol,s.x,s.y-6,VIOLET,s.scale) for s in sites)
            body.extend(place_names(sites,number))
            body.extend(point(key,number,i,*values) for i,values in enumerate(points,1))
            markup=''.join(body)
            defs=''.join(f'<g id="{k}">{v}</g>' for k,v in ICONS.items() if f'href="#{k}"' in markup)
            svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="550" viewBox="0 0 1280 550" role="img" aria-label="{title}">'
                 f'<title>{title}</title><desc>{escape(description)}</desc><defs>{defs}</defs>'
                 f'<g font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">{markup}</g></svg>')
            (CONTENT/"images"/f"{key}-stage-{number}.svg").write_text(parseString(svg).documentElement.toprettyxml(indent="  "),encoding="utf-8")


if __name__=="__main__":
    generate()
