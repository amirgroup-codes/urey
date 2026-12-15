"""Rebuild the source data for Supplementary Tables 3b and 4 from the Figure 2 CSVs."""
import csv
from itertools import combinations, product
from pathlib import Path
from statistics import mean

from scipy.stats import false_discovery_control, ttest_rel

HERE = Path(__file__).resolve().parent
MODELS = {'gpt41_direct_azure': 'GPT-4.1', 'gpt5.4_xhigh_azure': 'GPT-5.4', 'gpt6_xhigh_azure': 'GPT-6'}
REPORTS = {'deep_research_claudeopus5.5': 'Claude Report', 'deep_research_gpt6': 'GPT-6 Report'}
SP, NR, R = 'Naive', 'no_research', 'report_supplied'
WORKFLOWS = {SP: 'Single-prompt', NR: 'No Report', R: 'Report supplied'}
METRICS = {'novelty': 'ChemOrigins novelty', 'step_novelty': 'Reaction novelty',
           'validity': 'Reaction validity', 'conditions': 'Early-Earth condition realism',
           'recall': 'ChemOrigins recall', 'atom_charge_balance': 'Atom and charge balance'}
SCALE = {'recall': 5, 'novelty': 5, 'atom_charge_balance': 100}


def read(name):
    with (HERE / name).open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def write(name, rows):
    path = HERE / 'supplementary' / name
    path.parent.mkdir(exist_ok=True)
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(f'{path.name}: {len(rows)} rows')


def main():
    rows = read('figure2_network_scores.csv')
    targets = sorted({r['target'] for r in rows})
    networks = {(r['model'], r['target'], r['config']): r for r in rows}
    if (len(targets) != 8 or len(rows) != 96 or
            set(networks) != set(product(MODELS, targets, [SP, NR, *REPORTS]))):
        raise ValueError('Expected one network per backbone, target and source configuration')
    if any(r['network_sha256'] != r['original_network_sha256'] or
           not r['path'].startswith('outputs_inchi_corrected/') for r in rows):
        raise ValueError('Use the original PubChem-processed networks for all configurations')

    def score(model, target, config, field):
        sources = REPORTS if config == R else [config]
        return mean(float(networks[model, target, src][field]) for src in sources)

    summaries = []
    for config, label in [*REPORTS.items(), (R, 'Both reports')]:
        values = {field: mean(score('gpt6_xhigh_azure', t, config, field) for t in targets)
                  for field in ('recall', 'precision', 'novelty', 'recall_075')}
        summaries.append(dict(report_source=label, n_targets=len(targets),
                              n_networks=len(targets) * (2 if config == R else 1), **values,
                              recall_x5=values['recall'] * 5, novelty_x5=values['novelty'] * 5))

    comparisons, pairs = [], []

    def compare(section, metric, group, a, b):
        if section == 'workflow':
            labels = WORKFLOWS
            group_label = MODELS[group]
        else:
            labels = MODELS
            group_label = WORKFLOWS[group] if group else 'Report supplied minus No Report'

        def observation(side, target):
            if section == 'workflow':
                value = score(group, target, side, metric)
            elif section == 'backbone':
                value = score(side, target, group, metric)
            else:
                value = score(side, target, R, metric) - score(side, target, NR, metric)
            return value * SCALE.get(metric, 1)

        key = ':'.join(filter(None, (section, metric, group, a, b)))
        x = [observation(a, t) for t in targets]
        y = [observation(b, t) for t in targets]
        diffs = [v - u for u, v in zip(x, y)]
        test = ttest_rel(y, x, alternative='two-sided')
        comparisons.append(dict(comparison_id=key, section=section, metric=METRICS[metric],
                                unit='percent' if metric == 'atom_charge_balance' else '0-5',
                                group=group_label, a_label=labels[a], b_label=labels[b],
                                n_pairs=len(targets), mean_a=mean(x), mean_b=mean(y),
                                mean_difference_b_minus_a=mean(diffs), paired_t_statistic=test.statistic,
                                paired_t_df=len(targets) - 1, paired_t_p=test.pvalue))
        for target, u, v, diff in zip(targets, x, y, diffs):
            pairs.append(dict(comparison_id=key, target=target, a=u, b=v, difference_b_minus_a=diff))

    for metric, model in product(METRICS, MODELS):
        for a, b in [(SP, NR), (NR, R), (SP, R)]:
            compare('workflow', metric, model, a, b)
    for metric, configs in [('validity', [SP]), ('atom_charge_balance', WORKFLOWS)]:
        for config in configs:
            for a, b in combinations(MODELS, 2):
                compare('backbone', metric, config, a, b)
    for model in ('gpt41_direct_azure', 'gpt5.4_xhigh_azure'):
        compare('recall_gain', 'recall', '', model, 'gpt6_xhigh_azure')

    # Adjust all three sections together, before rounding any raw P values.
    if len(comparisons) != 68 or len({row['comparison_id'] for row in comparisons}) != 68:
        raise ValueError('Expected 68 distinct comparisons in Supplementary Table 4')
    adjusted = false_discovery_control([row['paired_t_p'] for row in comparisons], method='bh')
    for row, p_bh in zip(comparisons, adjusted):
        row['paired_t_p_bh'] = p_bh

    write('table_3b.csv', summaries)
    write('table_4.csv', comparisons)
    write('table_4_pairs.csv', pairs)


if __name__ == '__main__':
    main()
