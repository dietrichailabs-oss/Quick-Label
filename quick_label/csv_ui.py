"""Local CSV preview and explicit selection; never execute imported strings."""
from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QTableView,
    QPushButton,QDialogButtonBox,QAbstractItemView)

class TableModel(QAbstractTableModel):
    def __init__(self,headers,rows,parent=None):
        super().__init__(parent); self.headers=headers; self.rows=rows
    def rowCount(self,parent=QModelIndex()): return 0 if parent.isValid() else len(self.rows)
    def columnCount(self,parent=QModelIndex()): return 0 if parent.isValid() else len(self.headers)
    def data(self,index,role=Qt.ItemDataRole.DisplayRole):
        if index.isValid() and role==Qt.ItemDataRole.DisplayRole:
            s=self.rows[index.row()][self.headers[index.column()]]
            return s if len(s)<=300 else s[:297]+'...'
        return None
    def headerData(self,section,orientation,role=Qt.ItemDataRole.DisplayRole):
        if role!=Qt.ItemDataRole.DisplayRole: return None
        return self.headers[section] if orientation==Qt.Orientation.Horizontal else str(section+1)

class CsvDialog(QDialog):
    def __init__(self,headers,rows,parent=None,selected=None):
        super().__init__(parent); self.resize(840,520); self.setWindowTitle('CSV records')
        self.rows=rows
        layout=QVBoxLayout(self)
        label=QLabel('Select records to generate. Ctrl-click and Shift-click select multiple rows. Imported data stays local.')
        label.setWordWrap(True); layout.addWidget(label)
        self.table=QTableView(); self.table.setModel(TableModel(headers,rows,self.table))
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setDefaultSectionSize(150)
        layout.addWidget(self.table)
        bar=QHBoxLayout(); layout.addLayout(bar)
        all_btn=QPushButton('Select all'); all_btn.clicked.connect(self.table.selectAll); bar.addWidget(all_btn)
        none=QPushButton('Clear selection'); none.clicked.connect(self.table.clearSelection); bar.addWidget(none)
        self.count=QLabel(); bar.addWidget(self.count); bar.addStretch()
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept); buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.table.selectionModel().selectionChanged.connect(self.refresh)
        if selected is None or len(selected)==len(rows): self.table.selectAll()
        else:
            from PySide6.QtCore import QItemSelectionModel,QItemSelection
            selection=QItemSelection()
            for idx in selected:
                if 0<=idx<len(rows): selection.select(self.table.model().index(idx,0),self.table.model().index(idx,len(headers)-1))
            self.table.selectionModel().select(selection,QItemSelectionModel.SelectionFlag.Select|QItemSelectionModel.SelectionFlag.Rows)
        self.refresh()
    def indices(self): return sorted(i.row() for i in self.table.selectionModel().selectedRows())
    def refresh(self,*_): self.count.setText(f'{len(self.indices())} of {len(self.rows)} records selected')
