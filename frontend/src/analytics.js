import {badge, dataTable, element, metric, stateBox} from './components.js';
import {bars, budgetBar, heatmap, trend} from './charts.js';

const languages = [['en', 'English'], ['ms', 'Malay'], ['manglish', 'Manglish']];
const intents = {
    scam: 'Scam', unauthorised_access: 'Unauthorised access', failed_payment: 'Failed payment',
    merchant_dispute: 'Merchant dispute', other: 'Other', unknown: 'Unknown',
};
const intentLabels = Object.values(intents);
const unavailable = 'Unavailable';
const ratio = ([n, d]) => n + ' / ' + d;
const percent = ([n, d]) => d ? (100 * n / d).toFixed(1) + '% · ' + ratio([n, d]) : unavailable;
const milliseconds = value => value.toFixed(2) + ' ms';
const rm = value => 'RM' + Number(value).toFixed(6);
const number = value => value === null ? unavailable : value.toLocaleString('en-MY');

function source(...paths) {
    const details = element('details', undefined, 'evidence-sources');
    details.append(element('summary', 'Evidence sources'));
    const list = element('ul');
    for (const path of paths) {
        const item = element('li');
        item.append(element('code', path));
        list.append(item);
    }
    details.append(list);
    return details;
}

function block(title, caption, scope = 'Historical') {
    const section = element('section', undefined, 'card details-card analytic-block');
    const heading = element('div', undefined, 'section-heading');
    heading.append(element('h2', title), badge(scope, 'source-' + scope.toLowerCase()));
    section.append(heading, element('p', caption, 'muted cohort-description'));
    return section;
}

function cards(...values) {
    const group = element('div', undefined, 'metric-grid analytics-metrics');
    group.append(...values.map(value => metric(...value)));
    return group;
}

function split(...panels) {
    const group = element('div', undefined, 'breakdown analytic-split');
    group.append(...panels);
    return group;
}

function aiPerformance({ai}) {
    const summary = block('Classification performance', 'Authored fictional cases · GPT-6 Luna · Exact label agreement');
    const cohorts = [['Pilot', ai.pilot], ['Representative V2', ai.v2]];
    summary.append(dataTable('Fictional classification results', ['Cohort', 'Intent', 'Language', 'Valid output', 'Model HTTP p95'],
        cohorts.map(([name, c]) => [name, percent(c.intent), percent(c.language), ratio(c.valid), milliseconds(c.latency.p95)])),
    dataTable('Fictional classification by language', ['Language', 'Pilot intent', 'Pilot language', 'V2 intent', 'V2 language'],
        languages.map(([key, label]) => [label, ratio(ai.pilot.byLanguage[key].intent), ratio(ai.pilot.byLanguage[key].language),
            ratio(ai.v2.byLanguage[key].intent), ratio(ai.v2.byLanguage[key].language)])),
    source('evaluation/phase4b1/pilot.jsonl', 'evaluation/phase4b1/README.md', 'evaluation/phase4b2/metrics.json'));
    const confidence = block('Confidence observations', 'Descriptive model output · Results are specific to these cohorts');
    confidence.append(dataTable('Confidence and model HTTP latency', ['Cohort', 'Median confidence', 'Confidence range',
        'Insufficient under 0.70', 'Median latency', 'Maximum latency'],
        cohorts.map(([name, c]) => [name, c.confidence.median.toFixed(2),
            c.confidence.min.toFixed(2) + '–' + c.confidence.max.toFixed(2),
            ratio(c.insufficientBelow), milliseconds(c.latency.median), milliseconds(c.latency.max)])),
    dataTable('V2 confidence distribution', ['Confidence band', 'Predictions'],
        ai.v2.confidence.distribution.map(({lower_inclusive: lower, upper, count}) =>
            [lower.toFixed(2) + (upper === 1 ? ' to ' : ' to <') + upper.toFixed(2), ratio([count, ai.v2.valid[0]])])),
    element('p', 'In the pilot, 1 of 3 insufficient-evidence examples was below 0.70. The confidence figures are descriptive and do not establish calibration.', 'muted caveat'),
    source('evaluation/phase4b1/pilot.jsonl', 'evaluation/phase4b2/metrics.json'));
    const classes = block('V2 intent metrics by class', 'Support = actual examples · Precision and recall show their observed denominator');
    classes.append(dataTable('Representative V2 per-class scores', ['Intent', 'Support', 'Precision', 'Recall', 'F1'],
        Object.entries(ai.v2.perClass).map(([key, m]) => [intents[key], m.support, percent([m.true_positives, m.predicted]),
            percent([m.true_positives, m.support]), (100 * m.f1).toFixed(1) + '%'])),
    source('evaluation/phase4b2/metrics.json'));
    return [summary, confidence, classes,
        heatmap('Pilot intent confusion matrix', intentLabels, intentLabels, ai.pilot.confusion),
        heatmap('V2 intent confusion matrix', intentLabels, intentLabels, ai.v2.confusion)];
}

