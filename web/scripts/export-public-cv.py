"""Export two text-first public PDF résumés from the bilingual site content.
Run from web/: node --input-type=module -e 'import {resumeEn,resumePt} from "./src/pages/resume-content.ts"; console.log(JSON.stringify({en:resumeEn,pt:resumePt}))' | python scripts/export-public-cv.py
Requires ReportLab; no network access.
"""
import json, sys
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_LEFT
data=json.load(sys.stdin)
ink=HexColor("#172033"); accent=HexColor("#244976"); muted=HexColor("#526174")
styles={
 "name":ParagraphStyle("name",fontName="Helvetica-Bold",fontSize=21,leading=24,textColor=ink,spaceAfter=4),
 "headline":ParagraphStyle("headline",fontName="Helvetica-Bold",fontSize=10.1,leading=12.2,textColor=accent,spaceAfter=3),
 "meta":ParagraphStyle("meta",fontName="Helvetica",fontSize=8.6,leading=11,textColor=muted,spaceAfter=8),
 "section":ParagraphStyle("section",fontName="Helvetica-Bold",fontSize=12,leading=14.4,textColor=accent,spaceBefore=8,spaceAfter=4,keepWithNext=True),
 "role":ParagraphStyle("role",fontName="Helvetica-Bold",fontSize=10.4,leading=12.8,textColor=ink,spaceBefore=6,spaceAfter=2,keepWithNext=True),
 "company":ParagraphStyle("company",fontName="Helvetica",fontSize=9,leading=11,textColor=muted,spaceAfter=3,keepWithNext=True),
 "sub":ParagraphStyle("sub",fontName="Helvetica-Bold",fontSize=9.2,leading=11,textColor=ink,spaceBefore=3,spaceAfter=2,keepWithNext=True),
 "body":ParagraphStyle("body",fontName="Helvetica",fontSize=9.1,leading=11.0,textColor=ink,spaceAfter=3),
 "bullet":ParagraphStyle("bullet",fontName="Helvetica",fontSize=9.1,leading=11.0,textColor=ink,leftIndent=9,firstLineIndent=-7,spaceAfter=2),
}
def footer(canvas,doc):
 canvas.saveState()
 canvas.setStrokeColor(HexColor("#DCE3EE"));canvas.line(38,30,A4[0]-38,30)
 canvas.setFont("Helvetica",8);canvas.setFillColor(muted)
 canvas.drawString(38,19,"Ivan Hoinacki | "+("Public resume" if doc.lang=="en" else "Currículo público"))
 canvas.drawRightString(A4[0]-38,19,str(doc.page))
 canvas.restoreState()
def render(lang, d):
 p=Path("public/assets/cv")/("ivanhoinacki-resume-ats-en-us-version.pdf" if lang=="en" else "ivanhoinacki-resume-ats-pt-br-version.pdf")
 doc=SimpleDocTemplate(str(p),pagesize=A4,leftMargin=38,rightMargin=38,topMargin=32,bottomMargin=36,title="Ivan Hoinacki | "+d["documentLabel"],author="Ivan Hoinacki")
 doc.lang=lang
 story=[]
 def add(t,style="body",markup=False):
  story.append(Paragraph(t if markup else escape(t),styles[style]))
 def bullets(items):
  for item in items:add("• "+item,"bullet")
 def section(key):add(d["sections"][key],"section")
 def link(label,href):
  return '<link href="'+escape(href, {'"':'&quot;'})+'" color="#244976">'+escape(label)+'</link>'
 def roles(items):
  for r in items:
   add(r["role"],"role")
   company=link(r["company"],r["companyUrl"]) if r.get("companyUrl") else escape(r["company"])
   add(company+" | "+escape(r["period"])+" | "+escape(r["location"]),"company",True)
   if r.get("intro"):add(r["intro"])
   bullets(r.get("bullets",[]))
   for sub in r.get("subroles",[]):
    add(sub["role"],"sub");bullets(sub["bullets"])
   if r.get("technologies"): add("<b>"+escape(d["technologiesLabel"])+":</b> "+escape(r["technologies"]),"body",True)
 add("Ivan Hoinacki","name")
 add(d["headline"],"headline")
 add(d["meta"],"meta")
 add(" | ".join(link(x["label"],x["href"]) for x in d["contact"]),"meta",True)
 section("summary")
 for x in d["summary"]:add(x)
 section("highlights");bullets(d["highlights"])
 section("skills");bullets(d["skills"])
 story.append(PageBreak());section("experience");roles(d["experience"])
 section("earlier");roles(d["earlier"])
 section("aiProjects")
 for x in d["aiProjects"]:add(link(x["label"],x["href"])+": "+escape(x.get("description","")),"body",True)
 section("education");add(d["education"])
 section("certifications")
 for c in d["certifications"]:
  label=link(c["label"],c["href"]) if c.get("href") else escape(c["label"])
  add("• "+label+" | "+escape(c["issuer"]),"bullet",True)
 add("Alura: "+", ".join(x["label"] for x in d["alura"]))
 section("languages");bullets(d["languages"])
 doc.build(story,onFirstPage=footer,onLaterPages=footer)
 print(p)
for lang,d in data.items():render(lang,d)
