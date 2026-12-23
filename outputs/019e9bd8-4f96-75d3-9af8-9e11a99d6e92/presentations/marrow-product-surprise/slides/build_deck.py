from __future__ import annotations

import html
import os
import zipfile
from pathlib import Path
from datetime import datetime

OUT = Path('/Users/harshticku/Desktop/ai-for-good/ai-for-good/outputs/019e9bd8-4f96-75d3-9af8-9e11a99d6e92/presentations/marrow-product-surprise/output/Marrow-Product-Checkpoint.pptx')
OUT.parent.mkdir(parents=True, exist_ok=True)

SLIDE_W = 12192000
SLIDE_H = 6858000

def emu(x: float) -> int:
    return int(round(x * 914400))

def esc(s: str) -> str:
    return html.escape(s, quote=False)

COLORS = {
    'cream': 'FBF4EC',
    'cream2': 'FFF9F1',
    'marrow': 'BB2B29',
    'marrow_dark': '2A0F0E',
    'ink': '2B1716',
    'muted': '7A6461',
    'line': 'E9D7CD',
    'pink': 'F7D8D3',
    'green': '1C8A58',
    'amber': 'B97816',
    'white': 'FFFFFF',
}

slides: list[str] = []
shape_id = 1

def next_id() -> int:
    global shape_id
    shape_id += 1
    return shape_id

def solid_fill(color: str) -> str:
    return f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'

def no_line() -> str:
    return '<a:ln><a:noFill/></a:ln>'

def line(color='E9D7CD', width=1) -> str:
    return f'<a:ln w="{int(width*12700)}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill></a:ln>'

def shape(x, y, w, h, fill=None, geom='rect', ln=None, radius=False) -> str:
    sid = next_id()
    fill_xml = '<a:noFill/>' if fill is None else solid_fill(fill)
    ln_xml = no_line() if ln is None else ln
    geom_name = 'roundRect' if radius else geom
    return f'''
    <p:sp>
      <p:nvSpPr><p:cNvPr id="{sid}" name="Shape {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
      <p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm><a:prstGeom prst="{geom_name}"><a:avLst/></a:prstGeom>{fill_xml}{ln_xml}</p:spPr>
      <p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody>
    </p:sp>'''

def text_box(x, y, w, h, text, size=18, color='2B1716', bold=False, italic=False, font='Aptos', align='l', valign='top', line_spacing=None) -> str:
    sid = next_id()
    paras = text.split('\n')
    p_xml = []
    anchor = {'top': 't', 'middle': 'ctr', 'bottom': 'b'}.get(valign, 't')
    for para in paras:
        runs = []
        # simple inline red emphasis with [[...]]
        parts = []
        remaining = para
        while '[[' in remaining and ']]' in remaining:
            before, rest = remaining.split('[[', 1)
            emph, remaining = rest.split(']]', 1)
            if before:
                parts.append((before, color, bold, italic))
            parts.append((emph, COLORS['marrow'], True, italic))
        if remaining:
            parts.append((remaining, color, bold, italic))
        if not parts:
            parts = [('', color, bold, italic)]
        for segment, seg_color, seg_bold, seg_italic in parts:
            b = ' b="1"' if seg_bold else ''
            it = ' i="1"' if seg_italic else ''
            runs.append(f'<a:r><a:rPr lang="en-US" sz="{int(size*100)}"{b}{it}><a:solidFill><a:srgbClr val="{seg_color}"/></a:solidFill><a:latin typeface="{font}"/></a:rPr><a:t>{esc(segment)}</a:t></a:r>')
        spc = f'<a:lnSpc><a:spcPct val="{int(line_spacing*1000)}"/></a:lnSpc>' if line_spacing else ''
        p_xml.append(f'<a:p><a:pPr algn="{align}">{spc}</a:pPr>{"".join(runs)}</a:p>')
    return f'''
    <p:sp>
      <p:nvSpPr><p:cNvPr id="{sid}" name="Text {sid}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
      <p:spPr><a:xfrm><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/>{no_line()}</p:spPr>
      <p:txBody><a:bodyPr wrap="square" anchor="{anchor}"><a:spAutoFit/></a:bodyPr><a:lstStyle/>{''.join(p_xml)}</p:txBody>
    </p:sp>'''