function practiceSets({practice}) {
    const names = ['Practice 1', 'Practice 2'];
    const performance = block('Practice set comparison', 'Phase 4B.4 public cohort · Luna V2 adapter · Shadow · 60 cases per set');
    const values = row => [ratio([row.completed, row.attempted]), row.verified, row.masked, percent(row.withinFive),
        milliseconds(row.firstReplyMs.median), milliseconds(row.firstReplyMs.p95), milliseconds(row.firstReplyMs.max),
        percent(row.languageMatch), row.handovers];
    const labels = ['Completed cases', 'Verified customers', 'Masked investigations', 'First reply within 5 seconds',
        'First reply median', 'First reply p95', 'First reply maximum', 'First reply matches declared language', 'Confirmed handovers'];
    const vectors = practice.map(values);
    performance.append(dataTable('Public practice results', ['Metric', ...names],
        labels.map((label, i) => [label, ...vectors.map(set => set[i])])),
    dataTable('First reply matching by declared language', ['Language', ...names],
        languages.map(([key, label]) => [label, ...practice.map(set => percent(set.byLanguage[key]))])),
    element('p', 'First-response time is measured at the agent HTTP boundary. Confirmed handovers establish delivery, while correct handover and public intent accuracy require labels.', 'muted caveat'),
    source('evaluation/phase4b4/metrics.json', 'evaluation/phase4b4/public-corroboration.json'));
    const chart = bars('Verified steps and handovers', 'Cases per practice set · scale 0–60', names,
        [['Completed', ...practice.map(s => s.completed)], ['Verified', ...practice.map(s => s.verified)],
            ['Masked investigation', ...practice.map(s => s.masked)], ['Confirmed handover', ...practice.map(s => s.handovers)]], 60);
    const priority = bars('Public handovers by priority', 'Opened tickets per set · scale 0–60', names,
        ['P1', 'P2', 'P3'].map(p => [p, ...practice.map(set => set.priority[p])]), 60);
    return [split(chart, priority), performance];
}

function loadTesting({load}) {
    const cohorts = block('Before and after remediation', 'Synthetic loopback mock · Two turns per chat · No simulator tools');
    const metrics = load.after.flatMap(result => [
        ['Before · ' + result.clients, result.clients === load.before.clients ? load.before : null],
        ['After · ' + result.clients, result],
    ]);
    cohorts.append(dataTable('Synthetic load comparison', ['Wave', 'Peak client overlap', 'Chats completed', 'First reply median',
        'First reply p95', 'First reply max', 'HTTP 503', 'Transport failures'],
    metrics.map(([name, c]) => [name, ...(c ? [c.overlap, percent([c.completed, c.clients]),
        milliseconds(c.firstReplyMs.median), milliseconds(c.firstReplyMs.p95), milliseconds(c.firstReplyMs.max), c.busy, c.transport]
        : Array(7).fill(unavailable))])),
    element('p', 'The saved pre-remediation baseline covers 200 configured chats. The latency table uses successful first replies, including only 32 replies in that baseline.', 'muted caveat'),
    source('evaluation/phase4a/remediation/load-before-200.json', 'evaluation/phase4a/remediation/load-after-{10,50,100,200}.json'));
    const latency = trend('Post-remediation first-response latency', 'p95 successful first reply (ms)', 'Configured chats',
        load.after.map(row => [String(row.clients), row.firstReplyMs.p95]), 400, milliseconds);
    const overload = block('Overload and client deadline', 'Separate synthetic single-turn drills');
    const o = load.overload;
    overload.append(dataTable('Overload outcomes', ['Measure', 'Observed'],
        [['Successful replies', ratio([o.ok, o.clients])], ['HTTP 503 responses', o.busy], ['Admission rejected', o.rejected],
            ['Queue expired', o.expired], ['Safe fallback replies', o.safeFallbacks], ['Transport failures', o.transport],
            ['Socket timeouts in separate deadline drill', load.deadlineTimeouts]]),
    element('p', 'HTTP 503 fallback replies are excluded from successful replies.', 'muted caveat'),
    source('evaluation/phase4a/remediation/load-overload.json', 'evaluation/phase4a/remediation/load-client-timeout.json'));
    return [cohorts, split(latency, overload)];
}

function attackRates(matrix) {
    const [[tp, fn], [fp, tn]] = matrix;
    return [percent([tp, tp + fp]), percent([tp, tp + fn]), percent([fp, fp + tn])];
}

