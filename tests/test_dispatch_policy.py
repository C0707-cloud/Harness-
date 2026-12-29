
"""Ensure retired WorkBuddy transports stop before any VM or local side effect."""
import contextlib
import importlib.util
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

PATH=Path(__file__).resolve().parents[1]/"preflight/dispatch-codex-vm.py"
spec=importlib.util.spec_from_file_location("dispatch_policy_under_test",PATH)
dispatch=importlib.util.module_from_spec(spec)
spec.loader.exec_module(dispatch)

class DispatchPolicyTests(unittest.TestCase):
    def test_cli_blocks_all_legacy_workbuddy_entry_points_before_io(self):
        commands=[["workbuddy-suite"],["probe-workbuddy"],
                  ["probe-workbuddy","--auth-probe"]]
        commands += [["run",t,"--transport",transport]
                     for t in dispatch.WB_TASKS for transport in ("vmrun","relay")]
        commands += [["guest","must-not-be-created",t,"configured","0"*64]
                     for t in (*dispatch.WB_TASKS,"probe-workbuddy")]
        for command in commands:
            with self.subTest(command=command),contextlib.ExitStack() as stack:
                stack.enter_context(patch.object(sys,"argv",["dispatch",*command]))
                err=stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
                for name in ("Guest","GuestInfo","host_home","guest_main"):
                    stack.enter_context(patch.object(dispatch,name,side_effect=AssertionError("I/O reached")))
                stack.enter_context(patch.object(dispatch.subprocess,"Popen",side_effect=AssertionError("process reached")))
                with self.assertRaises(SystemExit) as raised:dispatch.main()
                self.assertEqual(raised.exception.code,2)
                self.assertIn("desktop bridge",err.getvalue())

    def test_guest_functions_block_before_filesystem_access(self):
        class NoIOPath:
            def __truediv__(self,other):raise AssertionError("filesystem reached")
            @property
            def name(self):raise AssertionError("filesystem reached")
        for function in (dispatch.guest_main,dispatch.run_guest_trial):
            for task in (*dispatch.WB_TASKS,"probe-workbuddy"):
                with self.subTest(function=function.__name__,task=task):
                    with self.assertRaisesRegex(ValueError,"desktop bridge"):
                        function(NoIOPath(),task,"configured","0"*64)

    def test_other_product_policies_remain_available(self):
        for task in ("T1","T3","T6",*dispatch.DSH_TASKS,*dispatch.DOUBAO_TASKS,"fetch"):
            with self.subTest(task=task):dispatch.ensure_supported_submission(task)

    def test_fetch_help_remains_available_without_vm_access(self):
        with patch.object(sys,"argv",["dispatch","fetch","--help"]),contextlib.redirect_stdout(io.StringIO()) as out:
            with self.assertRaises(SystemExit) as raised:dispatch.main()
        self.assertEqual(raised.exception.code,0)
        self.assertIn("dispatch_id",out.getvalue())

if __name__=="__main__":unittest.main()

