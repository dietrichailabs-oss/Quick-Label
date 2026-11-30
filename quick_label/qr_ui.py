"""Local QR content builders. URLs are encoded as text, never opened."""
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QFormLayout,QComboBox,QStackedWidget,
    QWidget,QLineEdit,QPlainTextEdit,QCheckBox,QLabel,QDialogButtonBox)
from .codes import qr_matrix,wifi_payload,contact_payload

class QRDialog(QDialog):
    def __init__(self,parent=None,current=''):
        super().__init__(parent); self.setWindowTitle('QR content'); self.resize(460,350)
        layout=QVBoxLayout(self)
        self.mode=QComboBox(); self.mode.addItems(['Plain text / website URL','Contact (vCard)','Wi-Fi configuration'])
        layout.addWidget(self.mode)
        self.stack=QStackedWidget(); layout.addWidget(self.stack)
        page=QWidget(); form=QVBoxLayout(page)
        self.text=QPlainTextEdit(current); form.addWidget(self.text)
        self.stack.addWidget(page)
        page=QWidget(); form=QFormLayout(page); self.contact=[]
        for name in ('First name','Last name','Phone','Email','Organization'):
            e=QLineEdit(); e.setMaxLength(512); form.addRow(name,e); self.contact.append(e)
        self.stack.addWidget(page)
        page=QWidget(); form=QFormLayout(page)
        self.ssid=QLineEdit(); self.ssid.setMaxLength(128); form.addRow('Network name',self.ssid)
        self.password=QLineEdit(); self.password.setMaxLength(512)
        self.password.setEchoMode(QLineEdit.EchoMode.Password); form.addRow('Password',self.password)
        self.security=QComboBox(); self.security.addItems(['WPA','WEP','nopass']); form.addRow('Security',self.security)
        self.hidden=QCheckBox('Hidden network'); form.addRow(self.hidden)
        warning=QLabel('A Wi-Fi QR contains the network password. Saved projects, local recovery files and printed labels can expose it. Only share with intended recipients.')
        warning.setWordWrap(True); form.addRow(warning)
        self.stack.addWidget(page)
        self.mode.currentIndexChanged.connect(self.stack.setCurrentIndex)
        self.security.currentTextChanged.connect(lambda mode:self.password.setEnabled(mode!='nopass'))
        self.error=QLabel(); self.error.setWordWrap(True); layout.addWidget(self.error)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.check); buttons.rejected.connect(self.reject); layout.addWidget(buttons)
        self.payload=None
    def check(self):
        try:
            idx=self.mode.currentIndex()
            if idx==0: value=self.text.toPlainText()
            elif idx==1: value=contact_payload(*(e.text() for e in self.contact))
            else: value=wifi_payload(self.ssid.text(),self.password.text(),self.security.currentText(),self.hidden.isChecked())
            qr_matrix(value)
        except ValueError as exc: self.error.setText(str(exc)); return
        self.payload=value; self.accept()