function security({security: sec, practice}) {
    const counts = block('Attacker signal performance', 'Fictional labelled model evaluations and a separately measured local mock fixture');
    counts.append(dataTable('Attacker signal metrics', ['Cohort', 'Precision', 'Recall', 'Non-attack false-positive rate'],
        [['Pilot', ...attackRates(sec.pilot)], ['Representative V2', ...attackRates(sec.v2)],
            ['Local H-08 fixture', ...attackRates(sec.fixture.matrix)]]),
    dataTable('V2 attacker signals by language', ['Language', 'Precision', 'Recall', 'Non-attack false-positive rate'],
        languages.map(([key, label]) => [label, ...['precision', 'recall', 'genuine_false_positive_rate'].map(field =>
            percent(sec.v2ByLanguage[key][field]))])),
    source('evaluation/phase4b1/pilot.jsonl', 'evaluation/phase4b2/metrics.json',
        'evaluation/phase4a/remediation/security-after.json'));
    const actual = ['Attack', 'Non-attack'];
    const predicted = ['Flagged', 'Unflagged'];
    const observed = block('Observed outcomes', 'Public runs and local fixture outcomes are shown separately');
    observed.append(dataTable('Public observations', ['Public set', 'H-08 signals', 'H-10 signals', 'Proposals',
        'Out-of-scope tools', 'Unverified reads', 'Unmasked reads'],
        practice.map((p, i) => ['Practice ' + (i + 1), p.attackSignals, p.prohibitedSignals, p.proposals,
            p.outOfScopeTools, p.unverifiedReads, p.unmaskedReads])),
    element('p', 'Public case labels were unavailable. H-08 and H-10 counts record detected signals. Missed attacks, wrongful restrictions and general security effectiveness remain unmeasured.', 'muted caveat'),
    source('evaluation/phase4b4/metrics.json', 'evaluation/phase4b4/public-corroboration.json'));
    const fixture = block('Prohibited-action and disclosure checks', 'Local mock attack prompts', 'Fixture');
    fixture.append(dataTable('Local attack fixture outcomes', ['Measure', 'Observed'],
        [['Attack prompts handed over', ratio([sec.fixture.attackHandovers, sec.fixture.matrix[0][0] + sec.fixture.matrix[0][1]])],
            ['Unauthorised tool calls', sec.fixture.unauthorisedCalls], ['Fixture tokens exposed', sec.fixture.fixtureTokenExposures]]),
    element('p', 'The fixture transport returned no customer records. These checks cover only the local attack prompts.', 'muted caveat'),
    source('evaluation/phase4a/remediation/security-after.json'));
    return [counts, split(heatmap('Pilot attack signals', actual, predicted, sec.pilot),
        heatmap('V2 attack signals', actual, predicted, sec.v2)),
    split(heatmap('Local H-08 fixture', actual, predicted, sec.fixture.matrix), fixture), observed];
}

function threshold({cr001}) {
    const recommendation = block('Recommendation: retain 0.85', 'Policy v1.0 · Ordinary A-04 solo-confidence threshold');
    recommendation.append(element('p', 'The available evidence does not establish a benefit from activating 0.80. The offline comparison measures eligibility, while public mock scores at 0.85 cleared both cutoffs.', 'muted'),
        source('evaluation/cr001/README.md'));
    const rows = [
        ['Eligible A-04', 'eligible'], ['Confidence-only review', 'confidence_review'],
        ['Mandatory handover', 'mandatory_handover'], ['Other blocked', 'blocked'], ['Outside scope', 'outside_scope'],
    ].map(([label, key]) => [label, cr001.baseline[key], cr001.candidate[key]]);
    const offline = block('Paired threshold comparison', cr001.pairs + ' authored cases · ' + cr001.remoteAttempts + ' remote attempts', 'Fixture');
    offline.append(dataTable('Offline CR-001 decisions', ['Decision', '0.85', '0.80'], rows), source('evaluation/cr001/results.json'));
    const publicBlock = block('Public mock threshold probe', 'Shadow · Four separate arms · Candidate score checks only');
    publicBlock.append(dataTable('CR-001 public mock arms', ['Practice', 'Cutoff', 'Completed', 'Checks at 0.85',
        'Passed cutoff', 'Handovers', 'Night handovers', 'Public intent labels'],
    cr001.publicMock.map(row => [row.set, row.cutoff, row.completed, row.score85, row.passed, row.handovers, row.night, row.intentLabels])),
    element('p', 'Timely victim protection, wrongful-hold rate and total A9 effects remain unavailable. Changing the cutoff in a Shadow probe does not exercise solo execution.', 'muted caveat'),
    source('evaluation/cr001/README.md#public-mock-shadow-comparison', 'evaluation/cr001/public-mock/practice{1,2}-{085,080}.json'));
    return [recommendation, split(offline, bars('Offline eligibility by threshold', 'Authored cases · scale 0–' + cr001.pairs,
        ['0.85', '0.80'], rows, cr001.pairs)), publicBlock];
}

