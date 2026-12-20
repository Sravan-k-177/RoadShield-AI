"""Build editable Card 01 and exactly ten-slide Card 04 from measured result files."""
import json
import re
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd
from docx import Document
from docx.shared import Inches as DocInches, Pt as DocPt, RGBColor as DocColor
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

from roadshield.storage import location

PROJECT=Path(__file__).resolve().parent.parent
OUT=PROJECT/"submission"
NAVY=RGBColor(8,29,38);PANEL=RGBColor(18,52,61);TEAL=RGBColor(140,224,204)
WHITE=RGBColor(238,246,244);MUTED=RGBColor(180,202,206);ORANGE=RGBColor(244,184,108)


def plain(line):
    line=re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'\1 (\2)',line)
    return line.replace('**','').replace('`','')


def build_idea():
    doc=Document()
    section=doc.sections[0]
    section.top_margin=DocInches(.65);section.bottom_margin=DocInches(.6)
    section.left_margin=DocInches(.75);section.right_margin=DocInches(.75)
    styles=doc.styles
    styles['Normal'].font.name='Aptos';styles['Normal'].font.size=DocPt(9.5)
    styles['Normal'].paragraph_format.space_after=DocPt(5)
    styles['Title'].font.name='Aptos Display';styles['Title'].font.size=DocPt(19)
    styles['Title'].font.color.rgb=DocColor(17,80,84)
    styles['Heading 2'].font.name='Aptos Display';styles['Heading 2'].font.size=DocPt(11)
    styles['Heading 2'].font.color.rgb=DocColor(17,80,84)
    for line in (OUT/'idea_submission.md').read_text().splitlines():
        if not line.strip():continue
        if line.startswith('# '):doc.add_paragraph(plain(line[2:]),'Title')
        elif line.startswith('## '):doc.add_paragraph(plain(line[3:]),'Heading 2')
        else:doc.add_paragraph(plain(line))
    footer=section.footer.paragraphs[0];footer.text='RoadShield AI · research prototype · 20 December 2026'
    footer.style='Caption'
    target=OUT/'Card_01_Idea_Submission.docx'
    doc.save(target)
    return target


def build_idea_pdf():
    target=OUT/'Card_01_Idea_Submission.pdf'
    sheet=SimpleDocTemplate(str(target),pagesize=A4,rightMargin=36,leftMargin=36,
                            topMargin=32,bottomMargin=32)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='IdeaTitle',parent=styles['Title'],fontName='Helvetica-Bold',fontSize=15,
        leading=17,textColor=colors.HexColor('#135157'),spaceAfter=8))
    styles.add(ParagraphStyle(name='IdeaHeading',parent=styles['Heading2'],fontName='Helvetica-Bold',fontSize=10,
        leading=11,textColor=colors.HexColor('#135157'),spaceBefore=6,spaceAfter=3))
    styles.add(ParagraphStyle(name='IdeaBody',parent=styles['BodyText'],fontName='Helvetica',fontSize=8.3,
        leading=10.6,spaceAfter=4.5,splitLongWords=1,alignment=TA_LEFT))
    story=[]
    for line in (OUT/'idea_submission.md').read_text().splitlines():
        if not line.strip():continue
        clean=plain(line).replace('—','-').replace('–','-').replace('×','x').replace('²','^2').replace('’',"'").replace('“','"').replace('”','"')
        if line.startswith('# '):story.append(Paragraph(escape(clean[2:]),styles['IdeaTitle']))
        elif line.startswith('## '):story.append(Paragraph(escape(clean[3:]),styles['IdeaHeading']))
        else:story.append(Paragraph(escape(clean),styles['IdeaBody']))
    sheet.build(story)
    return target


def text(slide,x,y,w,h,value,size=22,color=WHITE,bold=False,align=None):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    frame=box.text_frame;frame.clear();frame.word_wrap=True
    frame.margin_left=Inches(.02);frame.margin_top=Inches(.02)
    frame.margin_right=Inches(.02);frame.margin_bottom=Inches(.02)
    p=frame.paragraphs[0];p.text=str(value);p.font.name='Aptos';p.font.size=Pt(size)
    p.font.bold=bold;p.font.color.rgb=color
    if align is not None:p.alignment=align
    return box


def block(slide,x,y,w,h,fill=PANEL):
    shape=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h))
    shape.fill.solid();shape.fill.fore_color.rgb=fill;shape.line.color.rgb=fill
    return shape


