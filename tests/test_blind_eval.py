"""Exercise the public CLI and its on-disk integrity contract."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / '.claude/skills/experiment-bridge/scripts/blind_eval.py'


def digest(data):
    return 'sha256:' + hashlib.sha256(data).hexdigest()


def fingerprint(record, field):
    body = dict(record)
    del body[field]
    return digest(json.dumps(body, sort_keys=True, separators=(',', ':')).encode())


class BlindEvalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.manifest = self.root / 'research/manifest.json'
        self.receipt = self.root / 'research/receipt.json'
        self.inputs = self.root / 'inputs.json'
        self.labels = self.root / 'labels.csv'
        self.predictions = self.root / 'predictions.jsonl'
        self.inputs.write_text('[{"id":1,"group":"g1"},{"id":2,"group":"g1"}]')
        self.labels.write_text('id,label\n2,private-gold\n1,right\n')
        self.predictions.write_text('{"id":1,"prediction":" right "}\n{"id":2,"prediction":"private-pred"}\n')
        (self.root / 'train.csv').write_text('id,group\n3,g2\n')
        (self.root / 'val.json').write_text('[{"id":4,"group":"g2"}]')
        (self.root / 'model.py').write_text('# model\n')
        (self.root / 'config.json').write_text('{}')

    def cli(self, *args, passed=True):
        result = subprocess.run([sys.executable, SCRIPT, *args, '--root', self.root],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if passed else 1, result.stdout + result.stderr)
        for private in ('private-gold', 'private-pred'):
            self.assertNotIn(private, result.stdout)
        self.assertFalse(result.stderr, result.stderr)
        report = json.loads(result.stdout)
        self.assertIs(report['passed'], passed)
        return report

    def freeze(self, *args, passed=True):
        return self.cli('freeze-split', '--out', self.manifest, '--test-inputs', self.inputs,
                        '--test-labels', self.labels, '--train', 'train.csv', '--val', 'val.json',
                        '--group-field', 'group', *args, passed=passed)

    def score(self, *args, passed=True):
        return self.cli('score', '--manifest', self.manifest, '--predictions', self.predictions,
                        '--receipt', self.receipt, '--code', 'model.py', '--config', 'config.json',
                        '--run-id', 'run-1', *args, passed=passed)

    def verify(self, passed=True):
        return self.cli('verify', '--manifest', self.manifest, '--receipt', self.receipt, passed=passed)

    def test_freeze_formats_hashes_and_counts(self):
        report = self.freeze()
        body = json.loads(self.manifest.read_text())
        self.assertEqual(report['manifest_sha256'], fingerprint(body, 'manifest_sha256'))
        self.assertEqual(report['counts'], {'train': 1, 'val': 1, 'test_inputs': 2, 'test_labels': 2})
        self.assertEqual(report['manifest'], 'research/manifest.json')
        for file in body['files'].values():
            self.assertFalse(Path(file['path']).is_absolute())
            self.assertEqual(file['sha256'], digest((self.root / file['path']).read_bytes()))

    def test_freeze_rejects_invalid_splits(self):
        cases = [
            (self.inputs, '[{"id":1,"group":"g1","label":null}]', 'Label field'),
            (self.labels, 'id,label\n1,right\n', 'sets differ'),
            (self.root / 'train.csv', 'id,group\n2,g2\n', 'Sample ID overlap'),
            (self.root / 'val.json', '[{"id":3,"group":"g2"}]', 'Sample ID overlap'),
            (self.root / 'val.json', '[{"id":4,"group":"g1"}]', 'Group ID overlap'),
            (self.labels, 'id,label\n1,right\n1,left\n', 'Duplicate'),
            (self.inputs, '[{"id":true}]', 'invalid ID'),
            (self.root / 'train.csv', 'id,group\n ,g2\n', 'invalid ID'),
        ]
        for path, data, error in cases:
            with self.subTest(path=path, error=error):
                before = path.read_bytes()
                path.write_text(data)
                self.assertIn(error, ' '.join(self.freeze(passed=False)['errors']))
                self.assertFalse(self.manifest.exists())
                path.write_bytes(before)

    def test_builtin_metrics_history_and_readonly_verify(self):
        self.freeze()
        self.assertEqual(self.score()['metrics'], {'exact_match': 0.5})
        self.assertFalse(self.verify()['repeated_test_eval'])
        # Concurrent attempts must both survive the atomic replacement.
        with ThreadPoolExecutor(max_workers=2) as workers:
            scores = list(workers.map(lambda _: self.score('--metric', 'accuracy'), range(2)))
        self.assertEqual(sorted(s['test_eval_count'] for s in scores), [2, 3])
        self.assertTrue(all(s['repeated_test_eval'] and s['metrics'] == {'accuracy': 0.5} for s in scores))
        before = self.receipt.read_bytes()
        result = self.verify()
        self.assertEqual(result['test_eval_count'], 3)
        self.assertTrue(result['repeated_test_eval'])
        self.assertIn('repeated_test_eval', ' '.join(result['warnings']))
        self.assertEqual(before, self.receipt.read_bytes())
        receipt = json.loads(before)
        self.assertEqual(receipt['latest'], receipt['history'][-1])
        for index, entry in enumerate(receipt['history'], 1):
            self.assertEqual(entry['receipt_sha256'], fingerprint(entry, 'receipt_sha256'))
            self.assertEqual(entry['attempt_index'], index)
            self.assertEqual(entry['run_id'], 'run-1')
            self.assertEqual(entry['isolation_level'], 'protocol-sha256')
            self.assertEqual(entry['code_hashes']['model.py'], digest((self.root / 'model.py').read_bytes()))

    def test_predictions_exact_coverage_and_fields(self):
        self.freeze()
        self.score()
        before = self.receipt.read_bytes()
        for rows in ([1], [1, 1], [1, 2, 3], [1, None]):
            with self.subTest(rows=rows):
                self.predictions.write_text('\n'.join(json.dumps({'id': i, 'prediction': 'private-pred'})
                                                      if i else '{"id":2}' for i in rows))
                self.score(passed=False)
                self.assertEqual(self.receipt.read_bytes(), before)

    def test_custom_scorer_arguments_and_aggregate_only_output(self):
        script = self.root / 'scorer.py'
        script.write_text(
            "import argparse, json, sys\nfrom pathlib import Path\np = argparse.ArgumentParser()\n"
            "for key in ('labels','predictions','id-field','label-field','pred-field'):\n"
            "    p.add_argument('--' + key, required=True)\n"
            "a = p.parse_args()\nassert (a.id_field,a.label_field,a.pred_field) == ('id','label','prediction')\n"
            "assert 'private-gold' in Path(a.labels).read_text()\n"
            "assert 'private-pred' in Path(a.predictions).read_text()\n"
            "print('private-gold', file=sys.stderr)\nprint(json.dumps({'custom': 0.25}))\n"
        )
        self.freeze('--scorer', 'scorer.py')
        self.assertEqual(self.score()['metrics'], {'custom': 0.25})
        self.verify()
        before = self.receipt.read_bytes()
        script.write_text("print('private-gold')")
        self.verify(passed=False)
        self.score(passed=False)
        self.assertEqual(self.receipt.read_bytes(), before)
        for body in ("print('private-pred')", "print('private-gold'); raise SystemExit(1)",
                     """print('{"bad": NaN}')""", """print('{"bad": true}')"""):
            with self.subTest(body=body):
                self.receipt.unlink(missing_ok=True)
                script.write_text(body)
                self.freeze('--scorer', 'scorer.py')
                self.score(passed=False)
                self.assertFalse(self.receipt.exists())

    def test_verify_detects_changed_files_and_score_rejects_changed_freeze(self):
        self.freeze()
        self.score()
        for path in (self.inputs, self.labels, self.manifest, self.predictions,
                     self.root / 'model.py', self.root / 'config.json'):
            with self.subTest(path=path):
                original = path.read_bytes()
                if path == self.manifest:
                    record = json.loads(original)
                    record['id_field'] = 'other'
                    path.write_text(json.dumps(record))
                else:
                    path.write_bytes(original + b' ')
                self.verify(passed=False)
                if path in (self.inputs, self.labels, self.manifest):
                    self.score(passed=False)
                path.write_bytes(original)
        self.verify()

    def test_history_and_latest_tampering_is_never_overwritten(self):
        self.freeze()
        self.score()
        self.score()
        original = self.receipt.read_bytes()
        for field in ('history', 'latest', 'test_eval_count', 'manifest_sha256'):
            with self.subTest(field=field):
                receipt = json.loads(original)
                if field == 'history':
                    receipt[field][0]['metrics'] = {'exact_match': 1}
                elif field == 'latest':
                    receipt[field] = receipt['history'][0]
                elif field == 'manifest_sha256':
                    old = receipt['history'][0]
                    old[field] = 'sha256:' + '0' * 64
                    old['receipt_sha256'] = fingerprint(old, 'receipt_sha256')
                else:
                    receipt[field] = 1
                self.receipt.write_text(json.dumps(receipt))
                tampered = self.receipt.read_bytes()
                self.verify(passed=False)
                self.score(passed=False)
                self.assertEqual(self.receipt.read_bytes(), tampered)


if __name__ == '__main__':
    unittest.main()
