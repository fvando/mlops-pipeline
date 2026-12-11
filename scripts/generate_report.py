"""Generate Word and PDF from the same verified execution evidence."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, Table, TableStyle, Spacer, PageBreak

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
REFERENCE = {"inertia": 189.224, "silhouette_score": .291, "n_clusters": 5, "cluster": 4, "distance_km": 12.3773}
KEYS = ["inertia", "silhouette_score", "n_clusters", "cluster", "distance_km"]
LABELS = ["Inertia", "Silhouette", "Clusters", "Predicted cluster", "Distance (km)"]

def evidence():
    data = json.loads((ROOT / "outputs/artifacts_manifest.json").read_text(encoding="utf-8"))
    for name, digest in data["sha256"].items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Outdated artifact: {name}. Run python run_pipeline.py.")
    actual = json.loads((ROOT / "outputs/metrics.json").read_text(encoding="utf-8"))
    if actual != data["metrics"]:
        raise ValueError("Metrics diverge from the manifest.")
    return data, {**actual["metrics"], **actual["sample_prediction"]}

def main(tests_passed=False):
    data, actual = evidence()
    same = all(actual[k] == REFERENCE[k] for k in KEYS)
    rows = [["Metric", "Reference", "Obtained"]] + [[label, str(REFERENCE[key]), str(actual[key])] for key,label in zip(KEYS,LABELS)]
    summary = "All values match the reference." if same else "There are differences from the reference; check parameters and environment."
    versions = ", ".join(f"{k} {v}" for k,v in data["versions"].items())
    score = actual["silhouette_score"]
    quality = ("limited separation" if score < .5 else "more pronounced separation") if score >= 0 else "possibly inadequate assignments"
    methodology = f"The dataset contains {data['points']} latitude/longitude pairs. StandardScaler normalizes the variables; KMeans groups the points into {actual['n_clusters']} regions. The evaluation uses the training data."
    interpretation = f"Inertia represents the sum of squared distances to the centroids in the normalized space. A silhouette of {score} suggests {quality}; it does not represent accuracy."
    lat,lng = data["test_point"]
    prediction = f"The prediction for ({lat}; {lng}) selected cluster {actual['cluster']}, with a geodesic distance of {actual['distance_km']} km to the centroid."
    counts = "Distribution: " + "; ".join(f"cluster {k}: {v}" for k,v in data["cluster_counts"].items()) + " points."
    validation = "Automated tests completed successfully in this run." if tests_passed else "Tests not run by this script; see the full pipeline execution."
    runtime = f"Artifacts generated at {data['generated_at']} (UTC). Python {data['python']}. Libraries: {versions}."
    d = Document(DOCS / "relatorio-template.docx")
    # Preserve the template's styles and layout; replace only the run-specific content.
    phrases = {
        "The synthetic dataset contains":methodology,
        "Inertia represents":interpretation+" "+summary,
        "Figure 2. Points":f"Figure 2. Points, {actual['n_clusters']} clusters, centroids (X) and test point (star).",
        "The prediction for":prediction+" "+counts,
        "Seven automated tests":validation+" "+runtime,
    }
    for p in d.paragraphs:
        for prefix,value in phrases.items():
            if p.text.startswith(prefix):
                if p.runs:
                    p.runs[0].text=value
                    for r in p.runs[1:]:r.text=""
                else:p.add_run(value)
    for r, values in zip(d.tables[0].rows, rows):
        for cell, value in zip(r.cells, values):
            p = cell.paragraphs[0]
            if p.runs:
                p.runs[0].text=value
                for run in p.runs[1:]:run.text=""
            else:p.add_run(value)
    # Replace the existing image relationships, retaining the original paragraph layout.
    # Drop the old image parts first: python-docx reuses their part names on save
    # otherwise, so the stale bytes would end up back in the zip under image1.png etc.
    for rid in [rid for rid, rel in d.part.rels.items() if "image" in rel.reltype]:
        d.part.drop_rel(rid)
    pictures = iter(["architecture.png","clusters.png","silhouette.png"])
    for p in d.paragraphs:
        if p._p.xpath(".//w:drawing"):
            name=next(pictures)
            old_width=next((s.width for s in d.inline_shapes if s._inline in p._p.xpath(".//wp:inline")),None)
            for run in p.runs:
                for drawing in run._r.xpath("./w:drawing"):run._r.remove(drawing)
            p.add_run().add_picture(str(DOCS/name),width=old_width or Inches(5.5))
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    # Use the same content to generate PDF, independent of Word or LibreOffice.
    styles=getSampleStyleSheet()
    for key in ("Normal","Title","Heading1"):
        styles[key].fontName="Times-Roman" if key=="Normal" else "Times-Bold"
    styles["Normal"].fontSize=11;styles["Normal"].leading=14;styles["Normal"].spaceAfter=7
    styles["Title"].fontSize=18;styles["Heading1"].fontSize=15
    flow=[]
    pics=iter(["architecture.png","clusters.png","silhouette.png"])
    for node in d.element.body:
        if node.tag.endswith("}tbl"):
            t=Table(rows,colWidths=[170,115,115])
            t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dbeafe")),("GRID",(0,0),(-1,-1),.4,colors.lightgrey),("FONTNAME",(0,0),(-1,-1),"Times-Roman"),("FONTNAME",(0,0),(-1,0),"Times-Bold")]))
            flow.extend([t,Spacer(1,8)]);continue
        if not node.tag.endswith("}p"):continue
        from docx.text.paragraph import Paragraph as DocParagraph
        p=DocParagraph(node,d)
        if node.xpath('.//w:br[@w:type="page"]'):
            flow.append(PageBreak());continue
        if node.xpath(".//w:drawing"):
            fn=next(pics);path=DOCS/fn
            with PILImage.open(path) as im: w,h=im.size
            width=3.1*72 if fn=="architecture.png" else 5.25*72
            flow.append(Image(str(path),width=width,height=width*h/w));continue
        if p.text:
            style={"Title":"Title","Heading 1":"Heading1"}.get(p.style.name,"Normal")
            flow.append(Paragraph(escape(p.text),styles[style]))
    with TemporaryDirectory(dir=DOCS) as temp:
        temp=Path(temp)
        d.save(temp/"relatorio.docx")
        SimpleDocTemplate(str(temp/"relatorio.pdf"),pagesize=letter,topMargin=60,bottomMargin=60,leftMargin=72,rightMargin=72).build(flow)
        for name in ("relatorio.docx","relatorio.pdf"):
            (temp/name).replace(DOCS/name)
    print("Reports regenerated:", DOCS / "relatorio.docx", DOCS / "relatorio.pdf")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--tests-passed",action="store_true",help="Used by the orchestrator after tests pass.")
    main(parser.parse_args().tests_passed)
