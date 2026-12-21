import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { runInNewContext } from 'node:vm';

// Runs the generated home page's own index and script, so it covers both.
const page = readFileSync(new URL('../docs/index.html', import.meta.url), 'utf8');
const script = page.match(/<script>([\s\S]*?topic-search[\s\S]*?)<\/script>/)[1];
const entries = [...page.matchAll(/<li data-title="([^"]*)"><a href="([^"]*)"/g)];

function setup() {
    let opened;
    const items = entries.map(([, title, href]) => ({
        dataset: { title },
        href,
        hidden: false,
        querySelector: () => ({ click: () => { opened = href; } }),
    }));
    const empty = { hidden: true };
    const results = { hidden: true, querySelectorAll: () => items, querySelector: () => empty };
    const handlers = {};
    const input = { value: '', addEventListener: (type, handler) => { handlers[type] = handler; } };
    runInNewContext(script, {
        document: {
            getElementById: (id) => (id === 'topic-search' ? input : results),
            addEventListener: () => {},
        },
        window: { addEventListener: () => {} },
    });
    const search = (query) => {
        input.value = query;
        handlers.input();
        return items.filter((item) => !item.hidden).map((item) => item.href);
    };
    const enter = () => { handlers.keydown({ key: 'Enter' }); return opened; };
    return { search, enter, results, empty };
}

test('algorithm names link to the section that teaches them', () => {
    const { search } = setup();
    assert.match(search('dijkstra')[0], /^3100_graph-algorithm\.html#dijkstra/);
    for (const query of ['Floyd', 'bellman ford', 'union find', 'DSU']) {
        assert.match(search(query)[0], /^3100_graph-algorithm\.html#/, query);
    }
});

test('words match in any order and chapters rank first', () => {
    const { search } = setup();
    assert.ok(search('tree segment').some((href) => href.startsWith('3001_')));
    assert.equal(search('dp')[0], '3003_dynamic-programming.html');
});

test('empty and unmatched queries, and Enter opening the first result', () => {
    const { search, enter, results, empty } = setup();
    search('  ');
    assert.equal(results.hidden, true);
    assert.deepEqual(search('zzzz'), []);
    assert.equal(empty.hidden, false);
    assert.equal(enter(), undefined);
    const [first] = search('heap');
    assert.equal(enter(), first);
});
