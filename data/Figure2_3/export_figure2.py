#!/usr/bin/env python3
"""Export all Figure 2 observations and the displayed averages without rerating.

Uses only Python's standard library. Original archived validation/network files
are read from --experiment-root, ASTRA_EXPERIMENT_ROOT, or the sibling experiment
checkout. No source file or manuscript is modified.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import json
import math
import os
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / 'fig_source/updated/restructured/evaluation'
TARGETS = ['Glycine', 'L_Alanine', 'Serine', 'Threonine', 'Valine',
           'L_Proline', 'Glutamate', 'Arginine']
MODELS = [('gpt41_direct_azure', 'GPT-4.1', 'gpt41'),
          ('gpt5.4_xhigh_azure', 'GPT-5.4', 'gpt54'),
          ('gpt6_xhigh_azure', 'GPT-6 Urey', 'gpt6')]
CONFIGS = {'A': 'Naive', 'B': 'no_research',
           'C': 'deep_research_claudeopus5.5', 'D': 'deep_research_gpt6'}
DISPLAY = {'Naive': ('Naive', 'Single-prompt'),
           'no_research': ('no_research', 'No Report'),
           'deep_research_claudeopus5.5': ('report_supplied', 'Report supplied'),
           'deep_research_gpt6': ('report_supplied', 'Report supplied')}
METRICS = [('validity', 'Reactions validity', 1),
           ('conditions', 'Early-earth condition realism', 1),
           ('step_novelty', 'Reactions novelty', 1),
           ('recall', 'ChemOrigins recall', 5),
           ('novelty', 'ChemOrigins novelty', 5),
           ('atom_charge_balance', 'Atom and charge balance', 5)]
FIELDS = ['figure', 'subplot_position', 'model', 'model_label',
          'configuration', 'configuration_label', 'source_configuration',
          'row_type', 'observation_unit', 'target', 'network_run', 'attempt',
          'reaction_id', 'reference_reaction_id', 'judge_repeat',
          'axis_order', 'metric_key', 'metric', 'score', 'plot_multiplier',
          'plotted_value', 'number_of_targets', 'number_of_networks',
          'weighting', 'status', 'unchecked_reason', 'best_match_reaction_id',
          'best_drfp_similarity', 'source_observation_order', 'source_file', 'source_sha256']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def close(actual, expected, label):
    if not math.isclose(float(actual), float(expected), rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError(f'{label}: {actual!r} != {expected!r}')


def key(row):
    return tuple(row[k] for k in ('model', 'target', 'config'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--experiment-root', type=Path)
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    if args.experiment_root:
        experiment = args.experiment_root.resolve()
    elif os.environ.get('ASTRA_EXPERIMENT_ROOT'):
        experiment = Path(os.environ['ASTRA_EXPERIMENT_ROOT']).expanduser().resolve()
    else:
        experiment = next((ROOT.parent / name for name in
                           ('astra_rebuttal_code', 'Urey_rebuttal_code')
                           if (ROOT.parent / name).is_dir()), None)
    if experiment is None or not experiment.is_dir():
        raise FileNotFoundError('Set --experiment-root to the archived experiment checkout')
    # The archived checkout puts PubChem-processed networks directly under
    # outputs_inchi_corrected/. The release stores them in data/reaction_networks/.
    data = experiment / 'data' if (experiment / 'data/reaction_networks').is_dir() else experiment
    networks = data / ('reaction_networks' if (data / 'reaction_networks').is_dir() else 'outputs_inchi_corrected')
    output = args.output_dir.resolve()
    output.mkdir(parents=True, exist_ok=True)
    manifest = {}
    outputs = {}

    def source(path, role):
        path = path.resolve()
        name = os.path.relpath(path, ROOT)
        if name not in manifest:
            manifest[name] = dict(source_file=name, source_sha256=sha(path), role=role)
        return name, manifest[name]['source_sha256']

    def read_csv(path, role):
        source(path, role)
        with path.open(newline='', encoding='utf-8') as handle:
            reader = csv.DictReader(handle)
            return list(reader), reader.fieldnames

    def read_json(path, role):
        source(path, role)
        return json.loads(path.read_text())

    def write(name, rows, fields=None):
        rows = list(rows)
        fields = fields or list(rows[0])
        path = output / name
        with path.open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        with path.open(newline='', encoding='utf-8') as handle:
            saved = list(csv.DictReader(handle))
        if len(saved) != len(rows):
            raise ValueError(f'CSV round-trip row count differs: {name}')
        outputs[name] = dict(rows=len(rows), sha256=sha(path))

    references, _ = read_csv(ROOT / 'fig_source/updated/final_metrics.csv',
                             'Archived network reference metrics after PubChem API correction only')
    references = [r for r in references if r['config'] in CONFIGS.values() and r['target'] in TARGETS]
    expected = set(itertools.product([m[0] for m in MODELS], TARGETS, CONFIGS.values()))
    if len(references) != 96 or set(map(key, references)) != expected:
        raise ValueError('Reference metrics do not contain the exact 96-network Figure 2 cohort')
    refs = {key(r): r for r in references}
    balance_networks, _ = read_csv(EVAL / 'figure2_balance_networks.csv', 'Network balance counts and input network identities')
    balance_networks = {key(r): r for r in balance_networks if key(r) in expected}
    if set(balance_networks) != expected:
        raise ValueError('Balance network cohort differs')
    raw_steps, step_fields = read_csv(EVAL / 'step_scores.csv', 'Individual judge scores; run means assessment repeat')
    raw_steps = [r for r in raw_steps if (r['model_dir'], r['molecule'].replace('-', '_'), CONFIGS[r['config']]) in expected]
    balances, balance_fields = read_csv(EVAL / 'figure2_balance_reactions.csv', 'Individual reaction balance classifications')
    balances = [r for r in balances if key(r) in expected]
    if len({key(r) + (r['reaction_id'],) for r in balances}) != len(balances):
        raise ValueError('Duplicate reaction balance row')

    individual = []
    rating_groups = defaultdict(lambda: defaultdict(list))
    observed = set()
    for r in raw_steps:
        k = r['model_dir'], r['molecule'].replace('-', '_'), CONFIGS[r['config']]
        identity = k + (r['reaction_id'], int(r['run']))
        if identity in observed:
            raise ValueError('Duplicate reaction assessment')
        observed.add(identity)
        for metric, column in [('validity', 'validity'), ('conditions', 'conditions'), ('step_novelty', 'novelty')]:
            value = int(r[column])
            if value not in range(6):
                raise ValueError('Judge scores must be integers on 0–5')
            rating_groups[k][(metric, int(r['run']))].append(value)

    observation_orders = defaultdict(int)

    def observation(k, metric, value, unit, source_path, **extra):
        model, target, config = k
        model_order = [m[0] for m in MODELS].index(model)
        axis = [m[0] for m in METRICS].index(metric)
        _, metric_label, scale = METRICS[axis]
        display, display_label = DISPLAY[config]
        source_name, source_hash = source(source_path, 'Individual source observations')
        order = ''
        if unit != 'equal_target_mean':
            order_key = k + (metric, extra.get('judge_repeat', ''))
            observation_orders[order_key] += 1
            order = observation_orders[order_key]
        return dict(figure=2, subplot_position=model_order + 1, model=model,
                    model_label=MODELS[model_order][1], configuration=display,
                    configuration_label=display_label, source_configuration=config,
                    row_type='individual', observation_unit=unit, target=target,
                    network_run=refs[k]['run'], attempt=refs[k]['attempt'],
                    axis_order=axis + 1, metric_key=metric, metric=metric_label,
                    score=value, plot_multiplier=scale,
                    plotted_value='' if value == '' else value * scale,
                    source_observation_order=order,
                    source_file=source_name, source_sha256=source_hash, **extra)

    for r in raw_steps:
        k = r['model_dir'], r['molecule'].replace('-', '_'), CONFIGS[r['config']]
        for metric, column in [('validity', 'validity'), ('conditions', 'conditions'), ('step_novelty', 'novelty')]:
            individual.append(observation(k, metric, int(r[column]), 'reaction_in_judge_assessment',
                                          EVAL / 'step_scores.csv', reaction_id=r['reaction_id'], judge_repeat=int(r['run'])))

    balance_groups = defaultdict(list)
    for r in balances:
        if r['status'] not in {'balanced_as_written', 'balanceable', 'unbalanced', 'unchecked'}:
            raise ValueError(f'Unknown balance status: {r["status"]}')
        value = '' if r['status'] == 'unchecked' else int(r['status'] in {'balanced_as_written', 'balanceable'})
        individual.append(observation(key(r), 'atom_charge_balance', value, 'generated_reaction',
                                      EVAL / 'figure2_balance_reactions.csv', reaction_id=r['reaction_id'],
                                      status=r['status'], unchecked_reason=r['unchecked_reason']))
        balance_groups[key(r)].append(r)

    network_rows = []
    for k in sorted(expected):
        ref = refs[k]
        balance = balance_networks[k]
        network_path = networks / Path(ref['path']).relative_to('outputs_inchi_corrected')
        network = read_json(network_path, 'Selected reference network; reaction order and IDs')['network']
        canonical_hash = hashlib.sha256(json.dumps(network, sort_keys=True).encode()).hexdigest()
        if canonical_hash != ref['network_sha256']:
            raise ValueError(f'Network content hash differs: {network_path}')
        reaction_ids = [r['id'] for r in network['reactions']]
        if len(set(reaction_ids)) != len(reaction_ids) or len(reaction_ids) != int(ref['reactions']):
            raise ValueError('Network reaction count or IDs differ')
        for reaction_id in reaction_ids:
            if not all(k + (reaction_id, repeat) in observed for repeat in (1, 2, 3)):
                raise ValueError(f'Missing raw assessment: {k}, {reaction_id}')
        if {r['reaction_id'] for r in balance_groups[k]} != set(reaction_ids):
            raise ValueError('Balance and judge reaction cohorts differ')

        validation_path = data / ref['validation_path']
        validation = read_json(validation_path, 'Archived per-reaction DRFP validation')
        generated_scores, recall_scores = [], []
        if len(validation['reaction_validations']) != len(reaction_ids):
            raise ValueError('Validation reaction count differs')
        for index, r in enumerate(validation['reaction_validations']):
            if r['step'] != index + 1:
                raise ValueError('Validation reaction steps are not in network order')
            match = r['pathway_match']['best_match']
            similarity = float(match['drfp_similarity'])
            generated_scores.append(similarity)
            individual.append(observation(k, 'novelty', 1 - similarity, 'generated_reaction', validation_path,
                                          reaction_id=reaction_ids[index], best_drfp_similarity=similarity,
                                          best_match_reaction_id=match.get('matched_reaction_key', '')))
        for r in validation['reaction_recall']:
            value = float(r['recall_score'])
            recall_scores.append(value)
            individual.append(observation(k, 'recall', value, 'reference_reaction', validation_path,
                                          reference_reaction_id=r['reference_reaction_key'],
                                          best_match_reaction_id=(r.get('best_network_match') or {}).get('reaction_id', '')))
        if len(recall_scores) != int(ref['reference_reactions']):
            raise ValueError('Reference reaction count differs')
        if not all(0 <= s <= 1 for s in generated_scores + recall_scores):
            raise ValueError('DRFP score outside 0–1')
        close(mean(generated_scores), ref['precision'], f'{k}: precision from individual reactions')
        close(1 - mean(generated_scores), ref['novelty'], f'{k}: novelty from individual reactions')
        close(round(sum(recall_scores) / len(recall_scores), 4), ref['recall'], f'{k}: rounded recall from individual reactions')
        counts = Counter(r['status'] for r in balance_groups[k])
        for status in ('balanced_as_written', 'balanceable', 'unbalanced', 'unchecked'):
            close(counts[status], balance['n_' + status], f'{k}: balance count {status}')
        checked = len(reaction_ids) - counts['unchecked']
        close(checked, balance['n_checked'], f'{k}: checked reaction count')
        close((counts['balanced_as_written'] + counts['balanceable']) / checked,
              balance['atom_charge_balance'], f'{k}: balance fraction')
        # Retain the original_* columns for users of the existing export schema.
        row = dict(ref, original_path=ref['path'], original_network_sha256=ref['network_sha256'],
                   original_validation_path=ref['validation_path'],
                   reference_metric_provenance='Archived validation after PubChem API correction only')
        for metric in ('validity', 'conditions', 'step_novelty'):
            row[metric] = mean(mean(rating_groups[k][metric, repeat]) for repeat in (1, 2, 3))
        row.update({name: balance[name] for name in ('n_steps', 'n_checked', 'n_balanced_as_written',
                    'n_balanceable', 'n_unbalanced', 'n_unchecked', 'atom_charge_balance')})
        row.update(judge_repeats=3, judge_network_file=balance['network_file'],
                   judge_network_sha256=balance['network_sha256'],
                   resolved_network_source=os.path.relpath(network_path, ROOT),
                   resolved_validation_source=os.path.relpath(validation_path, ROOT))
        network_rows.append(row)

    saved_means, _ = read_csv(EVAL / 'figure2_step_network_means.csv', 'Packaged network means used for verification')
    saved_means = {key(r): r for r in saved_means}
    for r in network_rows:
        for metric in ('validity', 'conditions', 'step_novelty'):
            close(r[metric], saved_means[key(r)][metric], 'Packaged judge network mean')

    averages = []
    average_fields = None
    combined_averages = []
    for position, (model, label, stem) in enumerate(MODELS, 1):
        packaged, average_fields = read_csv(ROOT / f'fig_source/figure2_{stem}.csv', 'Exact displayed Figure 2 averages')
        if len(packaged) != 18:
            raise ValueError('Expected 18 averaged observations per model')
        for r in packaged:
            field = next(m[0] for m in METRICS if m[1] == r['metric'])
            configs = r['source_configurations'].split(';')
            targets = defaultdict(list)
            selected = [n for n in network_rows if n['model'] == model and n['config'] in configs]
            for n in selected:
                targets[n['target']].append(float(n[field]))
            if set(targets) != set(TARGETS) or any(len(v) != len(configs) for v in targets.values()):
                raise ValueError('Average cohort incomplete')
            calculated = mean(mean(v) for v in targets.values())
            close(calculated, r['mean_value'], 'Exact displayed native mean')
            close(calculated * float(r['plot_multiplier']), r['plotted_value'], 'Exact displayed radar radius')
            item = observation((model, TARGETS[0], configs[0]), field, float(r['mean_value']),
                               'equal_target_mean', ROOT / f'fig_source/figure2_{stem}.csv')
            item.update(row_type='overall_average', configuration=r['configuration'],
                        configuration_label=r['configuration_label'], source_configuration=r['source_configurations'],
                        target='', network_run='', attempt='', number_of_targets=r['number_of_targets'],
                        number_of_networks=r['number_of_networks'], weighting=r['weighting'])
            combined_averages.append(item)
        averages.extend(packaged)

    if len(raw_steps) != 3 * len(balances):
        raise ValueError('Expected three complete assessments per generated reaction')
    individual.sort(key=lambda r: (r['subplot_position'], r['source_configuration'],
                                  TARGETS.index(r['target']), r['axis_order'],
                                  r.get('judge_repeat', 0), r['source_observation_order']))
    write('figure2_scores.csv', combined_averages + individual, FIELDS)
    # The archived recall computation used ordinary floating-point sum in the
    # validation's original reaction order. Preserve that order, since sums
    # exactly near a four-decimal rounding tie can depend on summation order.
    exported_recalls = defaultdict(list)
    with (output / 'figure2_scores.csv').open(newline='', encoding='utf-8') as handle:
        for row in csv.DictReader(handle):
            if row['row_type'] == 'individual' and row['metric_key'] == 'recall':
                exported_recalls[row['model'], row['target'], row['source_configuration']].append(row)
    for k, rows in exported_recalls.items():
        if [int(r['source_observation_order']) for r in rows] != list(range(1, len(rows) + 1)):
            raise ValueError('Exported recall source order differs')
        close(round(sum(float(r['score']) for r in rows) / len(rows), 4), refs[k]['recall'],
              f'{k}: recall reconstructed from saved CSV in source order')
    write('figure2_overall_averages.csv', averages, average_fields)
    write('figure2_raw_judge_scores.csv', raw_steps, step_fields)
    write('figure2_network_scores.csv', network_rows)
    write('figure2_reaction_balance.csv', balances, balance_fields)
    write('figure2_source_manifest.csv', (manifest[name] for name in sorted(manifest)))
    audit = dict(
        selected_networks=96, targets=TARGETS, models=[m[0] for m in MODELS],
        source_configurations=list(CONFIGS.values()), overall_averages=len(averages),
        individual_score_rows=len(individual), raw_judge_reaction_assessment_rows=len(raw_steps),
        raw_judge_scalar_scores=3 * len(raw_steps), generated_reactions=len(balances),
        individual_counts_by_metric=dict(Counter(r['metric_key'] for r in individual)),
        unchecked_balance_reactions=sum(r['status'] == 'unchecked' for r in balances),
        checks=dict(network_hashes_match=True, exact_96_network_cohort=True,
                    all_reactions_have_three_judge_assessments=True,
                    individual_reference_scores_reproduce_network_metrics=True,
                    individual_balance_statuses_reproduce_network_metrics=True,
                    individual_judge_scores_reproduce_network_metrics=True,
                    saved_csv_recalls_preserve_source_order_and_reproduce_network_metrics=True,
                    all_54_means_match_packaged_figure=True, csv_round_trip_row_counts=True),
        numeric_tolerance=1e-12,
        observation_definitions=dict(
            validity='Integer 0–5 reaction rating in one of three repeated judge assessments.',
            conditions='Integer 0–5 reaction rating in one of three repeated judge assessments.',
            step_novelty='Integer 0–5 reaction rating in one of three repeated judge assessments.',
            recall='One reference reaction\'s best DRFP similarity to the generated network; archived per-reaction recall values are rounded to four decimal places.',
            novelty='One minus a generated reaction\'s full-precision best DRFP similarity to the reference; best_drfp_similarity is also supplied.',
            atom_charge_balance='1 for balanced_as_written or balanceable, 0 for unbalanced, blank for unchecked; unchecked reactions are excluded from the denominator.'),
        aggregation='Average judge reactions within assessment, then three assessments within network. ChemOrigins recall uses round(sum(scores)/len(scores), 4) on the archived rounded reference-reaction similarities in ascending source_observation_order within each network; this preserves the original floating-point summation behavior at rounding ties. Novelty is one minus the mean generated-reaction best similarity. Balance is passing/checked. Average the two report sources equally within target for Report supplied, then average eight targets equally. Multiply the three 0–1 metrics by five only for the plotted radius.',
        limitations='Archived individual recall scores are already rounded to four decimals by the original pipeline; no additional averaging or rounding is applied in the individual export. source_observation_order is the one-based archived row order within network, metric and (for judge scores) assessment; restore this order before reproducing native recall rounding. The 24 exact-report control networks and non-Figure-2 targets are outside this figure cohort.',
        exporter_sha256=sha(Path(__file__)), outputs=outputs)
    (output / 'figure2_export_audit.json').write_text(json.dumps(audit, indent=2) + '\n')
    print(json.dumps({k: audit[k] for k in ('selected_networks', 'overall_averages',
          'individual_score_rows', 'raw_judge_reaction_assessment_rows', 'generated_reactions',
          'individual_counts_by_metric', 'unchecked_balance_reactions')}, indent=2))


if __name__ == '__main__':
    main()
