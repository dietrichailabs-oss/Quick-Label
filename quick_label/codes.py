"""Offline, validated symbology inputs. No identifier allocation or network access."""
import re
from functools import lru_cache
from reportlab.graphics.barcode import createBarcodeDrawing
from reportlab.graphics.shapes import Group, Rect
import qrcode

BARCODE_EXAMPLES={
    'Code128':'PART-001', 'Code39':'ABC-123', 'UPC-A':'036000291452',
    'EAN-13':'4006381333931', 'EAN-8':'96385074',
}
BARCODE_HELP={
    'Code128':'1–128 printable ASCII characters; letters, digits and punctuation.',
    'Code39':'1–80 uppercase letters, digits, spaces or . $ / + % -',
    'UPC-A':'12 digits including check digit; enter your existing product identifier.',
    'EAN-13':'13 digits including check digit; enter your existing product identifier.',
    'EAN-8':'8 digits including check digit; enter your existing product identifier.',
}
RETAIL_LENGTHS={'UPC-A':12,'EAN-13':13,'EAN-8':8}

def complete_check_digit(fmt,body):
    """Calculate only the check digit of a user-supplied identifier body."""
    if fmt not in RETAIL_LENGTHS or not isinstance(body,str) or not re.fullmatch(r'[0-9]+',body) or len(body)!=RETAIL_LENGTHS[fmt]-1:
        raise ValueError('Enter exactly the identifier digits before the check digit.')
    return body+gtin_check(body)

def gtin_check(body):
    if not re.fullmatch(r'[0-9]+',body): raise ValueError('GTIN requires ASCII digits')
    return str((-sum(int(c)*(3 if i%2==0 else 1) for i,c in enumerate(reversed(body))))%10)

def validated_value(fmt,value):
    if not isinstance(value,str): raise ValueError('Barcode value must be text')
    retail={'UPC-A':12,'EAN-13':13,'EAN-8':8}
    if fmt in retail:
        size=retail[fmt]
        if not re.fullmatch(r'[0-9]+',value) or len(value)!=size:
            raise ValueError(f'{fmt} needs an existing {size}-digit identifier including its check digit')
        if gtin_check(value[:-1])!=value[-1]: raise ValueError('Incorrect check digit')
        return value[:-1]
    if fmt=='Code39':
        if not re.fullmatch(r'[A-Z0-9 .$/+%-]{1,80}',value): raise ValueError('Code 39 requires 1–80 supported uppercase characters')
    elif fmt=='Code128':
        if not re.fullmatch(r'[ -~]{1,128}',value): raise ValueError('Code 128 requires 1–128 printable ASCII characters')
    else: raise ValueError('Unsupported symbology')
    return value

@lru_cache(maxsize=128)
def linear_bars(fmt,value):
    """Return black rectangles (x, y, w, h) in point units, with quiet zones.

    Consume the trusted ReportLab generator's expanded vector primitives instead
    of asking a second renderer to interpret its SVG. Retail UPC-A output from
    ReportLab may omit trailing quiet space, so normalize both edges explicitly.
    """
    v=validated_value(fmt,value)
    names={'Code39':'Standard39','Code128':'Code128','UPC-A':'UPCA','EAN-13':'EAN13','EAN-8':'EAN8'}
    # Conservative initial minimum X dimension (approx. 0.339 mm).
    opts={'value':v,'barWidth':0.96,'barHeight':40,'humanReadable':False,'quiet':True}
    if fmt=='Code39': opts['checksum']=False
    d=createBarcodeDrawing(names[fmt],**opts)
    def visit(node):
        if isinstance(node,Group):
            if tuple(node.transform)!=(1,0,0,1,0,0):
                raise ValueError('Unexpected barcode geometry transform')
            for child in node.contents:
                yield from visit(child)
        elif isinstance(node,Rect):
            if node.fillColor is not None:
                if (node.fillColor.red,node.fillColor.green,node.fillColor.blue)!=(0,0,0):
                    raise ValueError('Unexpected barcode fill color')
                if node.width<=0 or node.height<=0: raise ValueError('Invalid barcode rectangle')
                yield (node.x,d.height-node.y-node.height,node.width,node.height)
        else:
            raise ValueError('Unexpected barcode vector primitive')
    bars=tuple(visit(d.expandUserNodes()))
    if not bars: raise ValueError('Barcode generator returned no bars')
    left=min(x for x,y,w,h in bars)
    right=max(x+w for x,y,w,h in bars)
    quiet=max(18.0,11*opts['barWidth'])
    width=right-left+2*quiet
    return tuple((x-left+quiet,y,w,h) for x,y,w,h in bars),width,d.height

@lru_cache(maxsize=128)
def linear_svg(fmt,value):
    """Compatibility SVG output: standalone local geometry, no external DTD."""
    bars,w,h=linear_bars(fmt,value)
    rects=''.join(f'<rect x="{x:.8f}" y="{y:.8f}" width="{bw:.8f}" height="{bh:.8f}"/>' for x,y,bw,bh in bars)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><g fill="black">{rects}</g></svg>'
    return svg.encode('utf-8'),w,h

def qr_matrix(value):
    if not isinstance(value,str) or not value or len(value.encode('utf-8'))>2048: raise ValueError('QR requires 1–2048 UTF-8 bytes')
    qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=1,border=4)
    try: qr.add_data(value); qr.make(fit=True)
    except qrcode.exceptions.DataOverflowError as exc: raise ValueError('QR data exceeds capacity') from exc
    return qr.get_matrix()

def wifi_payload(ssid,password,security='WPA',hidden=False):
    if not ssid or security not in ('WPA','WEP','nopass'): raise ValueError('Invalid Wi-Fi configuration')
    def esc(s): return ''.join('\\'+c if c in '\\;,":' else c for c in s)
    return f'WIFI:T:{security};S:{esc(ssid)};P:{esc(password if security!="nopass" else "")};H:{str(bool(hidden)).lower()};;'


def contact_payload(first,last,phone='',email='',organization=''):
    """Create an escaped vCard 3.0 QR payload, without contacting a service."""
    values=(first,last,phone,email,organization)
    if any(not isinstance(v,str) or len(v)>512 for v in values):
        raise ValueError('Contact fields must be text up to 512 characters')
    if not (first.strip() or last.strip()): raise ValueError('Enter a contact name')
    def esc(value):
        value=value.replace('\\','\\\\').replace('\r\n','\n').replace('\r','\n')
        return value.replace('\n','\\n').replace(';','\\;').replace(',','\\,')
    lines=['BEGIN:VCARD','VERSION:3.0',f'N:{esc(last)};{esc(first)};;;',
           f'FN:{esc(" ".join(x for x in (first,last) if x))}']
    if phone: lines.append('TEL:'+esc(phone))
    if email: lines.append('EMAIL:'+esc(email))
    if organization: lines.append('ORG:'+esc(organization))
    lines.append('END:VCARD')
    payload='\r\n'.join(lines)+'\r\n'
    qr_matrix(payload)
    return payload
