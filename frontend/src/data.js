export const ACTIONS = Object.freeze(Array.from({length: 11}, (_, i) => 'A-' + String(i + 1).padStart(2, '0')));
const STAGES = new Set(['shadow', 'approval', 'autonomous']);
const COUNTS = ['attempted', 'completed', 'p1', 'p2', 'p3', 'proposed', 'approved', 'rejected', 'holdSucceeded', 'holdFailed'];

function count(value) {
    return Number.isSafeInteger(value) && value >= 0;
}

export function checkStatus(value) {
    if (typeof value?.audit_ok !== 'boolean' || typeof value.policy_version !== 'string'
        || !/^[0-9]+\.[0-9]+$/.test(value.policy_version) || !value.stages
        || typeof value.stages !== 'object' || Array.isArray(value.stages)) {
        throw new Error('Invalid status');
    }
    const entries = Object.entries(value.stages);
    if (entries.some(([action, stage]) => !ACTIONS.includes(action) || !STAGES.has(stage))) {
        throw new Error('Invalid stages');
    }
    return {
        version: value.policy_version,
        auditOK: value.audit_ok,
        reported: entries.length,
        shadow: entries.filter(([, stage]) => stage === 'shadow').length,
        approval: entries.filter(([, stage]) => stage === 'approval').length,
        autonomous: entries.filter(([, stage]) => stage === 'autonomous').length,
    };
}

export function checkEvidence(data) {
    if (!Array.isArray(data?.practice) || data.practice.length > 2) throw new Error('Invalid practice evidence');
    const practice = data.practice.map((row, i) => {
        if (row?.label !== 'Practice ' + (i + 1) || COUNTS.some(key => !count(row[key]))
            || row.completed > row.attempted || handovers(row) > row.completed
            || row.approved + row.rejected > row.proposed || row.holdSucceeded + row.holdFailed > row.approved) {
            throw new Error('Invalid evidence count');
        }
        return Object.fromEntries(['label', ...COUNTS].map(key => [key, row[key]]));
    });
    const {pairs, baselineEligible, candidateEligible} = data.fixture ?? {};
    if (![pairs, baselineEligible, candidateEligible].every(count)
        || baselineEligible > pairs || candidateEligible > pairs) throw new Error('Invalid fixture counts');
    return {practice, fixture: {pairs, baselineEligible, candidateEligible}, shifts: checkShifts(data.shifts)};
}

const SHIFT_SET = ['pending', 'held', 'notHeld', 'heldAfterProposal', 'wrongPayment', 'p1Day', 'p1Night'];
const FUNNEL = ['confirmed', 'candidates', 'highBand', 'overCap', 'approved', 'worked'];

// Shift timing is optional: an older manifest without it shows the panels as unavailable.
export function checkShifts(value) {
    if (value === undefined) return null;
    if (typeof value?.run !== 'string' || !/^[0-9]{1,2} [A-Z][a-z]+ [0-9]{4}$/.test(value.run)
        || !Array.isArray(value.sets) || value.sets.length !== 2) throw new Error('Invalid shift evidence');
    const sets = value.sets.map((row, i) => {
        if (row?.label !== 'Practice ' + (i + 1) || SHIFT_SET.some(key => !count(row[key]))
            || row.held + row.notHeld !== row.pending || row.heldAfterProposal > row.held) {
            throw new Error('Invalid shift set');
        }
        return Object.fromEntries(['label', ...SHIFT_SET].map(key => [key, row[key]]));
    });
    const timing = {};
    for (const shift of ['day', 'night']) {
        const {minutes, held} = value.timing?.[shift] ?? {};
        if (!Array.isArray(minutes) || minutes.length > 50
            || minutes.some(minute => !count(minute) || minute > 240) || !count(held) || held > minutes.length) {
            throw new Error('Invalid shift timing');
        }
        timing[shift] = {minutes: [...minutes], held};
    }
    const funnel = value.funnel ?? {};
    if (FUNNEL.some(key => !count(funnel[key])) || funnel.candidates + funnel.highBand + funnel.overCap > funnel.confirmed
        || funnel.approved > funnel.candidates || funnel.worked > funnel.approved) throw new Error('Invalid funnel');
    return {run: value.run, sets, timing, funnel: Object.fromEntries(FUNNEL.map(key => [key, funnel[key]]))};
}

export function handovers(row) {
    return row.p1 + row.p2 + row.p3;
}

export async function getJSON(path) {
    const response = await fetch(path, {cache: 'no-store', signal: AbortSignal.timeout(8000)});
    if (!response.ok) throw new Error('Request unavailable');
    return response.json();
}