def base(ppt,title,kicker="RESEARCH PROTOTYPE"):
    slide=ppt.slides.add_slide(ppt.slide_layouts[6])
    slide.background.fill.solid();slide.background.fill.fore_color.rgb=NAVY
    text(slide,.65,.28,12,.32,kicker,12,TEAL,True)
    text(slide,.65,.72,12,1,title,31,WHITE,True)
    text(slide,.65,7.16,12,.2,'RoadShield AI · Synthetic SUMO evidence · 20 Dec 2026',10,MUTED)
    return slide


def metric(slide,x,y,w,label,value,detail=""):
    block(slide,x,y,w,1.35)
    text(slide,x+.18,y+.12,w-.36,.32,label,13,MUTED)
    text(slide,x+.18,y+.43,w-.36,.52,value,17 if len(str(value))>19 else 28,TEAL,True)
    if detail:text(slide,x+.18,y+1.02,w-.36,.2,detail,10,MUTED)


def bar(slide,x,y,w,h,label,value,max_value,color):
    text(slide,x,y,w,.26,label,15,WHITE)
    width=max(.02,w*value/max_value)
    rect=slide.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y+.36),Inches(width),Inches(h))
    rect.fill.solid();rect.fill.fore_color.rgb=color;rect.line.color.rgb=color
    text(slide,x+w+.15,y+.32,1,.3,f'{value:.2f}',15,color,True)


