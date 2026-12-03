#!/usr/bin/env python3
"""Freeze evaluation splits, score predictions and verify aggregate evaluation receipts."""
import argparse
from contextlib import contextmanager
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from check_run_records import load_rows


class Invalid(ValueError):
    """A validation message safe to include in the aggregate report."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def digest(path):
    with path.open('rb') as stream:
        sha = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            sha.update(block)
    return 'sha256:' + sha.hexdigest()


def fingerprint(record, field):
    body = {key: value for key, value in record.items() if key != field}
    data = json.dumps(body, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    return 'sha256:' + hashlib.sha256(data).hexdigest()


def relative(root, path):
    return Path(os.path.relpath((root / path).resolve(), root)).as_posix()


def write_json(path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    stream = tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode='w', encoding='utf-8')
    scratch = Path(stream.name)
    try:
        with stream:
            json.dump(record, stream, indent=2, allow_nan=False)
            stream.write('\n')
        os.replace(scratch, path)
    finally:
        scratch.unlink(missing_ok=True)


@contextmanager
def receipt_lock(path):
    # Atomic replacement changes the receipt inode. Serialize writers on a stable sibling.
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('a+b') as stream:
        if os.name == 'nt':
            import msvcrt
            stream.seek(0)
            msvcrt.locking(stream.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX)
        yield


def identifier(row, field):
    value = row.get(field)
    require(type(value) in (str, int) and str(value).strip(), 'Missing or invalid ID field')
    return str(value)


def indexed_rows(path, field, role):
    require(path.suffix.lower() in {'.json', '.jsonl', '.csv'}, f'Unsupported {role} file format')
    try:
        rows = load_rows(path)
    except (ValueError, csv.Error):
        raise Invalid(f'Invalid {role} records') from None
    indexed = {identifier(row, field): row for row in rows}
    require(len(indexed) == len(rows), f'Duplicate sample IDs in {role}')
    return indexed


def freeze(args, report):
    files, counts = report['files'], report['counts']
    manifest = {'files': files, 'counts': counts, 'id_field': args.id_field,
                'label_field': args.label_field, 'group_field': args.group_field}
    ids, groups = {}, {}
    for role in ('test_inputs', 'test_labels', 'train', 'val', 'scorer'):
        name = getattr(args, role)
        if name is None:
            continue
        rel = relative(args.root, name)
        path = args.root / rel
        require(rel != report['manifest'], 'Manifest output overlaps a frozen input')
        file_hash = digest(path)
        files[role] = {'path': rel, 'sha256': file_hash}
        if role == 'scorer':
            continue
        rows = indexed_rows(path, args.id_field, role)
        require(digest(path) == file_hash, f'{role} changed during freeze')
        ids[role] = set(rows)
        counts[role] = len(rows)
        if role == 'test_inputs':
            require(all(args.label_field not in row for row in rows.values()), 'Label field found in test_inputs')
        if role == 'test_labels':
            require(all(args.label_field in row for row in rows.values()), 'Missing label field in test_labels')
        elif args.group_field:
            groups[role] = {identifier(row, args.group_field) for row in rows.values()}
    require(ids['test_inputs'] == ids['test_labels'], 'test_inputs and test_labels sample ID sets differ')
    for left, right in [('train', 'val'), ('train', 'test_inputs'), ('val', 'test_inputs')]:
        require(ids.get(left, set()).isdisjoint(ids.get(right, set())), f'Sample ID overlap: {left} and {right}')
    for role in ('train', 'val'):
        require(groups.get(role, set()).isdisjoint(groups.get('test_inputs', set())), f'Group ID overlap: {role} and test_inputs')
    report['manifest_sha256'] = manifest['manifest_sha256'] = fingerprint(manifest, 'manifest_sha256')
    write_json(args.root / report['manifest'], manifest)


def check_file(root, path, expected, role):
    require(isinstance(path, str) and path, f'Missing {role} path')
    require((root / path).is_file() and digest(root / path) == expected, f'{role} SHA-256 mismatch or missing file')


def checked_manifest(args):
    manifest = json.loads((args.root / args.manifest).read_text(encoding='utf-8'))
    require(isinstance(manifest, dict) and manifest.get('manifest_sha256') == fingerprint(manifest, 'manifest_sha256'),
            'Manifest SHA-256 mismatch')
    files = manifest['files']
    for role in ('test_inputs', 'test_labels', 'scorer'):
        if role != 'scorer' or role in files:
            file = files[role]
            check_file(args.root, file['path'], file['sha256'], role)
    return manifest


def valid_metrics(metrics):
    return (isinstance(metrics, dict) and bool(metrics)
            and all(type(value) is int or (type(value) is float and math.isfinite(value))
                    for value in metrics.values()))


def valid_digest(value):
    return isinstance(value, str) and re.fullmatch(r'sha256:[0-9a-f]{64}', value) is not None


def valid_hash_map(hashes):
    return isinstance(hashes, dict) and all(path and valid_digest(value) for path, value in hashes.items())


def checked_history(receipt_path, manifest):
    receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
    history = receipt['history']
    count = receipt['test_eval_count']
    require(isinstance(history, list) and history and type(count) is int and count == len(history),
            'Invalid receipt history/count')
    files = manifest['files']
    for index, entry in enumerate(history, 1):
        require(isinstance(entry, dict) and entry.get('receipt_sha256') == fingerprint(entry, 'receipt_sha256'),
                'History entry receipt SHA-256 mismatch')
        require(entry['manifest_sha256'] == manifest['manifest_sha256']
                and entry['test_inputs_sha256'] == files['test_inputs']['sha256']
                and entry['test_labels_sha256'] == files['test_labels']['sha256']
                and entry['scorer_sha256'] == files.get('scorer', {}).get('sha256'),
                'Receipt does not match frozen manifest')
        require(type(entry['attempt_index']) is int and entry['attempt_index'] == index
                and entry['repeated_test_eval'] is (index > 1)
                and entry['isolation_level'] == 'protocol-sha256'
                and datetime.fromisoformat(entry['scored_at']).utcoffset() == timezone.utc.utcoffset(None)
                and (entry['run_id'] is None or isinstance(entry['run_id'], str))
                and all(isinstance(entry[key], str) and entry[key] for key in
                        ('manifest_path', 'predictions_path'))
                and valid_digest(entry['predictions_sha256'])
                and all(valid_hash_map(entry[key]) for key in ('code_hashes', 'config_hashes'))
                and valid_metrics(entry['metrics']), 'Invalid receipt entry')
    latest = receipt['latest']
    require(isinstance(latest, dict) and latest == history[-1]
            and latest['receipt_sha256'] == fingerprint(latest, 'receipt_sha256'),
            'Latest receipt entry does not match history')
    return history


def score_metrics(args, manifest, predictions):
    files = manifest['files']
    labels_path = args.root / files['test_labels']['path']
    if 'scorer' in files:
        proc = subprocess.run([sys.executable, str(args.root / files['scorer']['path']),
                               '--labels', str(labels_path), '--predictions', str(args.root / args.predictions),
                               '--id-field', manifest['id_field'], '--label-field', manifest['label_field'],
                               '--pred-field', args.pred_field], capture_output=True, cwd=args.root)
        require(proc.returncode == 0, 'Custom scorer failed')
        try:
            metrics = json.loads(proc.stdout)
        except ValueError:
            raise Invalid('Custom scorer returned invalid JSON') from None
        require(valid_metrics(metrics), 'Custom scorer must return finite numeric metrics')
        return metrics
    require(args.metric in ('accuracy', 'exact_match'), 'Unsupported built-in metric')
    require(predictions, 'Cannot score an empty test set')
    labels = indexed_rows(labels_path, manifest['id_field'], 'test_labels')
    matches = sum(str(row[args.pred_field]).strip() == str(labels[key][manifest['label_field']]).strip()
                  for key, row in predictions.items())
    return {args.metric: matches / len(predictions)}


def score(args, report):
    manifest = checked_manifest(args)
    files = manifest['files']
    predictions_path = relative(args.root, args.predictions)
    receipt_path = (args.root / args.receipt).resolve()
    lock = receipt_path.with_name(receipt_path.name + '.lock')
    code = {relative(args.root, path): digest(args.root / path) for path in args.code}
    config = {relative(args.root, path): digest(args.root / path) for path in args.config}
    inputs = [args.manifest, predictions_path, *code, *config, *(item['path'] for item in files.values())]
    require(all((args.root / path).resolve() not in {receipt_path, lock.resolve()} for path in inputs),
            'Receipt output overlaps an input')
    with receipt_lock(lock):
        history = checked_history(receipt_path, manifest) if receipt_path.exists() else []
        pred_hash = digest(args.root / predictions_path)
        predictions = indexed_rows(args.root / predictions_path, manifest['id_field'], 'predictions')
        test_ids = set(indexed_rows(args.root / files['test_inputs']['path'], manifest['id_field'], 'test_inputs'))
        require(predictions.keys() == test_ids, 'Predictions do not cover the exact test sample ID set')
        require(all(args.pred_field in row for row in predictions.values()), 'Missing prediction field')
        metrics = score_metrics(args, manifest, predictions)
        # Seal only the versions that were checked before the scorer ran.
        require(checked_manifest(args) == manifest, 'Manifest changed during scoring')
        check_file(args.root, predictions_path, pred_hash, 'predictions')
        for hashes in (code, config):
            for path, expected in hashes.items():
                check_file(args.root, path, expected, 'code/config')
        index = len(history) + 1
        entry = {
            'attempt_index': index, 'scored_at': datetime.now(timezone.utc).isoformat(), 'run_id': args.run_id,
            'manifest_path': relative(args.root, args.manifest), 'manifest_sha256': manifest['manifest_sha256'],
            'test_inputs_sha256': files['test_inputs']['sha256'], 'test_labels_sha256': files['test_labels']['sha256'],
            'scorer_sha256': files.get('scorer', {}).get('sha256'),
            'predictions_path': predictions_path, 'predictions_sha256': pred_hash,
            'code_hashes': code, 'config_hashes': config, 'metrics': metrics,
            'repeated_test_eval': index > 1, 'isolation_level': 'protocol-sha256',
        }
        entry['receipt_sha256'] = fingerprint(entry, 'receipt_sha256')
        history.append(entry)
        write_json(receipt_path, {'test_eval_count': index, 'latest': entry, 'history': history})
        report.update(test_eval_count=index, repeated_test_eval=index > 1, metrics=metrics,
                      receipt_sha256=entry['receipt_sha256'])


def verify(args, report):
    history = checked_history(args.root / args.receipt, checked_manifest(args))
    latest = history[-1]
    report.update(test_eval_count=len(history), repeated_test_eval=len(history) > 1)
    if len(history) > 1:
        report['warnings'].append(f'repeated_test_eval: true ({len(history)} recorded test evaluations)')
    check_file(args.root, latest['predictions_path'], latest['predictions_sha256'], 'predictions')
    for role in ('code_hashes', 'config_hashes'):
        for path, expected in latest[role].items():
            check_file(args.root, path, expected, role)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    freeze_cmd = commands.add_parser('freeze-split')
    for flag in ('out', 'test-inputs', 'test-labels'):
        freeze_cmd.add_argument('--' + flag, required=True)
    for flag in ('train', 'val', 'scorer', 'group-field'):
        freeze_cmd.add_argument('--' + flag)
    freeze_cmd.add_argument('--id-field', default='id')
    freeze_cmd.add_argument('--label-field', default='label')
    score_cmd = commands.add_parser('score')
    score_cmd.add_argument('--predictions', required=True)
    score_cmd.add_argument('--pred-field', default='prediction')
    score_cmd.add_argument('--metric', default='exact_match')
    score_cmd.add_argument('--run-id')
    for flag in ('code', 'config'):
        score_cmd.add_argument('--' + flag, action='append', default=[])
    verify_cmd = commands.add_parser('verify')
    for cmd in (score_cmd, verify_cmd):
        cmd.add_argument('--manifest', required=True)
        cmd.add_argument('--receipt', required=True)
    for cmd in (freeze_cmd, score_cmd, verify_cmd):
        cmd.add_argument('--root', type=Path, default=Path('.'))
    args = parser.parse_args()
    report = {'passed': False, 'errors': []}
    try:
        args.root = args.root.resolve()
        if args.command == 'freeze-split':
            report.update(manifest=relative(args.root, args.out), manifest_sha256=None, counts={}, files={})
            freeze(args, report)
        elif args.command == 'score':
            score(args, report)
        else:
            report.update(test_eval_count=0, repeated_test_eval=False, warnings=[])
            verify(args, report)
        report['passed'] = True
    except Invalid as exc:
        report['errors'].append(str(exc))
    except (OSError, KeyError, TypeError, ValueError, AttributeError, RecursionError, RuntimeError):
        # Parser exceptions and failed scorer output can contain individual sample values.
        report['errors'].append('Unreadable file or invalid evaluation record')
    print(json.dumps(report, allow_nan=False))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
