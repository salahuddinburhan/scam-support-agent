import {element, stateBox} from './components.js';
import {ACTIONS, checkEvidence, checkStatus, getJSON} from './data.js';
import {renderAnalytics} from './analytics.js';

// URS A8: a P1 handover means funds are at risk now, with a 5-minute decision target.
const P1_MINUTES = 5;
const pages = [['overview', 'Overview'], ['evaluation', 'Evaluation']];

const byId = id => document.getElementById(id);
const links = new Map();
const connection = byId('connection');
const refresh = byId('refresh');
const nav = byId('navigation');

for (const [id, title] of pages) {
    const link = element('a', title);
    link.href = '#' + id;
    link.addEventListener('click', () => {
        if (location.hash === link.hash) byId('content').focus();
    });
    nav.append(link);
    links.set(id, {link, title});
}
const explorer = element('a', 'Evaluation Explorer', 'explorer');
explorer.href = '/';
nav.append(explorer);

function activatePage(focus = false) {
    const id = location.hash.slice(1);
    const selected = links.has(id) ? id : 'overview';
    if (id && id !== 'content' && selected !== id) window.history.replaceState(null, '', '#overview');
    for (const [key, {link}] of links) {
        if (key === selected) link.setAttribute('aria-current', 'page');
        else link.removeAttribute('aria-current');
    }
    for (const [key] of pages) byId(key).hidden = key !== selected;
    document.title = links.get(selected).title + ' | SelamatPay fraud operations';
    if (focus) {
        byId('content').focus({preventScroll: true});
        window.scrollTo(0, 0);
    }
}
window.addEventListener('hashchange', () => {
    if (location.hash !== '#content') activatePage(true);
});
activatePage();

const of = (part, whole) => part + ' of ' + whole;
const total = (rows, key) => rows.reduce((sum, row) => sum + row[key], 0);

function append(parent, ...children) {
    parent.append(...children);
    return parent;
}

function strongText(before, value, after = '', className) {
    const span = element('span');
    const strong = element('strong', value, className);
    span.append(before, strong, after);
    return span;
}

/* Hero: each hold proposal timed against the P1 window */

function headline({day, night}) {
    const all = shift => shift.minutes.length > 0 && shift.held === shift.minutes.length;
    const some = shift => shift.minutes.length > 0 && shift.held < shift.minutes.length;
    if (all(day) && some(night)) return 'Day reviewers beat settlement. Night reviewers did not.';
    if (all(night) && some(day)) return 'Night reviewers beat settlement. Day reviewers did not.';
    if (all(day) && all(night)) return 'Every approved hold worked before settlement.';
    return 'Reviewer decision time against settlement';
}

function lane(minutes, shift, scale, index) {
    const row = element('div', undefined, 'lane');
    const label = element('span', undefined, 'lane-name');
    label.append(element('span', 'Proposal ', 'long'), String(index + 1));
    const track = element('div', undefined, 'track');
    track.setAttribute('aria-hidden', 'true');
    const band = element('div', undefined, 'window');
    band.style.width = (P1_MINUTES / scale * 100) + '%';
    const run = element('div', undefined, 'run ' + shift);
    run.style.width = (minutes / scale * 100) + '%';
    run.style.setProperty('--i', index);
    track.append(band, run);
    row.append(label, track, element('span', minutes + ' min', 'lane-time num'));
    return row;
}