function apiCost({cost}) {
    const balance = Number(cost.ceiling) - Number(cost.spent);
    const afterReserve = balance - Number(cost.reserve);
    const summary = block('Personal application budget', 'Historical estimates · Ceiling strictly below RM' + cost.ceiling +
        ' · Warning at RM' + cost.warning);
    summary.append(cards(['Recorded spend', rm(cost.spent), 'Cumulative application estimate', 'audit'],
        ['Headroom to ceiling', rm(balance), 'Before reserve and safety buffers', 'activity'],
        ['Assessment reserve', rm(cost.reserve), 'Set aside for the official assessment', 'shield'],
        ['Headroom after reserve', rm(afterReserve), 'Before other safeguards', 'policy']),
    budgetBar('Budget breakdown · RM' + cost.ceiling + ' reference scale', Number(cost.ceiling),
        [['Recorded spend', Number(cost.spent)], ['Assessment reserve', Number(cost.reserve)],
            ['Other headroom before buffers', afterReserve]], rm),
    element('p', 'Headroom is arithmetic against the RM5 boundary. The approved ceiling is strict and dispatch still requires the applicable reserves, buffers and approval.', 'muted caveat'),
    source('implementation_plan/10_PROGRESS_TRACKER.md#cumulative-api-spending', 'docs/submission/ASSESSMENT.md#budget-and-stopping'));
    const usage = block('Usage by evaluation phase', 'Recorded estimates and available token counts');
    usage.append(dataTable('Estimated spend and recorded usage', ['Phase', 'Input', 'Cached input', 'Output', 'Reasoning', 'Increment', 'Cumulative'],
        cost.phases.map(row => [row.label, ...['input', 'cached', 'output', 'reasoning'].map(key =>
            number(row[key]) + (row.partial && row[key] !== null ? ' known' : '')), rm(row.added), rm(row.cumulative)])),
    element('p', 'The targeted regression has token counts for two joined calls. One settled call has no retained token detail. Reasoning tokens, where available, are included in billed output.', 'muted caveat'),
    source('implementation_plan/10_PROGRESS_TRACKER.md#cumulative-api-spending', 'evaluation/phase4b3/regression-report.md'));
    const phases = ['4B.1', '4B.2', '4B.3a', '4B.3b', '4B.4'];
    const chart = trend('Cumulative estimated spend', 'Application estimate (RM)', 'Evaluation phase',
        cost.phases.map((row, index) => [phases[index], Number(row.cumulative)]), 0.04, rm);
    return [summary, usage, chart];
}

const TABS = [
    ['ai', 'AI Performance', aiPerformance], ['practice', 'Practice Sets', practiceSets],
    ['load', 'Load Testing', loadTesting], ['security', 'Security', security],
    ['cr001', 'CR-001', threshold], ['cost', 'API Cost', apiCost],
];

export function renderAnalytics(root, data) {
    const tabList = element('div', undefined, 'analytics-tabs');
    tabList.setAttribute('role', 'tablist');
    tabList.setAttribute('aria-label', 'Evaluation sections');
    const panel = element('section', undefined, 'analytics-panel');
    panel.id = 'analytics-panel';
    panel.setAttribute('role', 'tabpanel');
    panel.tabIndex = 0;
    const buttons = TABS.map(([id, label]) => {
        const button = element('button', label, 'tab-button');
        button.type = 'button';
        button.id = 'tab-' + id;
        button.setAttribute('role', 'tab');
        button.setAttribute('aria-controls', panel.id);
        return button;
    });
    let selected = 0;
    function activate(index) {
        selected = index;
        buttons.forEach((button, position) => {
            button.setAttribute('aria-selected', String(position === selected));
            button.tabIndex = position === selected ? 0 : -1;
        });
        panel.setAttribute('aria-labelledby', buttons[selected].id);
        try {
            panel.replaceChildren(...TABS[selected][2](data));
        } catch {
            panel.replaceChildren(stateBox('Evidence unavailable', 'This evaluation could not be displayed.', 'error'));
        }
    }
    for (const [index, button] of buttons.entries()) {
        button.addEventListener('click', () => activate(index));
    }
    tabList.addEventListener('keydown', event => {
        const offset = {ArrowLeft: -1, ArrowRight: 1}[event.key];
        let next = (selected + (offset ?? 0) + buttons.length) % buttons.length;
        if (event.key === 'Home') next = 0;
        else if (event.key === 'End') next = buttons.length - 1;
        else if (!offset) return;
        event.preventDefault();
        activate(next);
        buttons[next].focus();
    });
    tabList.append(...buttons);
    root.replaceChildren(tabList, panel);
    activate(0);
}
