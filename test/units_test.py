#!/usr/bin/env python
#   This file is part of nexdatas - Tango Server for NeXus data writer
#
#    Copyright (C) 2012-2018 DESY, Jan Kotanski <jkotan@mail.desy.de>
#
#    nexdatas is free software: you can redistribute it and/or modify
#    it under the terms of the GNU General Public License as published by
#    the Free Software Foundation, either version 3 of the License, or
#    (at your option) any later version.
#
#    nexdatas is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU General Public License for more details.
#
#    You should have received a copy of the GNU General Public License
#    along with nexdatas.  If not, see <http://www.gnu.org/licenses/>.
# \package test nexdatas
# \file units_test.py
# unittests for the data_units and plot_type channel properties
#
import unittest

from nxsselector.ServerState import ServerState

try:
    from taurus.external.qt import Qt
    APP = Qt.QApplication.instance() or Qt.QApplication([])
except Exception:
    APP = None


class UnitsTest(unittest.TestCase):

    def test_state_properties(self):
        state = ServerState.__new__(ServerState)
        state.properties = {"data_units": {"exp_c01": "mm"}}
        state.setProperties()
        self.assertEqual(state.labelunits, {"exp_c01": "mm"})
        state.labelunits["exp_c02"] = "keV"
        state.getProperties()
        self.assertEqual(state.properties["data_units"],
                         {"exp_c01": "mm", "exp_c02": "keV"})
        state.properties = {}
        state.setProperties()
        self.assertEqual(state.labelunits, {})

    @unittest.skipIf(APP is None, "Qt is not available")
    def test_dialog(self):
        from nxsselector.LDataDlg import LDataDlg
        dform = LDataDlg()
        dform.label = "exp_c01"
        dform.units = "mm"
        dform.addVariables({"data_units": "mm", "data_type": None,
                            "myvar": "1"})
        dform.createGUI()
        # data_units is a channel property, not a variable
        self.assertEqual(dform.variables, {"myvar": "1"})
        self.assertEqual(dform.ui.unitsLineEdit.text(), "mm")
        dform.ui.unitsLineEdit.setText(" keV ")
        dform.accept()
        self.assertEqual(dform.units, "keV")
        dform.ui.unitsLineEdit.setText("")
        dform.accept()
        self.assertEqual(dform.units, "")

    @unittest.skipIf(APP is None, "Qt is not available")
    def test_properties_table(self):
        from nxsselector.PropertiesDlg import PropertiesWg
        wg = PropertiesWg()
        wg.units = {"tango_ds": "deg"}
        wg.types = {"exp_c01": "NX_FLOAT"}
        wg.createGUI()
        table = wg.ui.tableWidget
        headers = [table.horizontalHeaderItem(i).text()
                   for i in range(table.columnCount())]
        self.assertEqual(headers[:3], ["Name", "Type", "Units"])
        rows = dict((table.item(r, 0).text(), r)
                    for r in range(table.rowCount()))
        self.assertEqual(sorted(rows), ["exp_c01", "tango_ds"])
        self.assertEqual(table.item(rows["tango_ds"], 2).text(), "deg")
        self.assertEqual(table.item(rows["exp_c01"], 2).text(), "")
        self.assertEqual(table.item(rows["exp_c01"], 1).text(), "NX_FLOAT")

    def test_state_plot_types(self):
        state = ServerState.__new__(ServerState)
        state.properties = {"plot_type": {"exp_c01": 2}}
        state.setProperties()
        self.assertEqual(state.labelplottypes, {"exp_c01": 2})
        state.labelplottypes["exp_c02"] = 1
        state.getProperties()
        self.assertEqual(state.properties["plot_type"],
                         {"exp_c01": 2, "exp_c02": 1})

    @unittest.skipIf(APP is None, "Qt is not available")
    def test_dialog_plot_type(self):
        from nxsselector.LDataDlg import LDataDlg
        for value, text, result in [
                (None, "Default", None), (1, "Spectrum", 1),
                (2, "Image", 2), (0, "Default", None),
                ("2", "Image", 2), ("x", "Default", None)]:
            dform = LDataDlg()
            dform.label = "exp_c01"
            dform.plottype = value
            dform.addVariables({"plot_type": value, "myvar": "1"})
            dform.createGUI()
            self.assertEqual(dform.variables, {"myvar": "1"})
            self.assertEqual(
                dform.ui.plottypeComboBox.currentText(), text)
            dform.accept()
            self.assertEqual(dform.plottype, result)

    @unittest.skipIf(APP is None, "Qt is not available")
    def test_properties_table_plot_type(self):
        from nxsselector.PropertiesDlg import PropertiesWg
        wg = PropertiesWg()
        wg.plottypes = {"exp_c01": 2, "exp_c02": 1}
        wg.units = {"exp_c03": "mm"}
        wg.createGUI()
        table = wg.ui.tableWidget
        headers = [table.horizontalHeaderItem(i).text()
                   for i in range(table.columnCount())]
        self.assertEqual(headers[:5],
                         ["Name", "Type", "Units", "PlotType", "Shape"])
        values = dict((table.item(r, 0).text(), table.item(r, 3).text())
                      for r in range(table.rowCount()))
        self.assertEqual(values, {"exp_c01": "Image", "exp_c02": "Spectrum",
                                  "exp_c03": ""})

    def test_state_value_ref_vds(self):
        state = ServerState.__new__(ServerState)
        state.properties = {"value_ref_vds": {"lima": False}}
        state.setProperties()
        self.assertEqual(state.labelrefvdss, {"lima": False})
        state.labelrefvdss["pilatus"] = True
        state.getProperties()
        self.assertEqual(state.properties["value_ref_vds"],
                         {"lima": False, "pilatus": True})
        state.properties = {}
        state.setProperties()
        self.assertEqual(state.labelrefvdss, {})

    @unittest.skipIf(APP is None, "Qt is not available")
    def test_dialog_value_ref_vds(self):
        from nxsselector.LDataDlg import LDataDlg
        for value, text, result in [
                (None, "Default", None), (True, "True", True),
                (False, "False", False), ("x", "Default", None)]:
            dform = LDataDlg()
            dform.label = "lima"
            dform.refvds = value
            dform.addVariables({"value_ref_vds": value, "myvar": "1"})
            dform.createGUI()
            # value_ref_vds is a channel property, not a variable
            self.assertEqual(dform.variables, {"myvar": "1"})
            self.assertEqual(dform.ui.refvdsComboBox.currentText(), text)
            dform.accept()
            self.assertEqual(dform.refvds, result)
        dform = LDataDlg()
        dform.label = "lima"
        dform.createGUI()
        dform.ui.refvdsComboBox.setCurrentIndex(
            dform.ui.refvdsComboBox.findText("False"))
        dform.accept()
        self.assertEqual(dform.refvds, False)

    @unittest.skipIf(APP is None, "Qt is not available")
    def test_properties_table_value_refs(self):
        from nxsselector.PropertiesDlg import PropertiesWg
        wg = PropertiesWg()
        wg.refenableds = {"lima": True}
        wg.refpatterns = {"lima": "h5file:///a.h5::/data[{index}]"}
        wg.refvdss = {"lima": False, "pilatus": True}
        wg.createGUI()
        table = wg.ui.tableWidget
        headers = [table.horizontalHeaderItem(i).text()
                   for i in range(table.columnCount())]
        self.assertEqual(headers[-3:], ["RefEnabled", "RefPattern", "RefVDS"])
        rows = dict((table.item(r, 0).text(), r)
                    for r in range(table.rowCount()))
        self.assertEqual(sorted(rows), ["lima", "pilatus"])
        col = dict((hd, i) for i, hd in enumerate(headers))
        self.assertEqual(table.item(rows["lima"], col["RefVDS"]).text(),
                         "False")
        self.assertEqual(table.item(rows["pilatus"], col["RefVDS"]).text(),
                         "True")
        self.assertEqual(
            table.item(rows["lima"], col["RefPattern"]).text(),
            "h5file:///a.h5::/data[{index}]")
        self.assertEqual(
            table.item(rows["pilatus"], col["RefEnabled"]).text(), "")


if __name__ == '__main__':
    unittest.main()