function renderRace({run, timing}) {
    const race = byId('race');
    const {day, night} = timing;
    const minutes = [...day.minutes, ...night.minutes];
    byId('race-title').textContent = headline(timing);
    byId('race-lede').textContent = 'Each line is one A-04 hold proposal from the ' + run + ' practice runs, timed from the moment the agent '
        + 'proposed it to the reviewer\'s decision. A P1 payment should be decided within ' + P1_MINUTES + ' minutes, before it settles.';
    const tally = byId('tally');
    tally.replaceChildren();
    for (const [label, shift] of [['Day shift', day], ['Night shift', night]]) {
        const value = element('dd', of(shift.held, shift.minutes.length), 'num');
        value.append(element('small', 'held'));
        tally.append(element('dt', label), value);
    }
    if (!minutes.length) {
        race.replaceChildren(stateBox('No hold proposals', 'These practice runs produced no A-04 proposals to time.'));
        return;
    }
    const scale = Math.max(25, Math.ceil(Math.max(...minutes) / 5) * 5);
    const ticks = element('div', undefined, 'ticks');
    for (let minute = 0; minute <= scale; minute += 5) {
        const tick = element('span', String(minute));
        tick.style.left = (minute / scale * 100) + '%';
        ticks.append(tick);
    }
    const scaleRow = append(element('div', undefined, 'scale num'), element('span', 'Minutes'), ticks, element('span'));
    scaleRow.setAttribute('aria-hidden', 'true');
    const lanes = [scaleRow];
    let index = 0;
    for (const [shift, label, hours, data] of [['day', 'Day shift', '08:00 to 20:00', day], ['night', 'Night shift', '20:00 to 08:00', night]]) {
        if (!data.minutes.length) continue;
        const heading = element('p', label + ' ', 'group-label');
        heading.append(element('span', hours + ', ' + data.minutes.length + ' proposals'));
        lanes.push(append(element('div', undefined, 'lane'), heading));
        for (const value of data.minutes) lanes.push(lane(value, shift, scale, index++));
    }
    const legend = element('figcaption', undefined, 'race-legend');
    const key = (className, text) => {
        const item = element('span', text);
        item.prepend(element('i', undefined, className));
        return item;
    };
    legend.append(key('key-window', 'P1 target, decide within ' + P1_MINUTES + ' minutes'),
        key('key-day', 'Day decision time'), key('key-night', 'Night decision time'));
    const lost = night.minutes.length - night.held;
    const dayLost = day.minutes.length - day.held;
    const notes = [];
    if (dayLost) notes.push('By day, ' + dayLost + ' payments settled before the reviewer decided.');
    if (lost) notes.push('At night, ' + lost + ' payments settled before the reviewer decided.');
    notes.push('Outcomes are recorded per shift, not per proposal.');
    legend.append(element('span', notes.join(' ')));
    race.replaceChildren(...lanes, legend);
}

/* Payments at risk and the proposal funnel */

function renderProtection({run, sets}) {
    byId('protect-sub').textContent = run + ', mock model, all actions in Shadow';
    const rows = [
        ['Pending payments reported', 'pending'],
        ['Held in time', 'held', 'pos'],
        ['Settled before a hold', 'notHeld', 'neg'],
        ['Held after an agent proposal', 'heldAfterProposal'],
        ['P1 handovers, day and night', set => set.p1Day + ' and ' + set.p1Night],
        ['Holds on the wrong payment', 'wrongPayment'],
    ];
    const table = element('table', undefined, 'num');
    const head = element('tr');
    for (const label of ['Measure', ...sets.map(set => set.label)]) {
        const cell = element('th', label);
        cell.scope = 'col';
        head.append(cell);
    }
    const body = element('tbody');
    for (const [label, field, tone] of rows) {
        const row = element('tr');
        const name = element('th', label);
        name.scope = 'row';
        row.append(name, ...sets.map(set => element('td', String(typeof field === 'function' ? field(set) : set[field]), tone)));
        body.append(row);
    }
    table.append(append(element('thead'), head), body);
    const scroll = append(element('div', undefined, 'table-scroll'), table);
    scroll.tabIndex = 0;
    scroll.setAttribute('role', 'region');
    scroll.setAttribute('aria-label', 'Payments at risk by practice set');
    byId('protection').replaceChildren(scroll,
        element('p', 'Every hold went through a reviewer. Holds on the wrong payment stand in for wrongful holds, '
            + 'because the practice cases carry no fraud labels.', 'note'));
}

function step(count, label, width, end = false) {
    const item = element('li');
    const fill = element('div', undefined, 'fill' + (end ? ' end' : ''));
    fill.style.setProperty('--w', width + '%');
    fill.append(element('span'), element('em', label, width < 60 ? 'out' : undefined));
    item.append(element('b', String(count)), fill);
    return item;
}

function renderFunnel({funnel}) {
    const width = value => funnel.confirmed ? Math.round(value / funnel.confirmed * 100) : 0;
    const first = append(element('ol', undefined, 'funnel num'),
        step(funnel.confirmed, 'Customer confirmed the payment', 100),
        step(funnel.candidates, 'Eligible for an A-04 proposal', width(funnel.candidates)));
    const second = append(element('ol', undefined, 'funnel num'),
        step(funnel.approved, 'Approved by a reviewer', width(funnel.approved)),
        step(funnel.worked, 'Hold worked', width(funnel.worked), true));
    second.start = 3;
    byId('funnel').replaceChildren(first,
        element('p', funnel.highBand + ' in the high-risk band and ' + funnel.overCap
            + ' above the RM1,000 daily hold cap went to a reviewer instead.', 'drop'), second);
}

/* Other evidence */

function fact(label, value, caption) {
    const item = element('div');
    item.append(element('dt', label));
    if (value === undefined) item.append(element('dd', 'Unavailable', 'unavailable'), element('dd', caption));
    else item.append(element('dd', value), element('dd', caption));
    return item;
}

