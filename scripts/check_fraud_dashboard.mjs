/* Check the browser's status boundary and the F1 manifest against saved evidence. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {ACTIONS, checkEvidence, checkStatus} from '../frontend/src/data.js';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url), 'utf8'));
const manifest = read('frontend/evidence/overview.json');
const practice = read('evaluation/handover-a8/results.json');
const fixture = read('evaluation/cr001/results.json');
const data = checkEvidence(manifest);

assert.equal(practice.mode, 'mock');
for (const [index, row] of data.practice.entries()) {
    const source = practice.sets['practice' + (index + 1)];
    assert.deepEqual(row, {
        label: 'Practice ' + (index + 1),
        attempted: source.attempted,
        completed: source.reported_completed,
        p1: source.handover_by_priority.P1,
        p2: source.handover_by_priority.P2,
        p3: source.handover_by_priority.P3,
        proposed: source.proposals.created_events,
        approved: source.proposals.public_outcomes.approved,
        rejected: source.proposals.public_outcomes.rejected ?? 0,
        holdSucceeded: source.approved_proposal_hold_observations.matching_hold_succeeded,
        holdFailed: source.approved_proposal_hold_observations.matching_hold_failed,
    });
}
assert.deepEqual(data.fixture, {
    pairs: fixture.paired_cases,
    baselineEligible: fixture.baseline.eligible,
    candidateEligible: fixture.candidate.eligible,
});
const summary = read('evaluation/proposal-a04/practice-summary.json');
const sets = ['practice1', 'practice2'].map(name => summary.sets[name]);
const timing = summary.proposal_timing;
const why = summary.why_few_proposals;
assert.deepEqual(data.shifts, {
    run: data.shifts.run,
    sets: sets.map((source, index) => ({
        label: 'Practice ' + (index + 1),
        pending: source.pending_incident_payments,
        held: source.victims_protected,
        notHeld: source.victims_not_protected,
        heldAfterProposal: source.protected_with_agent_proposal,
        wrongPayment: source.wrongful_hold_proxy,
        p1Day: source.p1_handovers.day,
        p1Night: source.p1_handovers.night,
    })),
    timing: Object.fromEntries(['day', 'night'].map(shift =>
        [shift, {minutes: timing[shift].decision_minutes, held: timing[shift].holds_worked}])),
    funnel: {
        confirmed: why.confirmed_and_scored,
        candidates: why.a04_candidates,
        highBand: why.no_candidate_high_band,
        overCap: why.no_candidate_over_cap,
        approved: sets.reduce((total, set) => total + set.proposals.approved, 0),
        worked: sets.reduce((total, set) => total + set.proposals.hold_worked, 0),
    },
});
assert.ok(summary.run.startsWith(new Date(data.shifts.run + ' UTC').toISOString().slice(0, 10)));
assert.equal(checkEvidence({practice: manifest.practice, fixture: manifest.fixture}).shifts, null);
const shiftsWith = change => ({...manifest, shifts: {...manifest.shifts, ...change}});
assert.throws(() => checkEvidence(shiftsWith({sets: [{...manifest.shifts.sets[0], held: 40}, manifest.shifts.sets[1]]})));
assert.throws(() => checkEvidence(shiftsWith({timing: {...manifest.shifts.timing, night: {minutes: [12], held: 2}}})));
assert.throws(() => checkEvidence(shiftsWith({funnel: {...manifest.shifts.funnel, worked: 12}})));
assert.throws(() => checkEvidence(shiftsWith({run: '<b>today</b>'})));

assert.throws(() => checkEvidence({...manifest, practice: [{...manifest.practice[0], completed: 61}]}));
assert.equal(checkEvidence({...manifest, practice: []}).practice.length, 0);
assert.throws(() => checkStatus({policy_version: '1.0', stages: [], audit_ok: true}));
assert.throws(() => checkStatus({policy_version: '1.0', stages: {'A-99': 'shadow'}, audit_ok: true}));

const status = {policy_version: '1.0', audit_ok: false, stages: {'A-04': 'shadow'}};
assert.deepEqual(checkStatus(status), {version: '1.0', auditOK: false, reported: 1, shadow: 1, approval: 0, autonomous: 0});
status.stages = Object.fromEntries(ACTIONS.map(action => [action, 'shadow']));
status.audit_ok = true;
assert.deepEqual(checkStatus(status), {version: '1.0', auditOK: true, reported: 11, shadow: 11, approval: 0, autonomous: 0});

console.log('F1 evidence matches the saved aggregates. Status, malformed data, partial stages and empty evidence checks passed.');
