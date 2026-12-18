from pathlib import Path
import math
import numpy as np
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit, ImageReader
import fitz
from PIL import Image
P=Path(__file__).resolve().parent
OUT=P.parent/'output'
OUT.mkdir(exist_ok=True)
d=pd.read_csv(OUT/'Story7_IIJA_Analysis_Data.csv')
s=d[d.Region_Type=='State or DC'].copy()
terr=d[d.Region_Type=='Territory'].copy()
b=s.Funding_Dollars.sum()/s.Population.sum()
r=s.Population.corr(s.Funding_Billions)
maxp=s.Funding_Per_Resident.max();minp=s.Funding_Per_Resident.min()
gg=s.groupby('Winner_2020').agg(n=('State','size'),pop=('Population','sum'),fund=('Funding_Billions','sum'),median=('Funding_Per_Resident','median'))
gg['weighted']=gg.fund*1e9/gg['pop']
old=next((P.parent/'input').rglob('*.pdf'))
doc=fitz.open(old)
xref=doc[2].get_images(full=True)[0][0]
img=doc.extract_image(xref)
orig_path=P/f"original_top_bottom_chart.{img['ext']}"
orig_path.write_bytes(img['image'])
c=canvas.Canvas(str(OUT/'Story7_IIJA_Funding_Allocation.pdf'),pagesize=(960,540),pageCompression=1)
c.setTitle('Story 7: IIJA Funding Allocation, a Revised Data Story')
c.setAuthor('Sachi Kapoor')
pdfmetrics.registerFont(TTFont('Reg','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('Bold','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
W,H=960,540
BG='#F6F7F3'; NAVY='#162C40'; INK='#172F43'; MUTED='#526577'; TEAL='#137B78'; LIGHT='#D8E8E3'; ORANGE='#B75B2D'; LIGHTO='#F1E1D6'; LINE='#CFD9D8'; GRAY='#9AACA9'; WHITE='#FFFFFF'; MINT='#A7D8D3'
src_base='Sources: assignment IIJA allocation workbook (March 2023); U.S. Census Bureau, Vintage 2022 population estimates.'
src_polit=src_base+' FEC, 2020 results.'
def C(x): return HexColor(x)
def t(x,y,s,size=15,font='Reg',color=INK,a='left'):
    c.setFont(font,size);c.setFillColor(C(color))
    tw=pdfmetrics.stringWidth(s,font,size)
    if a=='center': c.drawCentredString(x,H-y,s)
    elif a=='right':c.drawRightString(x,H-y,s)
    else:c.drawString(x,H-y,s)
def wrap(x,y,s,width,size=16,leading=23,font='Reg',color=INK):
    a=simpleSplit(s,font,size,width)
    for i,l in enumerate(a):t(x,y+i*leading,l,size,font,color)
    return y+len(a)*leading
def rect(x,y,w,h,fill=None,stroke=None,sw=1):
    if fill:c.setFillColor(C(fill))
    if stroke:c.setStrokeColor(C(stroke));c.setLineWidth(sw)
    c.rect(x,H-y-h,w,h,fill=int(fill is not None),stroke=int(stroke is not None))
def line(x1,y1,x2,y2,col=LINE,sw=1,dash=None):
    c.setStrokeColor(C(col));c.setLineWidth(sw);c.setDash(dash or [])
    c.line(x1,H-y1,x2,H-y2);c.setDash([])
def circle(x,y,rad,col,stroke=None):
    c.setFillColor(C(col))
    if stroke:c.setStrokeColor(C(stroke));c.setLineWidth(0.8)
    c.circle(x,H-y,rad,fill=1,stroke=int(stroke is not None))
def textlink(x,y,label,url,size=12,color=TEAL):
    t(x,y,label,size,'Reg',color)
    c.linkURL(url,(x,H-y-3,x+pdfmetrics.stringWidth(label,'Reg',size),H-y+size),relative=0)
def base(k,title,sub,num,src=None):
    rect(0,0,W,H,BG)
    t(54,42,k,12,'Bold',TEAL)
    assert pdfmetrics.stringWidth(title,'Bold',32)<=852,(title,pdfmetrics.stringWidth(title,'Bold',32))
    t(54,92,title,32,'Bold')
    assert pdfmetrics.stringWidth(sub,'Reg',15)<=852,(sub,pdfmetrics.stringWidth(sub,'Reg',15))
    t(54,126,sub,15,'Reg',MUTED)
    if src:
        assert pdfmetrics.stringWidth(src,'Reg',10)<=852,(src,pdfmetrics.stringWidth(src,'Reg',10))
        t(54,489,src,10,'Reg',MUTED)
    t(54,515,'SACHI KAPOOR  /  DATA 608',10,'Reg',MUTED);t(906,515,f'{num:02d}',10,'Reg',MUTED,'right')
def finish(): c.showPage()
def darkfoot(n):
    t(54,515,'SACHI KAPOOR  /  DATA 608',10,'Reg',MINT);t(906,515,f'{n:02d}',10,'Reg',MINT,'right')

# 1. Cover. Editorial, text-led visual style consistent with course submission.
rect(0,0,W,H,NAVY)
t(54,44,'STORY 7  /  REVISITING STORY 1',12,'Bold',MINT)
t(54,151,'Who received the',49,'Bold',WHITE)
t(54,211,'infrastructure money?',49,'Bold',WHITE)
rect(54,242,82,5,MINT)
t(54,296,'Infrastructure Investment and Jobs Act funding allocation',24,'Reg',WHITE)
t(54,331,'March 2023 snapshot: population, equity and the 2020 election',17,'Reg',MINT)
t(54,407,'Audience: Congressional oversight staff',16,'Reg',WHITE)
t(54,436,'Framework: Setup, disruption, resolution',16,'Reg',MINT)
darkfoot(1);finish()

# 2. Setup, scatterplot with meaningful common benchmark.
base('ACT I  /  SETUP','Larger states generally received more money',
     'Total allocations and July 2022 population, 50 states and Washington, DC',2,src_base)
x0,y0,xw,yh=100,423,590,252
sx=lambda a:x0+xw*a/40
sy=lambda a:y0-yh*a/24
for val in range(0,25,6):
    yy=sy(val);line(x0,yy,x0+xw,yy,LINE);t(x0-12,yy+4,f'${val}B',12,'Reg',MUTED,'right')
for val in range(0,41,10):
    xx=sx(val);line(xx,y0,xx,y0-yh,LINE,0.6);t(xx,y0+19,f'{val}M',12,'Reg',MUTED,'center')
line(x0,y0,x0+xw,y0,MUTED,1.2);line(x0,y0-yh,x0,y0,MUTED,1.2)
line(sx(0),sy(0),sx(40),sy(40*b/1000),TEAL,2,[5,4])
for _,row in s.iterrows():
    hi=row.Abbreviation in ['CA','TX','FL','AK','MT','WY']
    circle(sx(row.Population/1e6),sy(row.Funding_Billions),5.2 if hi else 3.6,ORANGE if row.Abbreviation=='AK' else NAVY if hi else GRAY,WHITE)
for ab,dx,dy,align in [('CA',-10,-12,'right'),('TX',9,-8,'left'),('FL',8,15,'left'),('AK',8,-9,'left'),('NY',8,-9,'left')]:
    row=s[s.Abbreviation==ab].iloc[0]
    t(sx(row.Population/1e6)+dx,sy(row.Funding_Billions)+dy,ab,12,'Bold',ORANGE if ab=='AK' else INK,align)
t(395,466,'July 2022 residents',13,'Reg',MUTED,'center')
line(703,169,703,444,LINE)
t(725,205,f'{r:.2f}',42,'Bold',TEAL)
wrap(725,229,'Correlation between population and total funding',175,15,20)
t(725,315,f'${b:,.0f}',36,'Bold',NAVY)
wrap(725,340,'Equal dollars per resident benchmark',180,15,20)
line(727,390,770,390,TEAL,2,[5,4]);wrap(781,394,'Population-only allocation',120,12,15)
finish()

# 3. Disruption: reversal directly compared
base('ACT II  /  DISRUPTION','Alaska got 13.7× Florida’s amount per person',
     'The ranking reverses when the same allocations are divided by population',3,src_base)
left,right=54,507
t(left,172,'Total funding',20,'Bold');t(right,172,'Funding per resident',20,'Bold')
for i,(ab,col) in enumerate([('FL',GRAY),('AK',ORANGE)]):
    row=s[s.Abbreviation==ab].iloc[0]
    yy=215+i*86
    t(left,yy+14,row.State,16,'Bold');t(left,yy+33,f'{row.Population/1e6:.2f}M residents',12,'Reg',MUTED)
    bx=left+153;bw=204*row.Funding_Billions/9
    rect(bx,yy,bw,42,col)
    t(bx+bw+10,yy+27,f'${row.Funding_Billions:.1f}B',16,'Bold')
    bx2=right+103;bw2=248*row.Funding_Per_Resident/5500
    t(right,yy+26,row.State,16,'Bold')
    rect(bx2,yy,bw2,42,col)
    t(max(bx2+bw2+10,right+103+248*b/5500+10),yy+27,f'${row.Funding_Per_Resident:,.0f}',16,'Bold')
line(480,160,480,365,LINE)
# Baseline markers on per-resident chart.
bmark=right+103+248*b/5500
line(bmark,207,bmark,353,TEAL,1.6,[3,3])
t(bmark+7,372,f'${b:,.0f} equal-per-resident benchmark',11,'Reg',TEAL)
rect(54,397,852,59,LIGHTO)
t(70,434,'13.7×',34,'Bold',ORANGE)
t(225,421,'Alaska has far fewer residents, so a smaller total allocation',17,'Bold')
t(225,444,'becomes a much larger amount per person.',16,'Reg')
finish()

# 4. Population quartiles show broader distribution pattern
base('ACT II  /  DISRUPTION','Smallest group has the highest median',
     'Median funding per resident after sorting all 51 jurisdictions into population quartiles',4,src_base)
order=['Smallest','Lower middle','Upper middle','Largest']
q=s.groupby('Population_Quartile').agg(n=('State','size'),low=('Population','min'),high=('Population','max'),med=('Funding_Per_Resident','median')).loc[order]
x=302;ww=545; maxv=1450
for val in [0,250,500,750,1000,1250]:
    xx=x+ww*val/maxv
    line(xx,164,xx,400,LINE,0.8);t(xx,421,f'${val:,}',11,'Reg',MUTED,'center')
for i,(name,row) in enumerate(q.iterrows()):
    yy=177+i*60
    t(54,yy+10,f'{name} population',17,'Bold')
    t(54,yy+28,f'{int(row.n)} jurisdictions  /  {row.low/1e6:.2f}–{row.high/1e6:.2f}M residents',11,'Reg',MUTED)
    width=ww*row.med/maxv
    rect(x,yy,width,39,ORANGE if i==0 else GRAY)
    t(x+width+10 if i<2 else x+width-12,yy+25,f'${row.med:,.0f}',16,'Bold',ORANGE if i==0 else INK,'left' if i<2 else 'right')
line(x+ww*b/maxv,164,x+ww*b/maxv,411,TEAL,2,[4,3])
t(x+ww*b/maxv+7,155,f'${b:,.0f} overall resident-weighted benchmark',11,'Reg',TEAL)
t(54,461,f'The smallest group’s median is {q.iloc[0].med/q.iloc[-1].med:.1f}× the largest group’s median. Geography and need may also matter.',16,'Reg')
finish()

# 5. Election group comparison
base('ACT II  /  TEST THE POLITICAL EXPLANATION','Biden-won areas received less per resident',
     'Population-weighted dollars per resident, grouped by the statewide 2020 presidential popular-vote winner',5,src_polit)
x=320; ww=526; maxv=700
for v in [0,100,200,300,400,500,600,700]:
    xx=x+ww*v/maxv;line(xx,175,xx,372,LINE);t(xx,394,f'${v}',12,'Reg',MUTED,'center')
for i,(g,col) in enumerate([('Biden',GRAY),('Trump',TEAL)]):
    qg=gg.loc[g];yy=209+i*93
    t(54,yy+7,f'{g}-won',22,'Bold')
    t(54,yy+28,f'{qg.n:.0f} jurisdictions',13,'Reg',MUTED)
    t(54,yy+47,f'${qg.fund:.1f}B / {qg["pop"]/1e6:.1f}M residents',13,'Reg',MUTED)
    wid=ww*qg.weighted/maxv
    rect(x,yy-10,wid,62,col)
    t(min(x+wid-14,x+ww*b/maxv-14),yy+28,f'${qg.weighted:,.0f}',22,'Bold',INK if i==0 else WHITE,'right')
line(x+ww*b/maxv,175,x+ww*b/maxv,382,ORANGE,1.6,[3,3])
t(x+ww*b/maxv+8,165,f'${b:,.0f} overall',12,'Reg',ORANGE)
rect(54,418,852,48,LIGHT)
t(68,438,f'${gg.loc["Trump","weighted"]-gg.loc["Biden","weighted"]:,.0f} more per resident in Trump-won jurisdictions.',16,'Bold')
t(68,456,'This descriptive difference cannot establish political intent.',13,'Reg',MUTED)
finish()

# 6. Full spread; preserve outliers and relevant adjustment.
base('ACT II  /  TEST THE POLITICAL EXPLANATION','Within-group variation dwarfs the party gap',
     'Per-resident funding in each jurisdiction, by the 2020 statewide winner (all 51 shown)',6,src_polit)
x=208;ww=666;maxv=5250
def pos(v):return x+v/maxv*ww
for v in [0,1000,2000,3000,4000,5000]:
    xx=pos(v);line(xx,174,xx,376,LINE);t(xx,396,f'${v:,}',12,'Reg',MUTED,'center')
for i,(g,base_y,col) in enumerate([('Biden',228,TEAL),('Trump',331,ORANGE)]):
    vals=s[s.Winner_2020==g].sort_values('Funding_Per_Resident')
    t(54,base_y-10,f'{g}-won',19,'Bold')
    t(54,base_y+12,f'{len(vals)} jurisdictions',12,'Reg',MUTED)
    # Beeswarm with collision avoidance in vertical placement.
    coords=[]
    for _,row in vals.iterrows():
        xx=pos(row.Funding_Per_Resident)
        for off in [0,11,-11,22,-22,33,-33,44,-44]:
            yy=base_y+off
            if all((xx-a)**2+(yy-bb)**2>=98 for a,bb in coords):break
        pts=(xx,yy);coords.append(pts)
        circle(xx,yy,4.7,col,WHITE)
        if row.Abbreviation in ('DC','AK','WY'):
            t(xx,yy-12,row.Abbreviation,11,'Bold',col,'center')
    med=gg.loc[g,'median'];xx=pos(med)
    line(xx,base_y-43,xx,base_y+43,INK,2,[3,2])
    # labels below/right of plot in unobstructed area:
    low=vals.Funding_Per_Resident.min();high=vals.Funding_Per_Resident.max()
    if g=='Biden':t(pos(2200),base_y+5,f'Range: ${low:,.0f} to ${high:,.0f}',13,'Reg',MUTED)
    else:t(pos(2150),base_y+27,f'Range: ${low:,.0f} to ${high:,.0f}',13,'Reg',MUTED)
t(54,159,'Each dot = one jurisdiction    Dashed line = group median',12,'Reg',MUTED)
rect(54,418,852,48,LIGHT)
t(68,438,'Population-adjusted regression:',14,'Bold',TEAL)
t(335,438,'Biden-winner coefficient −$0.249B (p = 0.32).',14,'Bold')
t(68,457,'The model adjusts only for population. It cannot establish political intent.',13,'Reg',MUTED)
finish()

# 7. Territory coverage
base('SUPPORTING EVIDENCE','Territory allocations per resident also vary',
     'Territories are excluded from the statewide presidential-winner comparison',7,
     'Sources: assignment workbook; U.S. Census Bureau, 2022 population estimates and 2020 Island Areas Censuses.')
x=326;ww=439;limit=2000
for i,(_,row) in enumerate(terr.sort_values('Funding_Per_Resident',ascending=False).iterrows()):
    yy=167+i*48
    t(54,yy+18,row.State,15,'Bold')
    t(54,yy+35,f'{int(row.Population_Year)} population',11,'Reg',MUTED)
    wid=ww*row.Funding_Per_Resident/limit
    rect(x,yy,wid,32,TEAL if i==0 else GRAY)
    t(x+wid+9,yy+21,f'${row.Funding_Per_Resident:,.0f}',15,'Bold')
for v in [0,500,1000,1500,2000]:
    t(x+ww*v/limit,420,f'${v:,}',11,'Reg',MUTED,'center')
rect(54,439,852,28,LIGHT)
t(66,458,'Tribal communities: $3.0B listed separately. No standalone population denominator, so no per-resident estimate.',12.5,'Reg')
finish()

# 8. Decision / resolution
rect(0,0,W,H,NAVY)
t(54,43,'ACT III  /  RESOLUTION',12,'Bold',MINT)
t(54,111,'Did the allocation reflect',40,'Bold',WHITE)
t(54,161,'population or politics?',40,'Bold',WHITE)
line(54,193,906,193,'#426078',1.2)
t(54,236,'Population',20,'Bold',MINT)
wrap(54,271,'Total allocation closely follows population, but per-resident amounts differ sharply.',395,20,28,'Reg',WHITE)
t(507,236,'Politics',20,'Bold',MINT)
wrap(507,271,'The observed group comparison and population-adjusted model do not establish a Biden advantage.',395,20,28,'Reg',WHITE)
rect(54,361,852,103,'#274357')
t(70,393,'Oversight recommendation',18,'Bold',MINT)
wrap(70,424,'Compare program-level eligibility, allocation formulas, road and bridge needs, project costs and timing before judging whether the allocation is fair.',820,17,23,'Reg',WHITE)
darkfoot(8);finish()

# 9. Explicit visual comparison
base('STORY 1 VS. STORY 7','The revised disruption makes the gap visible',
     'Actual original chart compared with the new two-state reveal',9,
     'Source: Sachi Kapoor, Story 1 report (September 2026), p. 3; Story 7 recalculation from the same funding snapshot.')
t(54,163,'BEFORE  /  Story 1, p. 3',15,'Bold',MUTED)
t(507,163,'AFTER  /  Story 7, slide 3',15,'Bold',TEAL)
# Actual source chart with the original image aspect ratio.
im=Image.open(orig_path);aw=406;ah=aw*im.height/im.width
c.drawImage(str(orig_path),54,H-177-ah,width=aw,height=ah,mask='auto')
# simplified redraw excerpt (as used in slide 3)
t(507,195,'Funding per resident',18,'Bold')
for i,(ab,col) in enumerate([('FL',GRAY),('AK',ORANGE)]):
    row=s[s.Abbreviation==ab].iloc[0]; yy=221+i*72
    t(507,yy+21,row.State,14,'Bold')
    barx=594;barw=244*row.Funding_Per_Resident/5500
    rect(barx,yy,barw,32,col);t(max(barx+barw+8,barx+244*b/5500+10),yy+22,f'${row.Funding_Per_Resident:,.0f}',14,'Bold')
bmark=594+244*b/5500
line(bmark,214,bmark,337,TEAL,1.6,[3,3])
t(bmark+5,356,f'${b:,.0f} benchmark',11,'Reg',TEAL)
t(507,393,'13.7×',32,'Bold',ORANGE)
t(641,389,'Alaska vs. Florida',15,'Bold')
wrap(507,420,'Slide 4 tests whether this pattern holds across population quartiles.',375,14,18,'Reg',MUTED)
line(480,153,480,465,LINE)
finish()

# 10. Explicit rubric comparison. Text necessary per assignment.
base('STORY 1 VS. STORY 7','I made the visual design choices explicit',
     'Revisions address the original feedback on chart selection and saliency',10,
     'Source: Story 1 graded Data Visualization Quality Rubric, 90/100; original Story 1 report.')
cols=[54,260,565]; widths=[180,285,341]
for x,lab in zip(cols,['COURSE ELEMENT','STORY 1','STORY 7']):
    t(x,168,lab,13,'Bold',TEAL)
line(54,179,906,179,LINE,1.1)
items=[
 ('Story framework','Three analytical questions in a report sequence.','Setup, disruption and resolution; ranking reversal and a decision.'),
 ('Audience / utility','Classmates and instructor.','Congressional oversight staff; findings lead to what data to audit next.'),
 ('Visual choice','Scatterplot, extremes bar chart and election bars.','Scatter for relation; paired bars for reversal; quartiles for pattern; dots for overlap.'),
 ('Saliency / simplicity','Party colors and descriptive captions.','Selective accent, takeaway titles and direct labels.'),
 ('Uniformity / amity','Charts embedded in a written report.','Consistent typography, palette, spacing and meaningful benchmarks.'),
 ('Fidelity / efficacy','Per-capita funding and adjusted regression.','Explicit denominator, group counts, ranges and causal limitations.')]
ys=[197,244,291,346,394,442]
for i,(term,a,bb) in enumerate(items):
    yy=ys[i]
    wrap(cols[0],yy,term,widths[0],14,17,'Bold')
    wrap(cols[1],yy,a,widths[1],12.5,15,'Reg',MUTED)
    wrap(cols[2],yy,bb,widths[2],12.5,15,'Reg',INK)
    if i<len(items)-1:line(54,ys[i+1]-12,906,ys[i+1]-12,LINE,.7)
finish()

# 11. Methods and source links
base('METHOD AND SOURCES','The analysis uses the March 2023 snapshot',
     '51 state/DC jurisdictions, five territories and one tribal aggregate in the supplied workbook',11)
t(54,164,'Definitions and method',18,'Bold')
items=[
 ('Per resident','Allocation dollars ÷ population. The $575 benchmark uses total state/DC dollars divided by total residents.'),
 ('Population groups','Quartiles based on the 51 state/DC population values. Bars show each group’s median state/DC amount per resident.'),
 ('Election comparison','Statewide popular-vote winner. Group amount = combined dollars ÷ combined population.'),
 ('Eligibility and limits','Allocated, not necessarily spent. Rounded workbook values; no project-level need, formula or timing controls. Regression is descriptive.')]
yy=193
for label,desc in items:
    t(54,yy,label,13,'Bold',TEAL);wrap(216,yy,desc,690,13,17);yy+=50
line(54,394,906,394,LINE)
t(54,418,'Sources',14,'Bold')
t(54,440,'Assignment: IIJA FUNDING AS OF MARCH 2023.xlsx (Sheet1)',12,'Reg',MUTED)
textlink(542,440,'AAJC, Table 1 (reproduced Census estimates)', 'https://www.advancingjustice-aajc.org/sites/default/files/2025-02/Adminstative%20Records%20Report%202_0.pdf#page=3',12)
textlink(54,459,'Census Vintage 2022 state population archive', 'https://www2.census.gov/programs-surveys/popest/tables/2020-2022/state/totals/',12)
textlink(54,478,'Census 2020 Island Areas Censuses', 'https://www.census.gov/newsroom/press-kits/2021/2020-island-area-census-press-kit.html',12)
textlink(542,459,'Federal Election Commission, Federal Elections 2020', 'https://www.fec.gov/resources/cms-content/documents/federalelections2020.pdf#page=12',12)
textlink(542,478,'Census 2022 population release (Puerto Rico)', 'https://www.census.gov/newsroom/press-releases/2022/2022-population-estimates.html',12)
finish()
c.save()
print(OUT/'Story7_IIJA_Funding_Allocation.pdf')
