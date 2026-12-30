"""Generate listing.pdf from the project sources. Requires reportlab and matplotlib."""
from pathlib import Path
import json,textwrap,sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
root=Path(__file__).resolve().parents[1]
if len(sys.argv)>1:
    font=Path(sys.argv[1])
else:
    import matplotlib
    font=Path(matplotlib.get_data_path())/'fonts/ttf/DejaVuSansMono.ttf'
pdfmetrics.registerFont(TTFont('Code',str(font)))
w,h=A4
pdf=Canvas(str(root/'report/listing.pdf'),pagesize=A4)
pdf.setTitle('Appendix B | Source listings')
navy=HexColor('#19354A')
sea=HexColor('#087F76')
first=9  # last page before the listing
page=first
def header(title):
    global page,y
    if page>first:pdf.showPage()
    page+=1
    pdf.setFillColor(navy)
    pdf.setFont('Helvetica-Bold',11)
    pdf.drawString(43,h-43,title)
    pdf.setFont('Helvetica',9)
    pdf.setFillColor(sea)
    pdf.drawRightString(w-43,h-43,'Appendix B   /   Source listings')
    pdf.setStrokeColor(navy)
    pdf.line(43,h-52,w-43,h-52)
    pdf.setFillColor(navy)
    pdf.setFont('Helvetica',9)
    pdf.drawString(43,31,'Zhexi WANG   /   Zhiyi CHEN')
    pdf.drawRightString(w-43,31,str(page))
    y=h-70
for file in ['src/predictors.py','src/features.py','src/get_data.py','src/lossy_compute.py','src/samples_compute.py','src/run_notebook.py',
             'exercise1.ipynb','exercise2.ipynb','exercise3.ipynb','exercise4.ipynb','exerciseA.ipynb',
             'src/paired.R','src/sensitivity.R','src/noise_compute.py','src/noise_fits.R','src/check_scores.py','src/check_windows.py','src/report_figures.py','colab.ipynb']:
    txt=(root/file).read_text()
    if file.endswith('ipynb'):
        txt='\n\n'.join('# Cell '+str(i)+'\n'+''.join(c['source']) for i,c in enumerate(json.loads(txt)['cells'],1) if c['cell_type']=='code')
    if page==first or y<230:header(file)
    else:
        y-=18
        pdf.setFillColor(navy)
        pdf.setFont('Helvetica-Bold',11)
        pdf.drawString(43,y,file)
        y-=18
    for i,line in enumerate(txt.splitlines(),1):
        if y<52 or (line.startswith(('# Cell ','def ')) and y<102):header(file+'  /  continued')
        parts=textwrap.wrap(line,103,replace_whitespace=False,drop_whitespace=False,break_on_hyphens=False) or ['']
        for j,s in enumerate(parts):
            if y<52:header(file+'  /  continued')
            pdf.setFont('Code',7)
            pdf.setFillColor(HexColor('#6F8191'))
            pdf.drawRightString(57,y,str(i) if j==0 else '+')
            pdf.setFillColor(sea if line.lstrip().startswith('#') else navy)
            pdf.setFont('Code',7.8)
            pdf.drawString(65,y,s)
            y-=10.1
pdf.save()
print(page-first,'listing pages')
