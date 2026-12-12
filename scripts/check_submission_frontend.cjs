/* Test the offline explorer's two interactions without a web server or browser. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

class Element {
    constructor() { this.children = []; }
    addEventListener(event, callback) { this[event] = callback; }
    append(child) { this.children.push(child); }
    replaceChildren() { this.children = []; }
}

const ids = Object.fromEntries(
    ['view', 'heading', 'left', 'right', 'metrics', 'limits', 'source'].map(name => [name, new Element()]),
);
const document = {getElementById: name => ids[name], createElement: () => new Element()};
const html = fs.readFileSync('docs/submission/evidence.html', 'utf8');
const script = html.match(/<script>([\s\S]+)<\/script>/)[1];
const showRows = () => ids.metrics.children.map(row => row.children.map(cell => cell.textContent));

ids.view.value = 'practice';
vm.runInNewContext(script, {document});
const practice = JSON.parse(fs.readFileSync('evaluation/phase4b4/metrics.json', 'utf8'));
assert.equal(ids.metrics.children.length, 5);
assert.deepEqual(showRows()[0], ['Cases completed',
    practice.practice1.case_records + ' / ' + practice.practice1.simulator.attempted,
    practice.practice2.case_records + ' / ' + practice.practice2.simulator.attempted]);
assert.deepEqual(showRows()[1], ['Completed masked investigations',
    String(practice.practice1.latency.masked_reads_completed),
    String(practice.practice2.latency.masked_reads_completed)]);

ids.view.value = 'threshold';
ids.view.change();
const cr = JSON.parse(fs.readFileSync('evaluation/cr001/results.json', 'utf8'));
assert.equal(ids.metrics.children.length, 5);
assert.deepEqual(showRows()[1], ['Eligible ordinary A-04 in fixtures', String(cr.baseline.eligible),
    String(cr.candidate.eligible)]);
assert.deepEqual(showRows()[3], ['Mandatory handover fixtures', String(cr.baseline.mandatory_handover),
    String(cr.candidate.mandatory_handover)]);
assert.equal(ids.source.href, '../../evaluation/cr001/README.md');
console.log('Both views render verified aggregate values and the CR-001 evidence link.');

async function verifyConnectedDisplay() {
    for (const name of ['runtime', 'refresh', 'runtime-state', 'runtime-stages']) ids[name] = new Element();
    let agentAvailable = true;
    vm.runInNewContext(script, {
        document, location: {protocol: 'http:'},
        fetch: async path => {
            assert.equal(path, '/status');
            return agentAvailable ? {ok: true, json: async () => ({
                policy_version: '1.0', audit_ok: true, stages: {'A-04': 'shadow'},
            })} : {ok: false};
        },
    });
    await new Promise(resolve => setImmediate(resolve));
    assert.equal(ids['runtime-state'].textContent, 'Policy 1.0 · Audit intact');
    assert.equal(ids['runtime-stages'].textContent, 'A-04 shadow');
    agentAvailable = false;
    await ids.refresh.click();
    assert.match(ids['runtime-state'].textContent, /Agent status unavailable/);
    assert.equal(ids['runtime-stages'].textContent, '');
    agentAvailable = true;
    await ids.refresh.click();
    assert.equal(ids['runtime-state'].textContent, 'Policy 1.0 · Audit intact');
    console.log('Connected display handles success, failure and recovery without stale stages.');
}
verifyConnectedDisplay().catch(error => {
    console.error(error);
    process.exitCode = 1;
});