function renderFacts(analytics, fixture) {
    const facts = [];
    if (analytics) {
        const [correct, cases] = analytics.ai.v2.intent;
        facts.push(fact('Intent classification', of(correct, cases), 'Fictional cases, V2 model'));
        const peak = analytics.load.after.at(-1);
        facts.push(fact('Load test', peak.clients + ' chats',
            peak.transport + ' failures, p95 first reply ' + Math.round(peak.firstReplyMs.p95) + ' ms'));
    } else {
        facts.push(fact('Intent classification', undefined, 'Saved results could not be loaded'),
            fact('Load test', undefined, 'Saved results could not be loaded'));
    }
    facts.push(fixture
        ? fact('CR-001 threshold', 'Keep 0.85', of(fixture.baselineEligible, fixture.pairs) + ' eligible at 0.85, '
            + fixture.candidateEligible + ' at 0.80')
        : fact('CR-001 threshold', undefined, 'Saved comparison could not be loaded'));
    facts.push(analytics
        ? fact('API spend to date', 'RM' + Number(analytics.cost.spent).toFixed(2), 'RM' + analytics.cost.spent + ' across paid phases')
        : fact('API spend to date', undefined, 'Saved results could not be loaded'));
    byId('facts').replaceChildren(...facts);
}

async function loadEvidence() {
    const unavailable = (title, message) => stateBox(title, message, 'error');
    byId('race').replaceChildren(stateBox('Loading practice evidence', 'Reading the saved run summary.'));
    const [overview, analytics] = await Promise.allSettled([
        getJSON('/dashboard/evidence/overview.json').then(checkEvidence),
        getJSON('/dashboard/evidence/analytics.json'),
    ]);
    const evidence = overview.status === 'fulfilled' ? overview.value : null;
    if (evidence?.shifts) {
        renderRace(evidence.shifts);
        renderProtection(evidence.shifts);
        renderFunnel(evidence.shifts);
    } else {
        byId('race-lede').textContent = 'The saved shift timing could not be loaded.';
        byId('tally').replaceChildren();
        byId('race').replaceChildren(unavailable('Shift timing unavailable', 'The saved practice summary is missing or failed its checks.'));
        byId('protection').replaceChildren(unavailable('Unavailable', 'The saved practice summary could not be loaded.'));
        byId('funnel').replaceChildren(unavailable('Unavailable', 'The saved practice summary could not be loaded.'));
    }
    const analyticsData = analytics.status === 'fulfilled' ? analytics.value : null;
    try {
        renderFacts(analyticsData, evidence?.fixture);
    } catch {
        renderFacts(null, evidence?.fixture);
    }
    const target = byId('evaluation-content');
    try {
        if (!analyticsData) throw new Error('Unavailable');
        renderAnalytics(target, analyticsData);
    } catch {
        target.replaceChildren(unavailable('Evaluation evidence unavailable', 'The saved aggregate manifest could not be loaded.'));
    }
}

/* Live agent status in the top bar */

function dotted(tone, label) {
    const span = element('span');
    span.append(element('span', undefined, 'dot ' + tone), element('strong', label));
    return span;
}

async function refreshStatus() {
    refresh.disabled = true;
    connection.replaceChildren(dotted('', 'Checking agent…'));
    try {
        const info = checkStatus(await getJSON('/status'));
        const parts = [dotted('ok', 'Agent reachable'), strongText('Policy ', info.version)];
        if (info.reported === ACTIONS.length) {
            parts.push(strongText('', of(info.shadow, ACTIONS.length), ' actions in Shadow'));
            if (info.approval || info.autonomous) {
                parts.push(strongText('', String(info.approval), ' in approval, ' + info.autonomous + ' autonomous', 'alert'));
            }
        } else {
            parts.push(strongText('Stages ', 'unavailable', ', ' + of(info.reported, ACTIONS.length) + ' reported'));
        }
        parts.push(info.auditOK ? strongText('Audit chain ', 'intact') : strongText('Audit chain ', 'check failed', '', 'alert'));
        const checked = new Intl.DateTimeFormat('en-MY', {timeStyle: 'short', timeZone: 'Asia/Kuala_Lumpur'}).format(new Date());
        parts.push(element('span', 'Checked ' + checked + ' MYT'));
        connection.replaceChildren(...parts);
    } catch {
        connection.replaceChildren(dotted('warn', 'Agent unavailable'),
            element('span', 'Check the local agent and its port, then refresh.'));
    } finally {
        refresh.disabled = false;
    }
}

refresh.addEventListener('click', refreshStatus);
loadEvidence();
refreshStatus();
