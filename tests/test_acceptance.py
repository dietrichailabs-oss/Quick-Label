"""Hosted engineering acceptance; no claims about physical printers or monitors."""
import os,tempfile,unittest
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from pathlib import Path
from PySide6.QtCore import Qt,QPoint,QPointF
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont,QWheelEvent
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtTest import QTest
from pypdf import PdfReader
from unittest.mock import patch,Mock
from quick_label.model import Document,Element
from quick_label.render import configure_device,paint_device,pages_for,single_sheet
from quick_label.window import Window

class AcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([])
    def test_qt_print_device_pdf(self):
        doc=Document(101.6,50.8,elements=[Element(text='PRINT SAMPLE')]); sheet=single_sheet(doc)
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'device.pdf'
            printer=QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(str(path)); configure_device(printer,sheet)
            printer.setFullPage(True)
            progress=[]
            def report(i,n): progress.append((i,n)); return True
            paint_device(printer,sheet,pages_for([doc,doc],sheet),progress=report)
            pages=PdfReader(path).pages
            self.assertEqual(len(pages),2)
            self.assertEqual(progress,[(0,2),(1,2)])
            self.assertAlmostEqual(float(pages[0].mediabox.width),288,delta=.8)
            self.assertAlmostEqual(float(pages[0].mediabox.height),144,delta=.8)
    def test_print_cancel(self):
        doc=Document(); sheet=single_sheet(doc)
        with tempfile.TemporaryDirectory() as td:
            printer=QPrinter(); printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(str(Path(td)/'canceled.pdf'))
            configure_device(printer,sheet)
            with self.assertRaises(InterruptedError):
                paint_device(printer,sheet,pages_for([doc,doc],sheet),progress=lambda i,n:False)
    def test_drag_and_undo(self):
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=True,library_root=td)
            try:
                w.show(); self.app.processEvents(); w.add('text')
                w.zoom.setValue(100); w.snap.setChecked(False); w.guides.setChecked(False)
                self.app.processEvents()
                e=w.doc.elements[0]; initial=(e.x,e.y)
                canvas=w.canvas; origin=canvas.label_origin(); scale=canvas.scale
                start=QPoint(round(origin.x()+(e.x+4)*scale),round(origin.y()+(e.y+4)*scale))
                end=start+QPoint(24,12)
                QTest.mousePress(canvas,Qt.MouseButton.LeftButton,pos=start)
                QTest.mouseMove(canvas,end)
                QTest.mouseRelease(canvas,Qt.MouseButton.LeftButton,pos=end)
                self.assertGreater(w.doc.elements[0].x,initial[0]+3)
                self.assertGreater(w.doc.elements[0].y,initial[1]+1)
                w.undo(); self.assertEqual((w.doc.elements[0].x,w.doc.elements[0].y),initial)
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_border_resize_edges(self):
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=False,library_root=td)
            try:
                w.show(); self.app.processEvents()
                self.assertEqual(w.window_border.edges(QPoint(1,1)),Qt.Edge.LeftEdge|Qt.Edge.TopEdge)
                self.assertEqual(w.window_border.edges(QPoint(w.width()-1,w.height()-1)),Qt.Edge.RightEdge|Qt.Edge.BottomEdge)
                self.assertFalse(w.window_border.edges(QPoint(w.width()//2,w.height()//2)))
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_rulers_change_units_without_changing_geometry(self):
        from quick_label.canvas import ruler_ticks
        ticks_in=ruler_ticks(50.8,4,'in')
        self.assertEqual([label for _,label in ticks_in],['0','0.5','1','1.5','2'])
        for (actual,_),expected in zip(ticks_in,(0,12.7,25.4,38.1,50.8)): self.assertAlmostEqual(actual,expected)
        ticks=ruler_ticks(50.8,4,'mm')
        self.assertEqual(ticks,[(0.0,'0'),(10.0,'10'),(20.0,'20'),(30.0,'30'),(40.0,'40'),(50.0,'50')])
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=True,library_root=td)
            try:
                initial=w.doc.dumps()
                w.unit.setCurrentText('in')
                self.assertEqual(w.canvas.units,'in')
                self.assertAlmostEqual(w.canvas.grid_mm,3.175)
                w.unit.setCurrentText('mm')
                self.assertEqual(w.doc.dumps(),initial)
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_csv_quantity_ui(self):
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=True,library_root=td)
            try:
                w.headers=['part','qty']; w.records=[{'part':'SAMPLE','qty':'3'}]; w.indices=[0]; w.csv_refresh()
                w.quantity.setCurrentText('qty')
                self.assertFalse(w.copies.isEnabled())
                self.assertEqual(len(w.output_labels()),3)
                self.assertIn('3 label(s)',w.batch_count.text())
                w.clear_csv()
                self.assertTrue(w.copies.isEnabled())
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_compact_window_both_themes_and_frames(self):
        # Check real geometry rather than only the configured minimum property.
        for native in (True,False):
            with self.subTest(native_frame=native),tempfile.TemporaryDirectory() as td:
                w=Window(native_frame=native,library_root=td)
                try:
                    w.show(); self.app.processEvents()
                    w.path=Path('long-'+'x'*180+'.qlabel'); w.update_status()
                    for dark in (True,False):
                        w.dark=dark; w.apply_theme()
                        w.resize(950,650); self.app.processEvents()
                        self.assertLessEqual(w.minimumSizeHint().width(),1000)
                        self.assertLessEqual(w.width(),1000)
                        for strip in (w.command_strip,w.design_strip):
                            self.assertGreater(strip.viewport().height(),0)
                            self.assertGreaterEqual(strip.widget().width(),strip.viewport().width())
                            self.assertGreaterEqual(strip.horizontalScrollBar().maximum(),max(0,strip.widget().width()-strip.viewport().width()-1))
                finally:
                    w.saved=w.doc.dumps(); w.close()
    def test_field_token_preserves_geometry_and_pending_edits(self):
        from dataclasses import replace
        for kind in ('qr','barcode','text'):
            with self.subTest(kind=kind),tempfile.TemporaryDirectory() as td:
                w=Window(native_frame=True,library_root=td)
                try:
                    w.add(kind); w.headers=['part']; w.records=[{'part':'SAMPLE'}]; w.indices=[0]; w.csv_refresh()
                    w.field.setCurrentText('part')
                    original=w.doc.elements[0]
                    # Simulate pending values not explicitly applied, including tilt.
                    w.fields['rotation'].setValue(-3.0)
                    w.fields['x'].setValue(8.0)
                    w.text.setPlainText('')
                    w.insert_field_btn.click()
                    expected=replace(original,text='{{part}}')
                    self.assertEqual(w.doc.elements[0],expected)
                    self.assertEqual(w.fields['rotation'].value(),-3.0)
                    self.assertEqual(w.output_labels()[0].elements[0].rotation,original.rotation)
                    # Explicit Apply still supports deliberate rotation.
                    w.fields['rotation'].setValue(15.0)
                    w.apply_element()
                    self.assertEqual(w.doc.elements[0].rotation,15.0)
                    w.insert_field_btn.click()
                    self.assertEqual(w.doc.elements[0].rotation,15.0)
                    w.undo(); self.assertEqual(w.doc.elements[0].rotation,15.0)
                finally:
                    w.saved=w.doc.dumps(); w.close()
    def test_numeric_properties_ignore_wheel(self):
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=True,library_root=td)
            try:
                w.add('qr'); box=w.fields['rotation']; box.setValue(0)
                for delta in (120,-120):
                    event=QWheelEvent(QPointF(5,5),QPointF(5,5),QPoint(),QPoint(0,delta),
                        Qt.MouseButton.NoButton,Qt.KeyboardModifier.NoModifier,Qt.ScrollPhase.NoScrollPhase,False)
                    event.accept(); box.wheelEvent(event)
                    self.assertEqual(box.value(),0)
                    self.assertFalse(event.isAccepted())
                box.stepUp(); self.assertGreater(box.value(),0)
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_selected_printer_validation_and_cancel(self):
        from quick_label import output_ui
        from PySide6.QtWidgets import QDialog
        from PySide6.QtGui import QPageSize
        sheet=single_sheet(Document())
        caps={'sizes':[QPageSize(QPageSize.PageSizeId.Letter)],'colors':[QPrinter.ColorMode.Color,QPrinter.ColorMode.GrayScale],
              'default_color':QPrinter.ColorMode.Color,'resolutions':[300,600],'duplex':[QPrinter.DuplexMode.DuplexNone]}
        printer=Mock(); printer.colorMode.return_value=QPrinter.ColorMode.Color
        printer.duplex.return_value=QPrinter.DuplexMode.DuplexNone
        with patch.object(output_ui.QPrinterInfo,'availablePrinterNames',return_value=['Synthetic printer']), \
             patch.object(output_ui.QPrinterInfo,'defaultPrinterName',return_value='Synthetic printer'), \
             patch.object(output_ui,'printer_capabilities',return_value=caps), \
             patch.object(output_ui,'open_printer',return_value=printer) as opened, \
             patch.object(output_ui,'prepare_selected_printer') as prepare, \
             patch.object(output_ui,'spool_pages') as spool:
            dlg=output_ui.PrintPreviewDialog(None,sheet,[Document()],print_mode=True)
            self.assertEqual(dlg.printer.currentData(),'Synthetic printer')
            dlg.cancel_btn.click(); self.assertEqual(dlg.result(),QDialog.DialogCode.Rejected)
            opened.assert_not_called(); prepare.assert_not_called(); spool.assert_not_called()
            dlg=output_ui.PrintPreviewDialog(None,sheet,[Document()],print_mode=True)
            dlg.copies.setValue(2); dlg.print_btn.click()
            self.assertEqual(dlg.result(),QDialog.DialogCode.Accepted)
            opened.assert_called_once_with('Synthetic printer')
            prepare.assert_called_once_with(printer,sheet,caps['sizes'])
            self.assertEqual(len(dlg.selected_pages),2)
            spool.assert_not_called() # only caller can spool after explicit acceptance
    def test_no_printer_and_unsupported_size_fail_safely(self):
        from quick_label import output_ui
        from PySide6.QtCore import QRectF
        sheet=single_sheet(Document())
        with patch.object(output_ui.QPrinterInfo,'availablePrinterNames',return_value=[]), \
             patch.object(output_ui.QPrinterInfo,'defaultPrinterName',return_value=''), \
             patch.object(output_ui,'open_printer') as opened:
            dlg=output_ui.PrintPreviewDialog(None,sheet,[Document()],print_mode=True)
            self.assertFalse(dlg.print_btn.isEnabled())
            self.assertFalse(dlg.image.pixmap().isNull())
            self.assertIn('No printers',dlg.feedback.text())
            dlg.print_btn.click(); opened.assert_not_called()
        printer=Mock(); printer.pageLayout.return_value.fullRect.return_value=QRectF(0,0,210,297)
        with patch.object(output_ui,'configure_device',side_effect=ValueError('Device refused requested paper size')) as configure:
            with self.assertRaisesRegex(ValueError,'No pages sent'):
                output_ui.prepare_selected_printer(printer,sheet)
            configure.assert_called_once_with(printer,sheet)
    def test_apply_element_button_click_updates_fill_and_rotation(self):
        for native in (True,False):
            with self.subTest(native=native),tempfile.TemporaryDirectory() as td:
                w=Window(native_frame=native,library_root=td)
                try:
                    w.resize(950,650); w.show(); self.app.processEvents()
                    w.add('rectangle'); w.background.setText('#fffff0')
                    w.filled.setChecked(True); w.fields['rotation'].setValue(12)
                    w.right_scroll.ensureWidgetVisible(w.apply_element_btn); self.app.processEvents()
                    self.assertTrue(w.apply_element_btn.isEnabled())
                    self.assertTrue(w.apply_element_btn.isVisible())
                    QTest.mouseClick(w.apply_element_btn,Qt.MouseButton.LeftButton)
                    self.app.processEvents()
                    self.assertEqual(w.doc.elements[0].background,'#fffff0')
                    self.assertTrue(w.doc.elements[0].filled)
                    self.assertEqual(w.doc.elements[0].rotation,12)
                    self.assertIn('applied',w.apply_feedback.text())
                    w.filled.setChecked(False)
                    w.right_scroll.ensureWidgetVisible(w.apply_element_btn)
                    QTest.mouseClick(w.apply_element_btn,Qt.MouseButton.LeftButton)
                    self.assertFalse(w.doc.elements[0].filled)
                    self.assertIn('Filled is off',w.apply_feedback.text())
                    w.undo(); self.assertTrue(w.doc.elements[0].filled)
                finally:
                    w.saved=w.doc.dumps(); w.close()
    def test_apply_qr_fill_changes_actual_rendered_pixels(self):
        from quick_label.render import raster_page
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=True,library_root=td)
            try:
                w.show(); w.add('qr'); w.background.setText('#24ff19'); w.filled.setChecked(True)
                w.right_scroll.ensureWidgetVisible(w.apply_element_btn); self.app.processEvents()
                QTest.mouseClick(w.apply_element_btn,Qt.MouseButton.LeftButton)
                e=w.doc.elements[0]; self.assertTrue(e.filled)
                sheet=single_sheet(w.doc)
                image=raster_page(sheet,pages_for([w.doc],sheet)[0],300)
                self.assertEqual(image.pixelColor(round((e.x+1)*300/25.4),round((e.y+1)*300/25.4)).name(),'#24ff19')
                self.assertEqual(e.rotation,0)
                w.background.setText('#000000')
                with patch.object(w,'error') as error:
                    QTest.mouseClick(w.apply_element_btn,Qt.MouseButton.LeftButton)
                    error.assert_called_once()
                self.assertEqual(w.doc.elements[0].background,'#24ff19')
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_print_preview_pages_and_cancel(self):
        from quick_label import output_ui
        from PySide6.QtWidgets import QDialog
        first=Document(100,50,elements=[Element(kind='rectangle',x=4,y=4,width=15,height=15,filled=True,background='#24ff19')])
        second=Document(100,50); sheet=single_sheet(first)
        with patch.object(output_ui.QPrinterInfo,'availablePrinterNames',return_value=[]), \
             patch.object(output_ui.QPrinterInfo,'defaultPrinterName',return_value=''):
            dlg=output_ui.PrintPreviewDialog(None,sheet,[first,second],print_mode=True)
            try:
                dlg.show(); self.app.processEvents()
                self.assertEqual(dlg.page.maximum(),2)
                self.assertFalse(dlg.image.pixmap().isNull())
                pix=dlg.image.pixmap()
                x,y=round(pix.width()*.10),round(pix.height()*.20)
                self.assertEqual(pix.toImage().pixelColor(x,y).name(),'#24ff19')
                dlg.page.setValue(2); self.app.processEvents()
                self.assertEqual(dlg.image.pixmap().toImage().pixelColor(x,y).name(),'#ffffff')
                QTest.mouseClick(dlg.cancel_btn,Qt.MouseButton.LeftButton)
                self.assertEqual(dlg.result(),QDialog.DialogCode.Rejected)
            finally: dlg.close()
            with patch.object(output_ui.PrintPreviewDialog,'exec',return_value=QDialog.DialogCode.Rejected),patch.object(output_ui,'spool_pages') as send:
                self.assertIsNone(output_ui.preview_and_print(None,sheet,[first,second]))
                send.assert_not_called()
    def test_unified_print_settings_reflow_and_grayscale(self):
        from quick_label import output_ui
        from PySide6.QtGui import QPageSize
        from PySide6.QtWidgets import QDialog
        doc=Document(101.6,76.2,elements=[Element(kind='rectangle',x=4,y=4,width=30,height=30,filled=True,background='#24ff19')])
        caps={'sizes':[QPageSize(QPageSize.PageSizeId.Letter)],'colors':[QPrinter.ColorMode.Color,QPrinter.ColorMode.GrayScale],
              'default_color':QPrinter.ColorMode.Color,'resolutions':[300,600],'duplex':[QPrinter.DuplexMode.DuplexNone]}
        with patch.object(output_ui.QPrinterInfo,'availablePrinterNames',return_value=['Test printer']), \
             patch.object(output_ui.QPrinterInfo,'defaultPrinterName',return_value='Test printer'), \
             patch.object(output_ui,'printer_capabilities',return_value=caps):
            dlg=output_ui.PrintPreviewDialog(None,single_sheet(doc),[doc]*5,print_mode=True)
            dlg.paper.setCurrentText('US Letter')
            self.assertEqual((dlg.sheet.width,dlg.sheet.height),(215.9,279.4))
            self.assertEqual((dlg.sheet.cols,dlg.sheet.rows),(2,3))
            self.assertEqual(len(dlg.pages),1)
            dlg.orientation.setCurrentText('Landscape')
            self.assertEqual((dlg.sheet.width,dlg.sheet.height),(279.4,215.9))
            self.assertTrue(all(d.width==101.6 and d.height==76.2 for page in dlg.pages for d,x,y in page))
            dlg.copies.setValue(2)
            self.assertIn(f'{len(dlg.pages)*2} output page(s)',dlg.summary.text())
            dlg.color.setCurrentText('Grayscale')
            image=dlg.image.pixmap().toImage()
            self.assertTrue(image.isGrayscale())
            dlg.cancel_btn.click(); self.assertEqual(dlg.result(),QDialog.DialogCode.Rejected)
    def test_driver_named_media_and_copy_budget(self):
        from quick_label import output_ui
        from PySide6.QtGui import QPageSize,QPageLayout
        from PySide6.QtCore import QRectF
        from quick_label.layout import Sheet
        sheet=Sheet(width=279.4,height=215.9,cols=1,rows=1)
        size=QPageSize(QPageSize.PageSizeId.Letter)
        layouts=list(output_ui.matching_page_layouts(sheet,[size]))
        self.assertEqual(len(layouts),1)
        self.assertEqual(layouts[0].pageSize().id(),QPageSize.PageSizeId.Letter)
        self.assertEqual(layouts[0].orientation(),QPageLayout.Orientation.Landscape)
        printer=Mock()
        printer.pageLayout.return_value.fullRect.return_value=QRectF(0,0,210,297)
        def accept(layout):
            printer.pageLayout.return_value=layout; return True
        printer.setPageLayout.side_effect=accept
        with patch.object(output_ui,'configure_device') as custom:
            output_ui.prepare_selected_printer(printer,sheet,[size]); custom.assert_not_called()
        self.assertEqual(output_ui.print_job_pages(['a','b'],2,QPrinter.DuplexMode.DuplexNone),['a','b','a','b'])
        with self.assertRaises(ValueError): output_ui.print_job_pages(['a'],2,QPrinter.DuplexMode.DuplexLongSide)
        with self.assertRaises(ValueError): output_ui.print_job_pages(['a']*10000,2,QPrinter.DuplexMode.DuplexNone)
    def test_unified_print_click_to_real_pdf_device(self):
        from quick_label import output_ui
        from PySide6.QtWidgets import QDialog
        from PySide6.QtGui import QPageSize
        doc=Document(101.6,50.8,elements=[Element(text='Synthetic print')])
        sheet=single_sheet(doc)
        caps={'sizes':[],'colors':[],'default_color':None,'resolutions':[],'duplex':[]}
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/'direct-print.pdf'
            printer=QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat); printer.setOutputFileName(str(out))
            def execute(dlg):
                dlg.copies.setValue(2); dlg.print_btn.click()
                self.assertEqual(dlg.result(),QDialog.DialogCode.Accepted)
                return dlg.result()
            with patch.object(output_ui.QPrinterInfo,'availablePrinterNames',return_value=['Synthetic PDF device']), \
                 patch.object(output_ui.QPrinterInfo,'defaultPrinterName',return_value='Synthetic PDF device'), \
                 patch.object(output_ui,'printer_capabilities',return_value=caps), \
                 patch.object(output_ui,'open_printer',return_value=printer), \
                 patch.object(output_ui.PrintPreviewDialog,'exec',execute):
                output_ui.preview_and_print(None,sheet,[doc])
            pages=PdfReader(out).pages
            self.assertEqual(len(pages),2)
            self.assertAlmostEqual(float(pages[0].mediabox.width),288,delta=.8)
            self.assertAlmostEqual(float(pages[0].mediabox.height),144,delta=.8)
    def test_barcode_selector_all_formats_render_at_default_size(self):
        from quick_label.codes import BARCODE_EXAMPLES
        from quick_label.render import raster_page
        from PySide6.QtWidgets import QMessageBox
        from PySide6.QtCore import QBuffer,QIODevice
        from PIL import Image
        from io import BytesIO
        import zxingcpp
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=True,library_root=td)
            try:
                w.show(); w.add('barcode')
                # Exercise the actual editor, not just standalone sample vectors.
                for fmt,value in BARCODE_EXAMPLES.items():
                    with self.subTest(fmt=fmt),patch.object(QMessageBox,'question',return_value=QMessageBox.StandardButton.Yes):
                        w.barcode.setCurrentText(fmt)
                        w.barcode_example_btn.click()
                        self.assertEqual(w.text.toPlainText(),value)
                        w.right_scroll.ensureWidgetVisible(w.apply_element_btn); self.app.processEvents()
                        QTest.mouseClick(w.apply_element_btn,Qt.MouseButton.LeftButton)
                        self.assertEqual(w.doc.elements[0].barcode,fmt)
                        self.assertEqual(w.doc.elements[0].text,value)
                        sheet=single_sheet(w.doc)
                        for dpi in (203,300):
                            im=raster_page(sheet,pages_for([w.doc],sheet)[0],dpi)
                            buf=QBuffer(); buf.open(QIODevice.OpenModeFlag.WriteOnly); self.assertTrue(im.save(buf,'PNG'))
                            result=zxingcpp.read_barcode(Image.open(BytesIO(bytes(buf.data()))).convert('L'))
                            self.assertIsNotNone(result,fmt)
                            actual=result.text
                            if fmt=='UPC-A' and len(actual)==13 and actual.startswith('0'): actual=actual[1:]
                            self.assertEqual(actual,value)
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_barcode_type_preserves_user_data_and_check_digit(self):
        from PySide6.QtWidgets import QMessageBox
        with tempfile.TemporaryDirectory() as td:
            w=Window(native_frame=True,library_root=td)
            try:
                w.add('barcode'); w.text.setPlainText('MY-PART'); self.assertTrue(w.apply_element())
                with patch.object(QMessageBox,'question',return_value=QMessageBox.StandardButton.No):
                    w.barcode.setCurrentText('EAN-13')
                self.assertEqual(w.text.toPlainText(),'MY-PART')
                with patch.object(w,'error') as error:
                    self.assertFalse(w.apply_element()); error.assert_called_once()
                self.assertEqual(w.doc.elements[0].barcode,'Code128')
                self.assertEqual(w.doc.elements[0].text,'MY-PART')
                w.text.setPlainText('400638133393')
                self.assertTrue(w.check_digit_btn.isEnabled()); w.check_digit_btn.click()
                self.assertEqual(w.text.toPlainText(),'4006381333931')
                self.assertTrue(w.apply_element())
                self.assertEqual(w.doc.elements[0].barcode,'EAN-13')
            finally:
                w.saved=w.doc.dumps(); w.close()
    def test_invalid_project_fields(self):
        for raw in ('{"schema":1,"schema":2}', '{"schema":2,"width":1,"height":1,"background":"#ffffff","elements":[{"kind":[]}],"sheet":null}', '{"schema":2,"width":1,"height":1,"background":"#ffffff","elements":[{"barcode":[]}],"sheet":null}'):
            with self.subTest(raw=raw),self.assertRaises(ValueError): Document.loads(raw)
        with self.assertRaises(ValueError): Document.loads('['*2000+']'*2000)

if __name__=='__main__': unittest.main()
