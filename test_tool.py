import contextlib, io, json, tempfile, unittest
from pathlib import Path
import explain as X
import rules
import tool


def run(*a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = tool.main(list(a))
    return code, out.getvalue()


def first(text):
    found = X.explain(text)[2]
    return found[0][3] if found else ''


class Rules(unittest.TestCase):
    def test_messages(self):
        for text, part in (('OC: Image OpenCore.efi, no vault provided!', 'signed files'), ('OCABC: Incompatible OpenRuntime r4, require r10', 'different OpenCore versions'), ('OCS: No schema for KernelAndKextPatches at 3 index!', 'does not know'),
                           ('OCS: Missing key HideVerbose, context <Drivers>!', 'lacks settings'), ('OCB: LoadImage failed - Security Violation', 'Secure Boot'), ('[EB|#LOG:EXITBS:START] 2027-01-01T10:00:00', 'hand-over'), ('This version of Mac OS X is not supported on this platform! Reason: Mac-AA95B1DDAB278B95', 'too old'),
                           ('Still waiting for root device', 'lost the disk'), ('kextd stall[0], (60s): \'AppleACPICPU\'', 'SMC'), ('IOConsoleUsers: gIOScreenLockState 3, hs 0, bs 0', 'graphics driver did not start'), ('panic(cpu 0): "cckprng_int_gen: generator has already been sealed"', 'SSDT-CPUR'),
                           ('"Cannot perform kext summary"', 'broken or wrongly ordered'), ('Wrong CD Clock Frequency', 'Ice Lake'), ('MediaKit reports not enough space on device', 'too small'), ('The recovery server could not be contacted.', 'internet'), ('ramrod^^^^^', 'SMC'),
                           ('[ PCI configuration begin ]', 'parts of the PC'), ('OCABC: Memory pool allocation failure - Not Found', 'enough memory')):
            self.assertIn(part, first(text), text)

    def test_every_rule_is_usable(self):
        for pattern, stage, means, todo in rules.RULES:
            self.assertIn(stage, range(len(rules.STAGES)))
            self.assertTrue(means.endswith('.') and todo and all(t.endswith('.') for t in todo), pattern)

    def test_normal_lines_do_not_match(self):
        for t in ('OC: Loaded configuration of 41120 bytes', 'OCABC: MAT support is 1', 'OCABC: All slides are usable!', 'DSMOS has arrived', 'hello'):
            self.assertEqual(first(t), '')


class Logs(unittest.TestCase):
    def test_passed_marks_are_ignored(self):
        text = '[EB|#LOG:EXITBS:START]\n' + 'Darwin Kernel Version 25.0.0\n' * 20 + 'Still waiting for root device\n'
        stage, last, found = X.explain(text)
        self.assertEqual((stage, len(found)), (4, 1))
        self.assertIn('lost the disk', found[0][3])

    def test_sure_findings_come_first(self):
        found = X.explain('OCB: System has no boot entries\n[EB|#LOG:EXITBS:START]')[2]
        self.assertEqual([f[5] for f in found], [True, False])

    def test_padding_and_utf16(self):
        self.assertEqual(X.read(b'OC: a\r\n' + bytes(500)), 'OC: a\r\n')
        self.assertIn('vault', X.read('no vault provided'.encode('utf-16')))

    def test_command(self):
        code, text = run('example.txt')
        self.assertEqual(code, 0)
        self.assertIn('Reached: OpenCore (step 1 of 8)', text)
        self.assertIn('names a driver that is not in', text)
        self.assertEqual(len(json.loads(run('example.txt', '--json')[1])['findings']), 2)
        self.assertEqual(run('--text', 'all is fine')[0], 1)

    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t, 'empty.txt')
            p.write_bytes(bytes(100))
            for a in ([str(p)], [str(Path(t, 'none'))], [], ['x', '--text', 'y']):
                with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                    tool.main(a)


if __name__ == '__main__':
    unittest.main()