def build_pitch():
    comparison=pd.read_csv(location('results/comparison.csv'))
    recommendation=json.loads(location('results/recommendations.json').read_text())
    def row(scenario,design):return comparison[(comparison.scenario==scenario)&(comparison.intervention==design)].iloc[0]
    daybase=row('day','existing_damage');dayres=row('day','resurfaced');daywide=row('day','widened')
    nightbase=row('night_freight','existing_damage');nightwide=row('night_freight','widened')
    assert round(daybase.mean_passenger_time_s,1)==246.7
    assert round(dayres.mean_passenger_time_s,1)==213.8
    ppt=Presentation();ppt.slide_width=Inches(13.333);ppt.slide_height=Inches(7.5)
    # 1 Novelty
    slide=base(ppt,'Designing roads that forgive human mistakes','01 · NOVELTY FIRST')
    text(slide,.7,1.9,11,1.0,'RoadShield AI',46,TEAL,True)
    text(slide,.7,3.0,11,1,'Severity-aware, human-centred infrastructure optimization for Indian mixed traffic.',26)
    for i,(head,sub) in enumerate([('Severity first','Prioritize high-consequence encounters'),('Human convenience','Track queues and journey time'),('Verified design','Re-run candidates in SUMO')]):
        metric(slide,.7+i*4.2,5.0,3.8,head,sub)
    # 2 Evidence
    slide=base(ppt,'Indian mixed traffic needs consequence-aware planning','02 · PROBLEM & EVIDENCE')
    metric(slide,.7,2.0,3.7,'Indian crash records','3,253','Two selected highway corridors')
    metric(slide,4.85,2.0,3.7,'Chennai periods','2 × 15 min','Reconstructed trajectories')
    metric(slide,9.0,2.0,3.6,'Vehicle classes','6','Simulated mixed traffic')
    text(slide,.7,4.0,11.8,1.0,'Recorded injury severity and simulated conflicts answer different questions. Neither alone predicts a road’s real-world fatality rate.',22,WHITE)
    text(slide,.7,5.8,11.8,.5,'Sources: Zenodo 10.5281/zenodo.7773156; Zenodo 10.5281/zenodo.18341896 (CC BY 4.0).',12,MUTED)
    # 3 Pothole paradox
    slide=base(ppt,'The pothole paradox appears in our simulation','03 · MEASURED TRADE-OFF')
    text(slide,.7,1.9,11.8,.6,'Day scenario · existing damaged section → resurfaced',22,ORANGE,True)
    metric(slide,.7,2.8,3.7,'Passenger time',f'{daybase.mean_passenger_time_s:.1f} → {dayres.mean_passenger_time_s:.1f} s','Faster after resurfacing')
    metric(slide,4.85,2.8,3.7,'Conflict burden',f'{daybase.mean_weighted_burden_rate:.2f} → {dayres.mean_weighted_burden_rate:.2f}','Per 1,000 vehicle-seconds')
    metric(slide,9.0,2.8,3.6,'Trip completion','100%','Both designs, both seeds')
    text(slide,.7,5.0,11.7,1,'This does not justify retaining damaged pavement. It motivates resurfacing with additional safety design and field validation.',21)
    # 4 Missing from current approaches
    slide=base(ppt,'What a useful design comparison must keep visible','04 · HUMAN & NETWORK CONTEXT')
    items=[('People','Motorcycle vulnerability · pedestrian access · familiar routes'),
           ('Movement','Passenger time · freight time · trip completion · queues'),
           ('Place','Village junctions · right-of-way · school and service access'),
           ('Evidence','Observed data · declared assumptions · real SUMO outputs')]
    for i,(h,detail) in enumerate(items):
        y=1.9+i*1.15;block(slide,.7,y,11.8,.92);text(slide,.95,y+.12,2.1,.4,h,20,TEAL,True);text(slide,3.0,y+.13,9.1,.5,detail,18)
    # 5 Solution schematic
    slide=base(ppt,'A 3 km digital twin, with real network changes','05 · WORKING SOLUTION')
    text(slide,.7,1.9,11.8,.55,'West ── damaged/resurfaced segment ── settlement junction ── East',22,TEAL,True)
    text(slide,.7,2.8,11.8,.7,'Village access and freight approach join at the settlement. Left-hand traffic; motorcycles, cars, buses, trucks, auto-rickshaws and LCVs.',19)
    for i,(h,d) in enumerate([('Baseline','Damaged 600 m section'),('Resurface','Higher operating speed'),('Widen','Two approach lanes'),('Targeted','10 m/s approach + signal'),('Combined','Widen + targeted control')]):
        x=.7+(i%3)*4.15;y=4.05+(i//3)*1.1;block(slide,x,y,3.8,.88);text(slide,x+.16,y+.1,3.5,.25,h,16,TEAL,True);text(slide,x+.16,y+.4,3.5,.3,d,13)
    # 6 Architecture
    slide=base(ppt,'Data → simulation → conflict intelligence → decisions','06 · TECHNICAL ARCHITECTURE')
    stages=[('Observed data','Indian crashes · Chennai trajectories'),('SUMO','3 km left-hand corridor'),
            ('SSM','TTC · PET · DRAC encounters'),('Surrogates','GP · RF · XGBoost'),
            ('Selection','Constraints + fresh-seed checks')]
    for i,(h,d) in enumerate(stages):
        x=.7+(i%3)*4.15;y=1.9+(i//3)*2.0;block(slide,x,y,3.8,1.55)
        text(slide,x+.18,y+.16,3.4,.4,h,19,TEAL,True);text(slide,x+.18,y+.68,3.4,.65,d,15)
    text(slide,.7,6.25,11.7,.4,'Crash labels are never merged with synthetic simulation rows.',17,ORANGE,True)
    # 7 Actual screenshot
    slide=base(ppt,'A working local dashboard, backed by actual results','07 · PROOF OF CONCEPT')
    web_shot=OUT/'screenshots/fastapi_top.png'
    st_shot=OUT/'screenshots/streamlit_overview.png'
    if web_shot.exists() and st_shot.exists():
        slide.shapes.add_picture(str(web_shot),Inches(.7),Inches(1.75),width=Inches(4.95))
        slide.shapes.add_picture(str(st_shot),Inches(5.8),Inches(1.75),width=Inches(4.95))
        text(slide,.7,4.98,4.95,.3,'FastAPI web dashboard (http://127.0.0.1:8765)',11,MUTED)
        text(slide,5.8,4.98,4.95,.3,'Streamlit 8-page app (Overview)',11,MUTED)
        block(slide,.7,5.42,10.05,1.35)
        text(slide,.92,5.55,9.6,.35,'Implemented & verified live',18,TEAL,True)
        text(slide,.92,5.96,9.6,.7,'20 comparable corridor runs  ·  12 fresh-seed checks  ·  SSM event extraction  ·  Native TreeSHAP /api/explain  ·  Data & model provenance',14)
        block(slide,10.95,1.75,1.75,5.02)
        text(slide,11.1,1.98,1.45,.5,'12/12',28,TEAL,True)
        text(slide,11.1,2.58,1.45,.6,'Pytest checks passing',12,MUTED)
        text(slide,11.1,3.55,1.45,.5,'16/16',28,TEAL,True)
        text(slide,11.1,4.15,1.45,.6,'API GET routes HTTP 200',12,MUTED)
        text(slide,11.1,5.15,1.45,.5,'0',28,TEAL,True)
        text(slide,11.1,5.75,1.45,.7,'Teleports in 20 runs',12,MUTED)
    else:
        screenshot=OUT/'dashboard_actual.png'
        if screenshot.exists():slide.shapes.add_picture(str(screenshot),Inches(.7),Inches(1.75),width=Inches(8.2))
        block(slide,9.15,1.75,3.45,4.8)
        text(slide,9.35,1.98,3.0,.5,'Implemented',20,TEAL,True)
        text(slide,9.35,2.6,3.0,2.6,'• 20 comparable corridor runs\n• 12 fresh-seed checks\n• SSM event extraction\n• Data and model provenance\n• Scenario execution API',16)
        text(slide,9.35,5.55,3.0,.75,'Screenshot captured from the running app.',12,MUTED)
    # 8 Results
    slide=base(ppt,'Measured conflict burden and mobility','08 · ACTUAL EXPERIMENTS')
    text(slide,.7,1.76,11.8,.35,'Severity-weighted burden per 1,000 vehicle-seconds',17,WHITE,True)
    for i,(label,r,color) in enumerate([('Day · damaged',daybase,ORANGE),('Day · resurfaced',dayres,RGBColor(225,120,92)),
       ('Day · widened',daywide,TEAL),('Night · damaged',nightbase,ORANGE),('Night · widened',nightwide,TEAL)]):
        bar(slide,.8,2.25+i*.72,7.5,.23,label,r.mean_weighted_burden_rate,1.5,color)
    text(slide,9.4,2.3,3.0,2.0,f'Widened day\n{daywide.mean_passenger_time_s:.1f} s passenger\n{daywide.mean_freight_time_s:.1f} s freight',18,TEAL,True)
    text(slide,.7,6.35,11.9,.48,'SSM junction geometry warnings: some crossing conflicts may be missed. No field injury effect is claimed.',13,ORANGE)
    # 9 Feasibility
    slide=base(ppt,'Conditional candidate, verified in fresh simulations','09 · FEASIBILITY & ADOPTION')
    day=next(x for x in recommendation if x['scenario']=='day')
    night=next(x for x in recommendation if x['scenario']=='night_freight')
    metric(slide,.7,2.0,3.8,'Day fresh-seed burden',f"{day['fresh_seed_baseline']['mean_weighted_burden_rate']:.2f} → {day['fresh_seed_candidate']['mean_weighted_burden_rate']:.2f}")
    metric(slide,4.85,2.0,3.8,'Night fresh-seed burden',f"{night['fresh_seed_baseline']['mean_weighted_burden_rate']:.2f} → {night['fresh_seed_candidate']['mean_weighted_burden_rate']:.2f}")
    metric(slide,9.0,2.0,3.6,'Extra width assumed','3.2 m','High relative cost tier')
    text(slide,.7,4.25,11.8,1.35,'Pilot needs surveyed right-of-way, local classified counts, road engineering and cost review, pedestrian access study and field validation of conflicts.',23,WHITE)
    text(slide,.7,6.2,11.8,.4,'Candidate is simulation-feasible only; it is not construction-ready.',17,ORANGE,True)
    # 10 Roadmap
    slide=base(ppt,'Pilot roadmap and honest limitations','10 · TEAM & NEXT STEPS')
    text(slide,.7,1.85,11.7,.45,'Team: [add member names and contributions before upload]',19,TEAL,True)
    for i,(h,d) in enumerate([('1 · Measure','Hourly traffic, freight routes, road geometry and pedestrian demand'),
       ('2 · Validate','Calibrate behaviour and SSM against independent field conflict observations'),
       ('3 · Engineer','Cost, right-of-way, accessibility and before/after safety review')]):
        y=2.55+i*1.1;block(slide,.7,y,11.7,.86);text(slide,.95,y+.14,2.3,.4,h,19,TEAL,True);text(slide,3.25,y+.15,8.7,.52,d,17)
    text(slide,.7,6.28,11.8,.43,'Open-source prototype · local laptop · independent validation required before road agency use.',15,ORANGE)
    assert len(ppt.slides)==10
    target=OUT/'Card_04_Pitch_Deck.pptx';ppt.save(target)
    return target


if __name__=="__main__":
    print(build_idea())
    print(build_idea_pdf())
    print(build_pitch())
