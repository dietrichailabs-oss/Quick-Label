"""Physical units are millimeters. Imported documents are strictly data."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from pathlib import Path
from io import BytesIO
import base64, json, math, os, re, tempfile
from PIL import Image
from .layout import Sheet

MAX_PROJECT = 32 * 1024 * 1024
MAX_IMAGE = 8 * 1024 * 1024
MAX_PIXELS = 16_000_000

def unique_object(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise ValueError('Duplicate project field')
        result[key]=value
    return result
KINDS = {'text', 'image', 'barcode', 'qr', 'rectangle', 'circle', 'line'}
FORMATS = {'Code128', 'Code39', 'UPC-A', 'EAN-13', 'EAN-8'}
COLOR = re.compile(r'#[0-9A-Fa-f]{6}\Z')

def number(v, lo, hi):
    if type(v) not in (int, float) or not math.isfinite(v) or not lo <= v <= hi:
        raise ValueError(f'Number must be between {lo} and {hi}')
    return float(v)

def string(v, maxlen):
    if not isinstance(v, str) or len(v) > maxlen: raise ValueError('Invalid text or text length')
    return v

def color(v):
    if not isinstance(v, str) or not COLOR.fullmatch(v): raise ValueError('Invalid RGB color')
    return v

def validate_image(raw):
    if len(raw) > MAX_IMAGE: raise ValueError('Image exceeds 8 MiB')
    try:
        with Image.open(BytesIO(raw)) as im:
            if im.format not in ('PNG','JPEG') or im.width*im.height > MAX_PIXELS:
                raise ValueError('Only PNG/JPEG up to 16 megapixels are supported')
            im.verify()
        with Image.open(BytesIO(raw)) as im: im.load()
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError('Invalid image') from exc
    return raw

def import_image(path):
    with Path(path).open('rb') as f: raw = f.read(MAX_IMAGE + 1)
    return base64.b64encode(validate_image(raw)).decode('ascii')

@dataclass
class Element:
    kind: str = 'text'
    x: float = 3.0
    y: float = 3.0
    width: float = 45.0
    height: float = 10.0
    rotation: float = 0.0
    text: str = 'Text'
    font: str = 'Sans Serif'
    font_size: float = 12.0
    bold: bool = False
    italic: bool = False
    align: str = 'left'
    foreground: str = '#18202b'
    background: str = '#ffffff'
    filled: bool = False
    barcode: str = 'Code128'
    image: str = ''
    def validate(self):
        if not isinstance(self.kind,str) or self.kind not in KINDS: raise ValueError('Unknown element type')
        self.x=number(self.x, -1000, 1000); self.y=number(self.y,-1000,1000)
        self.width=number(self.width,0.1,1000); self.height=number(self.height,0.1,1000)
        self.rotation=number(self.rotation,-360,360); self.font_size=number(self.font_size,1,300)
        string(self.text, 32768); string(self.font,128); color(self.foreground); color(self.background)
        if any(type(v) is not bool for v in (self.bold,self.italic,self.filled)): raise ValueError('Invalid flag')
        if self.align not in ('left','center','right') or not isinstance(self.barcode,str) or self.barcode not in FORMATS: raise ValueError('Invalid element option')
        if self.kind == 'image':
            string(self.image, MAX_IMAGE * 2)
            try: validate_image(base64.b64decode(self.image, validate=True))
            except Exception as exc: raise ValueError('Invalid embedded image') from exc
        elif self.image: raise ValueError('Unexpected image data')
        return self

@dataclass
class Document:
    width: float = 101.6
    height: float = 50.8
    background: str = '#ffffff'
    elements: list[Element] = field(default_factory=list)
    sheet: Sheet | None = None
    def validate(self):
        self.width=number(self.width,1,1000); self.height=number(self.height,1,1000); color(self.background)
        if len(self.elements)>1000: raise ValueError('Too many elements')
        for e in self.elements: e.validate()
        if self.sheet is not None:
            if not isinstance(self.sheet,Sheet): raise ValueError('Invalid sheet')
            list(self.sheet.positions(self.width,self.height,1))
        return self
    def dumps(self):
        self.validate()
        result=json.dumps({'schema':2,**asdict(self)}, ensure_ascii=False, allow_nan=False, indent=2)
        if len(result.encode('utf-8'))>MAX_PROJECT: raise ValueError('Project too large')
        return result
    @classmethod
    def loads(cls, text):
        if len(text.encode('utf-8'))>MAX_PROJECT: raise ValueError('Project too large')
        try:
            d=json.loads(text, object_pairs_hook=unique_object, parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Invalid number')))
        except RecursionError as exc: raise ValueError('Project nesting exceeds limits') from exc
        if not isinstance(d,dict) or type(d.get('schema')) is not int or d['schema'] not in (1,2):
            raise ValueError('Unsupported project schema')
        keys={'schema','width','height','background','elements'}
        if d['schema']==2: keys.add('sheet')
        if set(d)!=keys: raise ValueError('Malformed project schema')
        if not isinstance(d['elements'],list) or len(d['elements'])>1000: raise ValueError('Invalid elements')
        try:
            data=d.get('sheet')
            if data is not None and (not isinstance(data,dict) or set(data)!=set(Sheet.__dataclass_fields__)):
                raise ValueError('Malformed sheet settings')
            sheet=Sheet(**data) if data is not None else None
            return cls(d['width'],d['height'],d['background'],[Element(**e) for e in d['elements']],sheet).validate()
        except (TypeError, KeyError) as exc: raise ValueError('Malformed project') from exc
    @classmethod
    def open(cls, path):
        with Path(path).open('rb') as f: raw=f.read(MAX_PROJECT+1)
        if len(raw)>MAX_PROJECT: raise ValueError('Project too large')
        return cls.loads(raw.decode('utf-8'))
    def save(self,path):
        path=Path(path)
        data=self.dumps().encode('utf-8')
        fd,tmp=tempfile.mkstemp(prefix='.quick-label-',dir=path.parent)
        try:
            with os.fdopen(fd,'wb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,path)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)

# Engineering defaults (not manufacturer-certified commercial sheet presets).
TEMPLATES = {
    'Blank 4 × 2 in': (101.6,50.8), 'Shipping 4 × 6 in': (101.6,152.4),
    'Address 2.625 × 1 in': (66.675,25.4), 'Inventory 50 × 25 mm': (50,25),
    'Shelf / bin 100 × 30 mm': (100,30), 'Asset 50 × 30 mm': (50,30),
    'Price 40 × 25 mm': (40,25), 'File / folder 90 × 15 mm': (90,15),
    'Name badge 90 × 55 mm': (90,55), 'Storage 70 × 40 mm': (70,40),
}
