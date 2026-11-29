"""Published stock dimensions (not affiliated with any stock manufacturer)."""
from dataclasses import dataclass
from .model import Document,Element,TEMPLATES
from .layout import Sheet

@dataclass(frozen=True)
class Stock:
    width: float
    height: float
    sheet: Sheet
    source: str

def inch(n): return n*25.4

STOCK_PRESETS={
    'Letter · 30 address labels (OL875 geometry)': Stock(inch(2.5935),inch(1),
        Sheet(width=inch(8.5),height=inch(11),left=inch(.21975),right=inch(.21975),
              top=inch(.5),bottom=inch(.5),gap_x=inch(.14),gap_y=0,cols=3,rows=10),
        'https://www.onlinelabels.com/templates/blank/ol875'),
    'Letter · 10 shipping labels (OL125 geometry)': Stock(inch(4),inch(2),
        Sheet(width=inch(8.5),height=inch(11),left=inch(.18),right=inch(.18),
              top=inch(.5),bottom=inch(.5),gap_x=inch(.14),gap_y=0,cols=2,rows=5),
        'https://www.onlinelabels.com/templates/blank/ol125'),
    'A4 · 14 address labels (EU30011 geometry)': Stock(99.1,38.1,
        Sheet(width=210,height=297,left=4.65,right=4.65,top=15.15,bottom=15.15,
              gap_x=2,gap_y=0,cols=2,rows=7),
        'https://uk.onlinelabels.com/templates/blank/eu30011'),
    'A4 · 18 organization labels (EU30014 geometry)': Stock(63.5,46.6,
        Sheet(width=210,height=297,left=7.25,right=7.25,top=8.7,bottom=8.7,
              gap_x=2.5,gap_y=0,cols=3,rows=6),
        'https://uk.onlinelabels.com/templates/blank/eu30014'),
}

def design_template(name):
    if name in STOCK_PRESETS:
        stock=STOCK_PRESETS[name]
        return Document(stock.width,stock.height,sheet=stock.sheet).validate()
    w,h=TEMPLATES[name]
    d=Document(w,h)
    if name.startswith('Blank'): return d
    # Editable synthetic examples, not real customer data or product IDs.
    samples={
        'Shipping':('SHIP TO','Sample Recipient\n123 Example Street\nSample City, ST 00000'),
        'Address':('Sample Recipient','123 Example Street\nSample City, ST 00000'),
        'Inventory':('PART: SAMPLE-001','Description • Qty: 1'),
        'Shelf':('BIN A-01','SAMPLE LOCATION'),
        'Asset':('ASSET ID','SAMPLE-001'),
        'Price':('SAMPLE ITEM','$0.00'),
        'File':('RECORDS','Sample folder'),
        'Name badge':('HELLO','Sample Name'),
        'Storage':('STORAGE','Sample contents'),
    }
    heading,body=samples[name.split()[0]]
    margin=min(2,h/10)
    d.elements=[
        Element(x=margin,y=margin,width=w-2*margin,height=h*.36,
                text=heading,bold=True,font_size=min(15,h*.5),align='center'),
        Element(x=margin,y=h*.42,width=w-2*margin,height=h*.52-margin,
                text=body,font_size=min(11,h*.45),align='center'),
    ]
    return d.validate()
