import importlib.util
import pathlib
import unittest
from unittest.mock import patch
import subprocess
import io
from contextlib import redirect_stdout, redirect_stderr

p = pathlib.Path(__file__).resolve().parents[1] / "workstation-connect" / "scripts" / "probe.py"
spec = importlib.util.spec_from_file_location("probe", p)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)

class ProbeTests(unittest.TestCase):
    def setUp(self):
        self.argv = ["lab", "--expect-host", "host.example", "--expect-user", "researcher"]
        self.cfg = subprocess.CompletedProcess([], 0, "hostname host.example\nuser researcher\nport 22\n", "")

    def run_without_display(self, args, responses):
        with patch.object(probe.shutil, "which", return_value="ssh"), patch.object(
             probe.subprocess, "run", side_effect=responses) as call:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                rc = probe.main(args)
            return rc, call.call_args_list

    def test_config_only_no_network(self):
        rc, calls = self.run_without_display(self.argv + ["--config-only"], [self.cfg])
        self.assertEqual(rc, 0)
        self.assertEqual(len(calls), 1)
        self.assertIn("-G", calls[0].args[0])

    def test_wrong_host_refused_before_network(self):
        rc, calls = self.run_without_display(["lab", "--expect-host", "wrong.example",
                                              "--expect-user", "researcher"], [self.cfg])
        self.assertEqual(rc, 4)
        self.assertEqual(len(calls), 1)

    def test_wrong_port_refused_before_network(self):
        rc, calls = self.run_without_display(self.argv + ["--expect-port", "2222"], [self.cfg])
        self.assertEqual(rc, 4)
        self.assertEqual(len(calls), 1)

    def test_auth_failure_not_retried(self):
        rc, calls = self.run_without_display(self.argv, [self.cfg,
                 subprocess.CompletedProcess([], 255, "", "Permission denied")])
        self.assertEqual(rc, 5)
        self.assertEqual(len(calls), 2)
        self.assertIn("BatchMode=yes", calls[1].args[0])
        self.assertIn("StrictHostKeyChecking=yes", calls[1].args[0])

    def test_remote_identity_checked(self):
        rc, _ = self.run_without_display(self.argv, [self.cfg,
             subprocess.CompletedProcess([], 0, "IDENTITY_USER=other\n", "")])
        self.assertEqual(rc, 6)

    def test_success(self):
        rc, _ = self.run_without_display(self.argv, [self.cfg,
             subprocess.CompletedProcess([], 0, "IDENTITY_USER=researcher\n", "")])
        self.assertEqual(rc, 0)

if __name__ == "__main__":
    unittest.main()
