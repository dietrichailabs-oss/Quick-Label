"""Offline, validated symbology inputs. No identifier allocation or network access."""
import re
from functools import lru_cache
from reportlab.graphics.barcode import createBarcodeDrawing
from reportlab.graphics import renderSVG
import qrcode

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
def linear_svg(fmt,value):
    v=validated_value(fmt,value)
    names={'Code39':'Standard39','Code128':'Code128','UPC-A':'UPCA','EAN-13':'EAN13','EAN-8':'EAN8'}
    opts={'value':v,'barWidth':0.96,'barHeight':40,'humanReadable':False,'quiet':True}
    if fmt=='Code39': opts['checksum']=False
    d=createBarcodeDrawing(names[fmt],**opts)
    return renderSVG.drawToString(d).encode('utf-8'),d.width,d.height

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