def footer(n, section='MARROW · TEAM FLUX'):
    return text_box(0.58, 7.12, 5.8, 0.18, section, size=6.5, color='9B7C76', bold=True, font='Aptos') + text_box(12.05, 7.12, 0.85, 0.18, f'{n:02d} / 12', size=6.5, color='9B7C76', bold=True, align='r')

def title(label, heading, sub='', n=1, dark=False):
    if dark:
        return (
            text_box(0.55, 0.35, 3.8, 0.2, label.upper(), size=7, color='D98274', bold=True) +
            text_box(0.55, 1.42, 7.2, 1.15, heading, size=34, color='FFFFFF', font='Georgia') +
            (text_box(0.58, 2.72, 8.8, 0.65, sub, size=12.5, color='DECAC4', line_spacing=118) if sub else '')
        )
    return (
        text_box(0.55, 0.33, 3.9, 0.2, label.upper(), size=7, color='BB2B29', bold=True) +
        text_box(0.55, 0.72, 7.4, 0.72, heading, size=27, color='2B1716', font='Georgia') +
        (text_box(0.58, 1.52, 8.8, 0.55, sub, size=11.5, color='6F5550', line_spacing=118) if sub else '')
    )

def card(x,y,w,h,heading,body,accent=False):
    fill = COLORS['marrow_dark'] if accent else COLORS['cream2']
    head_color = COLORS['white'] if accent else COLORS['ink']
    body_color = 'E8D8D1' if accent else COLORS['muted']
    return shape(x,y,w,h,fill=fill,ln=line('D9BEB6' if not accent else '5F2D2A',1),radius=True) + text_box(x+0.18,y+0.18,w-0.36,0.28,heading,size=12,color=head_color,bold=True) + text_box(x+0.18,y+0.58,w-0.36,h-0.75,body,size=9.1,color=body_color,line_spacing=112)

def pill(x,y,text,fill='F7D8D3',color='BB2B29',w=None):
    width = w or max(1.1, 0.11*len(text)+0.45)
    return shape(x,y,width,0.28,fill=fill,ln=None,radius=True)+text_box(x+0.12,y+0.065,width-0.24,0.12,text,size=7.5,color=color,bold=True,align='c')

