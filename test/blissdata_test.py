#!/usr/bin/env python
#   This file is part of nxselector - NeXus Sardana Selector GUI
#
#    Copyright (C) 2014-2026 DESY, Jan Kotanski <jkotan@mail.desy.de>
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
# \file blissdata_test.py
# unittests for the NeXus options of the sardana Blissdata publisher
#
import json
import unittest

from nxsselector.ServerState import ServerState


class FakeSelector(object):
    """ selector server with the scan environment variables """

    def __init__(self, env=None, blissdata=True):
        #: (:obj:`dict`) macroserver environment
        self.env = dict(env or {})
        #: (:obj:`bool`) the server provides the Blissdata variables
        self.blissdata = blissdata
        #: (:obj:`list`) the stored variables
        self.stored = []

    def scanEnvVariables(self):
        params = ["ScanDir", "ScanFile", "ScanID", "NeXusSelectorDevice"]
        if self.blissdata:
            params += ["NexusWriterOpts", "BlissdataH5Map"]
        return json.dumps(
            dict((k, v) for k, v in self.env.items() if k in params))

    def setScanEnvVariables(self, jdata):
        data = json.loads(jdata)
        self.stored.append(data)
        self.env.update(data)
        return int(self.env.get("ScanID", -1))


class BlissdataNeXusTest(unittest.TestCase):

    def state(self, server, blissdata=2, scanfile=None):
        state = ServerState.__new__(ServerState)
        state._ServerState__dp = server
        state.scanDir = "/tmp/scans"
        state.scanFile = scanfile if scanfile is not None \
            else ["scan.fio", "scan_{ScanID:05d}.nxs"]
        state.server = "p00/nxsrecselector/1"
        state.scanIDEditable = 0
        state.scanID = 0
        state.blissdataNeXus = blissdata
        state.blissdataSupported = True
        return state

    def test_unsupported_does_not_set_the_blissdata_options(self):
        opts = {"nx_save": False}
        server = FakeSelector({"NexusWriterOpts": opts})
        state = self.state(server)
        state.blissdataSupported = False
        state._ServerState__storeEnvData()

        self.assertEqual(len(server.stored), 1)
        self.assertNotIn("BlissdataH5Map", server.stored[0])
        self.assertEqual(server.env["NexusWriterOpts"], opts)

    def test_blissdata_support_by_the_macro_list(self):
        class MacroServer(object):
            MacroList = ["ascan", "nexus_writer_settings"]

        server = FakeSelector()
        server.macroServer = "p00/macroserver/1"
        state = self.state(server)
        state.backend = "sardana"
        state._ServerState__openProxy = lambda name: MacroServer()
        self.assertTrue(state.isBlissdataSupported())

        MacroServer.MacroList = ["ascan"]
        self.assertFalse(state.isBlissdataSupported())

        def broken(name):
            raise Exception("no MacroServer")
        state._ServerState__openProxy = broken
        self.assertFalse(state.isBlissdataSupported())

        state.backend = "bliss"
        state._ServerState__openProxy = lambda name: MacroServer()
        MacroServer.MacroList = ["nexus_writer_settings"]
        self.assertFalse(state.isBlissdataSupported())

    def test_nexus_scan_file(self):
        self.assertEqual(
            ServerState.nexusScanFile(["a.fio", "a.nxs", "b.h5"]), "a.nxs")
        self.assertEqual(ServerState.nexusScanFile("a.H5"), "a.H5")
        self.assertEqual(ServerState.nexusScanFile(["a.fio", "a.dat"]), None)
        self.assertEqual(ServerState.nexusScanFile([]), None)
        self.assertEqual(ServerState.nexusScanFile(None), None)

    def test_unchecked_does_not_set_the_blissdata_options(self):
        opts = {"nx_save": False, "nx_scan_file": "old.h5"}
        server = FakeSelector({"NexusWriterOpts": opts})
        self.state(server, blissdata=0)._ServerState__storeEnvData()

        self.assertEqual(len(server.stored), 1)
        self.assertNotIn("BlissdataH5Map", server.stored[0])
        self.assertEqual(server.env["NexusWriterOpts"], opts)

    def test_checked_sets_the_blissdata_options_and_keeps_the_others(self):
        server = FakeSelector({
            "ScanID": 12,
            "NexusWriterOpts": {"nx_save": False, "nx_single_file": True,
                                "nx_scan_file": "old.h5",
                                "nx_session": "demo"}})
        self.state(server)._ServerState__storeEnvData()

        self.assertEqual(server.env["BlissdataH5Map"], "nxs")
        self.assertEqual(server.env["ScanFile"],
                         ["scan.fio", "scan_{ScanID:05d}.nxs"])
        self.assertEqual(
            server.env["NexusWriterOpts"],
            {"nx_save": True, "nx_single_file": True,
             "nx_scan_file": "scan_{ScanID:05d}.nxs",
             "nx_session": "demo"})

    def test_checked_creates_nexus_writer_opts(self):
        server = FakeSelector()
        self.state(server, scanfile=["scans.h5"])._ServerState__storeEnvData()

        self.assertEqual(
            server.env["NexusWriterOpts"],
            {"nx_save": True, "nx_scan_file": "scans.h5"})

    def test_checked_without_nexus_file_keeps_nx_scan_file(self):
        server = FakeSelector({"NexusWriterOpts": {"nx_scan_file": "a.h5"}})
        self.state(server, scanfile=["scan.fio"])._ServerState__storeEnvData()

        self.assertEqual(
            server.env["NexusWriterOpts"],
            {"nx_save": True, "nx_scan_file": "a.h5"})

    def test_old_server_does_not_overwrite_nexus_writer_opts(self):
        opts = {"nx_save": False, "nx_single_file": False}
        server = FakeSelector({"NexusWriterOpts": opts}, blissdata=False)
        with self.assertLogs("nxsselector.ServerState", "WARNING"):
            self.state(server)._ServerState__storeEnvData()

        self.assertEqual(len(server.stored), 1)
        self.assertEqual(server.stored[0]["BlissdataH5Map"], "nxs")
        self.assertEqual(server.env["NexusWriterOpts"], opts)


if __name__ == '__main__':
    unittest.main()
