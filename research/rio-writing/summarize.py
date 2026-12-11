"""再生成を行わず、保存したモデル採点と固定行の一致を検算する。"""
import json
from collections import Counter
from pathlib import Path

RUN = Path(__file__).resolve().parent / "run-01"


def read(name):
    return json.loads((RUN / f"{name}.json").read_text(encoding="utf-8"))


def summarize(order_file, judges):
    order = read(order_file)
    ratings = [read(name) for name in judges]
    criteria, prompts = read("criteria"), read("prompts")
    samples = {condition: read(condition)
               for choices in order.values() for condition in choices.values()}
    assert all(rating.keys() == order.keys() for rating in ratings)
    print(f"\n{order_file}   T=共通課題、H/X=追加課題")
    for name, rating in zip(judges, ratings):
        counts, pairs = {}, Counter()
        for task, choices in order.items():
            assert task in prompts and task in criteria
            assert rating[task].keys() == choices.keys()
            by_condition = {}
            for label, condition in choices.items():
                assert isinstance(samples[condition][task], str)
                item = rating[task][label]
                assert type(item['score']) is int and item['score'] in (0, 1, 2)
                assert type(item['critical']) is bool and item['reason'].strip()
                assert not item['critical'] or item['score'] == 0
                group = counts.setdefault((task[0], condition), Counter())
                group[item['score']] += 1
                group['重大'] += item['critical']
                by_condition[condition] = item['score']
            if 'final' in by_condition and 'plain' in by_condition:
                delta = by_condition['final'] - by_condition['plain']
                pairs[(delta > 0) - (delta < 0)] += 1
        for (suite, condition), count in sorted(counts.items()):
            print(name, suite, condition, '満/軽微/未達', *[count[n] for n in (2, 1, 0)],
                  '重大', count['重大'])
        if pairs:
            print('通常生成との対比較 改善/同点/低下', *[pairs[n] for n in (1, 0, -1)])
    equal = sum(ratings[0][k][l]['score'] == ratings[1][k][l]['score']
                for k, choices in order.items() for l in choices)
    print('採点一致', equal, '/', sum(map(len, order.values())))


if __name__ == "__main__":
    prompts = read('prompts')
    assert prompts.keys() == read('criteria').keys()
    for condition in ('plain', 'initial', 'revised', 'final'):
        lines = read(condition)['T09'].splitlines()
        original = prompts['T09'].splitlines()[1:]
        assert len(lines) == 3 and lines[0] == original[0] and lines[2] == original[2]
    print('T09 全4条件で指定外の行が完全一致')
    summarize('order', ['judge1', 'judge2'])
    summarize('order-final', ['judge-final1', 'judge-final2'])