def slide_xml(content, bg='FBF4EC'):
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld><p:bg><p:bgPr>{solid_fill(bg)}<a:effectLst/></p:bgPr></p:bg><p:spTree>
    <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
    <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
    {content}
  </p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>'''

# Slide 1
content = shape(0,0,13.333,7.5,fill=COLORS['marrow_dark'])
content += shape(7.7,0.6,4.9,5.8,fill='3A1514',ln=None,radius=True)
content += title('AI for Good 2.0 · Blood Warriors', 'Marrow\nThe Living Blood Network', 'A product that turns predictable thalassemia blood demand into planned care, donor continuity, and a moment donors actually want to share.', 1, dark=True)
content += pill(0.6,4.02,'Predictive demand',fill='54201E',color='F5C9C1',w=1.55)+pill(2.3,4.02,'Explainable ranking',fill='54201E',color='F5C9C1',w=1.75)+pill(4.2,4.02,'Saathi memory',fill='54201E',color='F5C9C1',w=1.35)
content += text_box(0.58,6.86,4.0,0.2,'TEAM FLUX · VASU PARASHAR · HARSH TICKU',size=7,color='D98274',bold=True)
content += text_box(8.28,2.05,3.45,0.22,'THE SURPRISE LOOP',size=8,color='D98274',bold=True,align='c')
content += shape(8.45,2.45,3.05,2.3,fill='1B1B1B',ln=line('68403A'),radius=True)
content += text_box(8.75,2.75,2.45,0.32,'You kept Aarav in school this week.',size=16,color='FFFFFF',bold=True,font='Georgia',align='c')
content += text_box(8.82,3.42,2.3,0.35,'1 donation · 3 transfusion days · 1 family reassured',size=10,color='F1DAD4',align='c')
content += pill(9.05,4.05,'Share impact card',fill='BB2B29',color='FFFFFF',w=1.7)
slides.append(slide_xml(content, COLORS['marrow_dark']))

# Slide 2
content = title('Starting point', 'We opened Blood Warriors and first saw a service, not an obvious SDS project.', 'The website showed a strong volunteer operation. The first question was: where is the software/data science leverage?',2)
content += card(0.65,2.15,3.65,2.55,'What was visible','Blood donation requests, volunteer coordination, a bridge model, and the emotional urgency of thalassemia care.')
content += card(4.75,2.15,3.65,2.55,'What was not obvious','No immediate “build an ML model” moment. No big flashy data product sitting on the surface.')
content += card(8.85,2.15,3.65,2.55,'The product opening','The hidden system was not the website. It was the repeated cycle behind every transfusion.')
content += text_box(0.75,5.3,11.9,0.58,'Our reframing: if the same children need blood every 2–4 weeks, this is not random crisis demand. It is a predictable operating rhythm waiting for software.',size=18,color=COLORS['ink'],font='Georgia',align='c')
content += footer(2,'01 · HOW WE FOUND THE SCOPE')
slides.append(slide_xml(content))

# Slide 3
content = title('The hidden SDS scope', 'The problem was not donor discovery. It was continuity.', 'The strongest scope appeared when we looked past the donation page and asked what repeats every cycle.')
content += card(0.7,2.0,2.75,2.15,'1 · Recurring demand','A thalassemia patient does not need blood once. They need it rhythmically for life.')
content += card(3.72,2.0,2.75,2.15,'2 · Coordinator memory','Who came last time, who refused, who is eligible, who needs a softer ask — mostly lives in a human head.')
content += card(6.74,2.0,2.75,2.15,'3 · Donor fatigue','A “no” is usually not permanent. Fever, travel, fear, work pressure and trust issues need different follow-ups.')
content += card(9.76,2.0,2.75,2.15,'4 · Lost goodwill','After donation, the donor disappears into silence. The emotional reward loop is broken.')
content += shape(0.82,5.08,11.7,0.9,fill='2A0F0E',ln=None,radius=True)
content += text_box(1.08,5.28,11.1,0.36,'So Marrow is not “another donor website.” It is an operating system for repeated blood cycles.',size=18,color='FFFFFF',font='Georgia',align='c')
content += footer(3,'02 · PRODUCT REFRAME')
slides.append(slide_xml(content))

# Slide 4
content = title('Product thesis', 'From reactive SOS to planned care.', 'We convert a panic loop into a product loop: forecast, rank, reach, confirm, reassure, remember.')
# loop diagram
cx, cy = 6.65, 4.0
steps=[('Forecast','who is due'),('Rank','who will show up'),('Reach','right language'),('Confirm','close the cycle'),('Reassure','family before panic'),('Remember','refusal + impact')]
positions=[(1.0,2.45),(3.1,4.8),(5.65,2.45),(7.95,4.8),(10.0,2.45),(5.45,5.75)]
for i,(step,sub) in enumerate(steps):
    x,y=positions[i]
    content += shape(x,y,1.75,0.9,fill='FFF9F1',ln=line('E0C8BF'),radius=True)
    content += text_box(x+0.12,y+0.16,1.5,0.18,step,size=12,color='BB2B29',bold=True,align='c')
    content += text_box(x+0.12,y+0.45,1.5,0.15,sub,size=7.5,color='7A6461',align='c')
content += shape(5.23,3.62,2.85,0.78,fill='BB2B29',ln=None,radius=True)
content += text_box(5.38,3.84,2.55,0.18,'Living Blood Network',size=15,color='FFFFFF',bold=True,align='c')
content += footer(4,'03 · PRODUCT LOOP')
slides.append(slide_xml(content))

# Slide 5
content = title('What we have built', 'Checkpoint: product surface + real-data backend loop.', 'The deployed frontend shows the role experience; the backend already forecasts and ranks on the real CSV locally.')
content += card(0.7,2.0,3.55,2.55,'Frontend live on Amplify','Home, Coordinator, Donor, and Family routes are deployed. The jury can see the product, not just code.')
content += card(4.9,2.0,3.55,2.55,'Forecast + ranking backend','The backend reads the dataset, finds upcoming patient demand, and returns ranked donors with score breakdowns.',accent=True)
content += card(9.1,2.0,3.55,2.55,'AWS connection prepared','DynamoDB table scripts, loader, local API wrapper, and API contract are ready for the live integration step.')
content += text_box(0.8,5.2,11.7,0.42,'Important checkpoint honesty: the deployed frontend is currently mock-backed; the real data loop works locally and is being moved to DynamoDB + Lambda/API Gateway.',size=12,color='6F5550',align='c')
content += footer(5,'04 · CURRENT BUILD')
slides.append(slide_xml(content))

# Slide 6
content = title('Feature 1 · Forecast', 'The system knows who will need blood next.', 'This is deterministic and explainable: expected next date when present, otherwise last transfusion + cycle frequency.')
content += shape(0.85,2.1,5.25,2.8,fill='FFF9F1',ln=line('E6D1C7'),radius=True)
content += text_box(1.1,2.35,4.7,0.36,'Patient cycle record',size=15,color='2B1716',bold=True)
content += text_box(1.1,2.92,4.65,1.15,'last_transfusion_date = 2025-08-01\nfrequency_in_days = 18\nexpected_next_transfusion_date = 2025-08-19',size=13,color='6F5550')
content += shape(6.45,3.12,1.0,0.18,fill='BB2B29')
content += text_box(6.22,2.7,1.5,0.22,'becomes',size=9,color='BB2B29',bold=True,align='c')
content += shape(8.0,2.1,4.45,2.8,fill='2A0F0E',ln=None,radius=True)
content += text_box(8.3,2.42,3.85,0.36,'Upcoming demand item',size=15,color='FFFFFF',bold=True)
content += text_box(8.3,3.05,3.65,1.15,'Next needed: 2025-08-19\nDue in: 2 days\nConfidence: high\nWorry score: 0.86',size=13,color='E8D8D1')
content += text_box(0.9,5.45,11.4,0.45,'Jury line: “We are not waiting for the family’s emergency call. We create the demand list before panic starts.”',size=15,color='2B1716',font='Georgia',align='c')
content += footer(6,'05 · FORECASTING')
slides.append(slide_xml(content))

# Slide 7
content = title('Feature 2 · Donor ranking', 'The system recommends donors and explains why.', 'A coordinator should never have to trust a black box in a care workflow.')
headers=[('Compatibility','right blood group'),('Eligibility','safe to donate'),('Responsiveness','will show up'),('Distance','can reach fast'),('Recency','not over-tapped')]
for i,(h,b) in enumerate(headers):
    x=0.65+i*2.52
    content += shape(x,2.02,2.2,1.25,fill='FFF9F1',ln=line('E6D1C7'),radius=True)
    content += text_box(x+0.12,2.24,1.96,0.22,h,size=11,color='BB2B29',bold=True,align='c')
    content += text_box(x+0.14,2.64,1.9,0.18,b,size=8,color='7A6461',align='c')
content += shape(1.1,4.2,11.1,1.35,fill='2A0F0E',ln=None,radius=True)
content += text_box(1.4,4.43,2.2,0.35,'Donor score',size=17,color='FFFFFF',font='Georgia')
content += text_box(3.8,4.42,7.8,0.48,'✓ eligible · 91% responsive · 4.2 km away · last donation 84d ago · compatible blood group',size=16,color='F0D9D2')
content += text_box(0.95,6.0,11.4,0.28,'Jury line: “The score is not just a number. It is a conversation the coordinator can verify.”',size=14,color='2B1716',font='Georgia',align='c')
content += footer(7,'06 · EXPLAINABLE MATCHING')
slides.append(slide_xml(content))

# Slide 8 surprise
content = shape(0,0,13.333,7.5,fill='2A0F0E')
content += title('The surprise', 'The donor gets a Strava moment.', 'We added a game-like impact notification that turns donation from a one-time favor into identity, pride, and repeat behavior.',8,dark=True)
# phone card
content += shape(8.35,1.25,3.05,5.35,fill='111111',ln=line('6D3A35',1.2),radius=True)
content += shape(8.58,1.58,2.6,4.7,fill='FBF4EC',ln=None,radius=True)
content += text_box(8.82,1.92,2.15,0.24,'MARROW IMPACT',size=7,color='BB2B29',bold=True,align='c')
content += text_box(8.82,2.4,2.15,0.65,'You powered\nAarav’s week.',size=22,color='2B1716',font='Georgia',align='c')
content += shape(9.36,3.35,1.1,1.1,fill='BB2B29',ln=None,geom='ellipse')
content += text_box(9.52,3.68,0.78,0.18,'1',size=24,color='FFFFFF',bold=True,align='c')
content += text_box(8.9,4.72,2.0,0.36,'donation · 3 school days · 1 family reassured',size=9.8,color='6F5550',align='c')
content += pill(9.02,5.55,'Share like Strava',fill='BB2B29',color='FFFFFF',w=1.75)
content += card(0.7,3.55,2.8,1.35,'Not gamification for vanity','It creates feedback that donors currently never receive.',accent=True)
content += card(3.8,3.55,2.8,1.35,'It builds retention','People repeat behaviors when they can see impact and identity.',accent=True)
content += card(0.7,5.15,5.9,0.75,'The “wow” line','“Donors do not just get thanked — they get an impact card they are proud to share.”',accent=False)
slides.append(slide_xml(content, COLORS['marrow_dark']))

# Slide 9
content = title('The product', 'Three workspaces, one care loop.', 'Each actor sees only what moves their part of the loop forward.')
content += card(0.75,2.0,3.6,3.0,'Coordinator','Sees upcoming demand, ranked donors, score explanations, and the cycles that need human attention.',accent=True)
content += card(4.85,2.0,3.6,3.0,'Donor','Gets Saathi continuity, refusal-aware follow-up, and the Strava-style impact card after donation.')
content += card(8.95,2.0,3.6,3.0,'Family','Receives reassurance before they ask: “we have already started looking for donors.”')
content += text_box(0.9,5.65,11.4,0.42,'Product principle: every screen reduces one human’s anxiety — coordinator overload, donor silence, or family panic.',size=15,color='2B1716',font='Georgia',align='c')
content += footer(9,'08 · ROLE-BASED PRODUCT')
slides.append(slide_xml(content))

# Slide 10 architecture
content = title('Current architecture', 'Serverless path to live results.', 'The shape is simple: Amplify frontend calls API Gateway, which routes to Python Lambdas reading DynamoDB.')
levels=[('Amplify\nFrontend','deployed'),('API Gateway','HTTP routes'),('Lambda','forecast + rank'),('DynamoDB','patients + donors'),('Bedrock','next: Saathi AI')]
for i,(h,b) in enumerate(levels):
    x=0.75+i*2.45
    content += shape(x,2.55,1.9,1.15,fill='FFF9F1' if i!=2 else 'BB2B29',ln=line('E3CDC5'),radius=True)
    content += text_box(x+0.12,2.78,1.66,0.28,h,size=11,color='FFFFFF' if i==2 else '2B1716',bold=True,align='c')
    content += text_box(x+0.12,3.27,1.66,0.14,b,size=7.5,color='F9DCD5' if i==2 else '7A6461',align='c')
    if i<4:
        content += shape(x+2.02,3.08,0.38,0.05,fill='BB2B29')
content += card(0.85,4.7,3.45,1.05,'Done locally','CSV → forecast → rank donors → explain factors')
content += card(4.95,4.7,3.45,1.05,'Next integration','DynamoDB load + Lambda deploy + API Gateway URL')
content += card(9.05,4.7,3.45,1.05,'Checkpoint mode','Real L1 data; L2 AI/chat mocked until backend exists')
content += footer(10,'09 · ARCHITECTURE')
slides.append(slide_xml(content))

# Slide 11 upcoming implementation
content = title('Next implementation steps', 'What we will do immediately after checkpoint.', 'We are prioritising the smallest live end-to-end slice first, not jumping straight to ML theatre.')
steps=[('1','Create DynamoDB tables','Patients, Donors, Cycles, Conversations, Refusals'),('2','Load real dataset','84 patients and 4,826 usable donors'),('3','Deploy Lambdas','health, forecast, rank-donors, family-ack'),('4','Wire API Gateway','CORS + public backend URL for Amplify'),('5','Switch frontend to live mode','real forecast/ranking; L2 mocks stay stable')]
for i,(num,h,b) in enumerate(steps):
    y=1.78+i*0.78
    content += shape(0.78,y,0.43,0.43,fill='BB2B29',ln=None,geom='ellipse')
    content += text_box(0.9,y+0.12,0.2,0.1,num,size=9,color='FFFFFF',bold=True,align='c')
    content += text_box(1.45,y+0.03,3.2,0.2,h,size=13,color='2B1716',bold=True)
    content += text_box(4.75,y+0.04,6.8,0.18,b,size=10,color='6F5550')
content += shape(0.8,6.2,11.6,0.48,fill='2A0F0E',ln=None,radius=True)
content += text_box(1.08,6.34,11.0,0.14,'Success condition: deployed frontend → API Gateway → Lambda → DynamoDB → real patient forecast and ranked donors.',size=11,color='FFFFFF',bold=True,align='c')
content += footer(11,'10 · IMPLEMENTATION PLAN')
slides.append(slide_xml(content))

# Slide 12 roadmap
content = shape(0,0,13.333,7.5,fill='2A0F0E')
content += title('Roadmap', 'From working loop to living network.', 'After L1 is live, we add the intelligence that makes Marrow defensible: AI outreach, memory, refusal policy, and learned donor propensity.',12,dark=True)
content += card(0.72,2.35,2.7,2.25,'L1 · Live backbone','DynamoDB, Lambda, API Gateway, frontend live data. This proves the predictive loop.',accent=False)
content += card(3.68,2.35,2.7,2.25,'L1.5 · Bedrock Saathi','Personalised outreach and coordinator natural-language query. AI where templates fail.',accent=False)
content += card(6.64,2.35,2.7,2.25,'L2 · Memory + refusals','Conversation memory, refusal reasons, expiry policy, and trust-sensitive escalation.',accent=False)
content += card(9.6,2.35,2.7,2.25,'L2 · XGBoost ranking','Train locally, serve cheaply in Lambda, improve donor propensity after baseline works.',accent=False)
content += text_box(1.0,5.55,11.3,0.58,'Closing line: “We started thinking there was no obvious SDS scope. The surprise was that the real product was hidden in the repetition.”',size=18,color='FFFFFF',font='Georgia',align='c')
content += text_box(4.6,6.72,4.2,0.18,'TEAM FLUX · MARROW · AI FOR GOOD 2.0',size=7,color='D98274',bold=True,align='c')
slides.append(slide_xml(content, COLORS['marrow_dark']))

# package pptx

def rels_root():
    return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/></Relationships>'''

