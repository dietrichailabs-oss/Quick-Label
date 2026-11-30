"""Generate a repeatable, local-only printer/scanner acceptance fixture set.

All data is synthetic. The retail-code examples are test vectors only.
No printer is accessed and no data is uploaded by this tool.
"""
import argparse,csv,json,os,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from quick_label.model import Document,Element
from quick_label.layout import Sheet
from quick_label.calibration import calibration_label
from quick_label.render import export_pdf,export_png,single_sheet

VECTORS=(('Code128','PART-0001'),('Code39','ABC-123'),('UPC-A','036000291452'),
         ('EAN-13','4006381333931'),('EAN-8','96385074'),('QR','Quick Label synthetic QR'))
WIDTH=101.6
HEIGHT=50.8

def code_labels():
    for sym,value in VECTORS:
        kind='qr' if sym=='QR' else 'barcode'
        yield Document(WIDTH,HEIGHT,elements=[
            Element(x=4,y=2,width=93.6,height=6,text=f'TEST ONLY - {sym}',font_size=9,bold=True,align='center'),
            Element(kind=kind,x=4,y=10,width=93.6,height=36,text=value,font_size=9,barcode='Code128' if kind=='qr' else sym)
        ])

def letter_sheet(start=0):
    # Plain-paper proof, not a claim of compatibility with commercial stock.
    return Sheet(width=215.9,height=279.4,left=5.35,right=5.35,top=12.7,bottom=12.7,gap_x=2,gap_y=0,cols=2,rows=5,start=start)

def build(output):
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    labels=list(code_labels())
    thermal=single_sheet(labels[0])
    export_pdf(output/'thermal-4x2-code-tests.pdf',thermal,labels)
    export_pdf(output/'letter-code-tests.pdf',letter_sheet(),labels)
    export_pdf(output/'letter-partial-sheet-tests.pdf',letter_sheet(start=8),labels)
    cal=calibration_label(WIDTH,HEIGHT)
    export_pdf(output/'thermal-4x2-calibration.pdf',thermal,[cal])
    export_pdf(output/'letter-calibration.pdf',letter_sheet(),[cal]*10)
    for i,((sym,_),label) in enumerate(zip(VECTORS,labels),1):
        stem=f'{i:02d}-{sym}'
        label.save(output/(stem+'.qlabel'))
        for dpi in (203,300):
            export_png(output/(f'{stem}-{dpi}dpi.png'),label,dpi)
    with (output/'expected-codes.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['label','format','expected','actual','pass_fail'])
        for i,(sym,value) in enumerate(VECTORS,1): writer.writerow([i,sym,value,'',''])
    with (output/'inventory.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(['Part','Description','Location','Quantity'])
        writer.writerows([('SAMPLE-001','Test item','A-01',2),('SAMPLE-002','Étiquette','B-02',3),('SAMPLE-003','Skip this row','C-03',0)])
    batch=Document(WIDTH,HEIGHT,elements=[
        Element(x=4,y=3,width=93.6,height=8,text='{{Part}} / {{#}}',font_size=11,bold=True,align='center'),
        Element(x=4,y=12,width=93.6,height=8,text='{{Description}} - {{Location}}',font_size=9,align='center'),
        Element(kind='barcode',x=4,y=22,width=93.6,height=24,text='{{Part}}',font_size=9),
    ])
    batch.save(output/'inventory-template.qlabel')
    (output/'README.txt').write_text(
        'QUICK LABEL PRINTER ACCEPTANCE FIXTURES - SYNTHETIC TEST DATA\n'
        'Use the exact retained installer. Record OS, driver, printer model and package SHA-256.\n'
        'Open the editable .qlabel code samples in Quick Label. Print at actual size.\n'
        'For 4 x 2 inch thermal stock, print each thermal PDF page at 101.6 x 50.8 mm.\n'
        'For Letter paper, use the Letter PDF and matching plain-paper sheet geometry.\n'
        'Do not use fit-to-page. Compare calibration reference against a physical ruler.\n'
        'Scan all six codes and record results in expected-codes.csv. UPC-A may be reported with a leading zero as EAN-13.\n'
        'These retail code examples are test vectors, not issued product identifiers.\n'
        'Open inventory-template.qlabel and import inventory.csv; choose Quantity as the quantity field. Expect five labels.\n'
        'The partial-sheet PDF begins at slot 9; verify first two labels on page 1, four on page 2.\n'
        'Record all limitations; digital decode does not establish physical printer compatibility.\n',encoding='utf-8')
    return output

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
    from PySide6.QtWidgets import QApplication
    app=QApplication.instance() or QApplication([])
    build(args.output)
    print('Generated synthetic physical printer acceptance fixtures; no printer or scanner was tested.')

if __name__=='__main__': main()