def content_types(n):
    overrides=''.join([f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>' for i in range(1,n+1)])
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/><Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/><Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/><Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/><Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>{overrides}</Types>'''

def presentation_xml(n):
    slide_ids=''.join([f'<p:sldId id="{255+i}" r:id="rId{i}"/>' for i in range(1,n+1)])
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId{n+1}"/></p:sldMasterIdLst><p:sldIdLst>{slide_ids}</p:sldIdLst><p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}" type="wide"/><p:notesSz cx="6858000" cy="9144000"/><p:defaultTextStyle><a:defPPr><a:defRPr lang="en-US"/></a:defPPr></p:defaultTextStyle></p:presentation>'''

def pres_rels(n):
    rels=''.join([f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>' for i in range(1,n+1)])
    rels += f'<Relationship Id="rId{n+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
    rels += f'<Relationship Id="rId{n+2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>'
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{rels}</Relationships>'''

slide_layout = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldLayout xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" type="blank" preserve="1"><p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'''
slide_master = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sldMaster xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr></p:spTree></p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>'''
master_rels='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/></Relationships>'''
layout_rels='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/></Relationships>'''
theme='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Marrow"><a:themeElements><a:clrScheme name="Marrow"><a:dk1><a:srgbClr val="2B1716"/></a:dk1><a:lt1><a:srgbClr val="FBF4EC"/></a:lt1><a:dk2><a:srgbClr val="2A0F0E"/></a:dk2><a:lt2><a:srgbClr val="FFF9F1"/></a:lt2><a:accent1><a:srgbClr val="BB2B29"/></a:accent1><a:accent2><a:srgbClr val="F7D8D3"/></a:accent2><a:accent3><a:srgbClr val="1C8A58"/></a:accent3><a:accent4><a:srgbClr val="B97816"/></a:accent4><a:accent5><a:srgbClr val="7A6461"/></a:accent5><a:accent6><a:srgbClr val="E9D7CD"/></a:accent6><a:hlink><a:srgbClr val="BB2B29"/></a:hlink><a:folHlink><a:srgbClr val="7A6461"/></a:folHlink></a:clrScheme><a:fontScheme name="Marrow"><a:majorFont><a:latin typeface="Georgia"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont><a:minorFont><a:latin typeface="Aptos"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme><a:fmtScheme name="Marrow"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>'''
core=f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Marrow Product Checkpoint</dc:title><dc:creator>Team Flux</dc:creator><cp:lastModifiedBy>Codex</cp:lastModifiedBy><dcterms:created xsi:type="dcterms:W3CDTF">{datetime.utcnow().isoformat()}Z</dcterms:created><dcterms:modified xsi:type="dcterms:W3CDTF">{datetime.utcnow().isoformat()}Z</dcterms:modified></cp:coreProperties>'''
app='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes"><Application>PowerPoint</Application><PresentationFormat>Widescreen</PresentationFormat><Slides>12</Slides><Company>Team Flux</Company></Properties>'''

with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', content_types(len(slides)))
    z.writestr('_rels/.rels', rels_root())
    z.writestr('docProps/core.xml', core)
    z.writestr('docProps/app.xml', app)
    z.writestr('ppt/presentation.xml', presentation_xml(len(slides)))
    z.writestr('ppt/_rels/presentation.xml.rels', pres_rels(len(slides)))
    z.writestr('ppt/slideMasters/slideMaster1.xml', slide_master)
    z.writestr('ppt/slideMasters/_rels/slideMaster1.xml.rels', master_rels)
    z.writestr('ppt/slideLayouts/slideLayout1.xml', slide_layout)
    z.writestr('ppt/slideLayouts/_rels/slideLayout1.xml.rels', layout_rels)
    z.writestr('ppt/theme/theme1.xml', theme)
    for i,s in enumerate(slides,1):
        z.writestr(f'ppt/slides/slide{i}.xml', s)
        z.writestr(f'ppt/slides/_rels/slide{i}.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>')
print(OUT)
print(OUT.stat().st_size)
