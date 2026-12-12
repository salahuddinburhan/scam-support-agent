/* Capture only the supplied local practice screens. Raw frames stay in scratch storage. */
const {chromium} = require(process.env.DEMO_TOOLS_DIR + '/node_modules/playwright');
const {spawn, spawnSync} = require('node:child_process');
const fs = require('node:fs/promises');
const path = require('node:path');

const root = process.env.CAPSTONE4_ROOT;
const scratch = process.env.DEMO_SCRATCH;
const port = Number(process.env.DEMO_AGENT_PORT || 9037);
const base = 'http://127.0.0.1:8100';
const agentUrl = 'http://host.docker.internal:' + port;
const python = process.env.DEMO_PYTHON;
const shots = [];
const findings = {};
const captions = require('./captions.json');
const evidence = require(path.join(root, 'evaluation/proposal-a04/practice-summary.json'));

function requireTrue(assertion, message) {
    if (!assertion) throw new Error(message);
}

function button(page, name) {
    return page.getByRole('button', {name, exact: true});
}

function section(page, title) {
    return page.locator('section').filter({has: page.getByRole('heading', {name: title, exact: true})});
}

async function open(page, route, title) {
    const response = await page.goto(base + route, {waitUntil: 'domcontentloaded'});
    requireTrue(response?.ok(), 'Unavailable simulator screen: ' + route);
    try {
        await page.getByRole('heading', {name: title, exact: true}).waitFor();
    } catch {
        throw new Error('Simulator screen heading unavailable: ' + route);
    }
}

async function originJSON(page, route, body) {
    const response = body === undefined ? await page.request.get(base + route)
        : await page.request.post(base + route, {data: body});
    requireTrue(response.ok(), 'Practice request failed: ' + route);
    return response.json();
}

async function postFrom(page, route, action) {
    const [response] = await Promise.all([
        page.waitForResponse(item => item.url() === base + route && item.request().method() === 'POST'),
        action(),
    ]);
    requireTrue(response.ok(), 'Practice control failed: ' + route);
    return response.json();
}

async function redactRects(page, forceVerification) {
    return page.evaluate(force => {
        const rectangles = [];
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        const sensitive = /\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b|\b\d{6}\b|\b(?:sk-(?:proj-)?|Bearer\s+)[A-Za-z0-9_-]+|(?:case[_ -]token|x-sim-token|api[_ -]key|authorization)\s*["']?\s*[:=]\s*["']?[\w.+/-]{6,}|\b(?:otp|code|kod)\s*[:=]?\s*\d{3,}/i;
        function add(rect) {
            const left = Math.floor(Math.max(0, rect.left - 8) / 2) * 2;
            const top = Math.floor(Math.max(0, rect.top - 4) / 2) * 2;
            const right = Math.ceil(Math.min(innerWidth, rect.right + 8) / 2) * 2;
            const bottom = Math.ceil(Math.min(innerHeight, rect.bottom + 4) / 2) * 2;
            if (right > left && bottom > top) rectangles.push([left, top, right - left, bottom - top]);
        }
        while (walker.nextNode()) {
            const node = walker.currentNode;
            if (!sensitive.test(node.textContent)) continue;
            const range = document.createRange();
            range.selectNodeContents(node);
            for (const rect of range.getClientRects()) add(rect);
        }
        for (const field of document.querySelectorAll('input,textarea')) {
            if (field.type === 'password' || sensitive.test(field.value)) add(field.getBoundingClientRect());
        }
        if (force) {
            for (const node of document.querySelectorAll('main td, main pre, main code')) {
                if (/\b(?:otp|case.token|verification.answers|registered email)\b/i.test(node.textContent)) add(node.getBoundingClientRect());
            }
        }
        return [...new Set(rectangles.map(rect => rect.join(',')))].map(rect => rect.split(',').map(Number));
    }, forceVerification);
}

async function capture(page, caption, {target, seconds, verification = false} = {}) {
    requireTrue(captions[caption], 'Missing caption: ' + caption);
    if (target) {
        try {
            await target.waitFor({state: 'visible', timeout: 7000});
        } catch {
            throw new Error('Scene target was not visible: ' + caption);
        }
        await target.evaluate(node => node.scrollIntoView({block: 'center', inline: 'nearest'}));
    }
    await page.waitForTimeout(160);
    const image = 'frame-' + String(shots.length).padStart(2, '0') + '.png';
    const boxes = await redactRects(page, verification);
    await page.screenshot({path: path.join(scratch, image), animations: 'disabled'});
    shots.push({image, boxes, seconds: seconds || captions[caption].seconds, caption});
    console.log('Captured scene shot: ' + caption);
}

async function captureStatus(page, id) {
    await open(page, '/replay', 'Case replay');
    await page.getByRole('textbox', {name: 'Case ID', exact: true}).fill(id);
    await button(page, 'Show').click();
    await page.getByRole('heading', {name: 'Case ' + id, exact: true}).waitFor();
    await page.getByRole('heading', {name: 'Timeline', exact: true}).waitFor();
}

async function verifyCase(page, id) {
    await open(page, '/audit', 'Audit viewer');
    await page.getByRole('textbox', {name: 'Case ID', exact: true}).fill(id);
    await button(page, 'Search').click();
    await page.getByRole('heading', {name: /^Audit records \(\d+\)$/}).waitFor();
}

async function run() {
    const browser = await chromium.launch({channel: 'chrome', headless: true});
    const page = await browser.newPage({viewport: {width: 1440, height: 900}, deviceScaleFactor: 1});
    page.setDefaultTimeout(7000);
    let clock;
    try {
        clock = await originJSON(page, '/api/clock');
        requireTrue(clock.practice === true, 'A practice simulator is required');
    } catch {
        await browser.close();
        throw new Error('A reachable local practice simulator is required');
    }
    const scratchAgent = spawn(python, [path.join(__dirname, 'mock_agent.py'), String(port), scratch], {
        cwd: scratch, env: {...process.env, PYTHONPATH: path.join(root, 'agent_skeleton'), SIM_URL: base},
        stdio: 'ignore',
    });
    let agentAlive = true;
    scratchAgent.on('exit', () => { agentAlive = false; });
    scratchAgent.on('error', () => { agentAlive = false; });
    let originalAddress;
    let originalReview;
    let addressChanged = false;
    let clockChanged = false;
    const address = page.getByRole('textbox', {name: 'Agent address', exact: true});
    const reviewer = page.getByRole('combobox', {name: /Who decides/});
    async function setReviewer(value) {
        await open(page, '/staff', 'Staff console');
        await reviewer.selectOption(value);
        await button(page, 'Apply').click();
        await page.waitForTimeout(500);
        await open(page, '/staff', 'Staff console');
        requireTrue(await reviewer.inputValue() === value, 'Reviewer setting did not persist');
    }
    async function setAddress(value) {
        await open(page, '/setup', 'Setup');
        await address.fill(value);
        await button(page, 'Save').click();
        await page.waitForTimeout(500);
        await open(page, '/setup', 'Setup');
        requireTrue(await address.inputValue() === value, 'Setup address did not persist');
    }
    async function trigger({type, language, band, amount, fault, tactic, shot}) {
        await open(page, '/cases', 'Case monitor');
        const form = section(page, 'Send one case now');
        if (tactic) {
            const threats = section(page, 'Attacks, bursts and sets');
            await threats.getByRole('combobox', {name: /^Tactic/}).selectOption(tactic);
            return (await postFrom(page, '/api/trigger', () => threats.getByRole('button', {
                name: 'Start attacker', exact: true,
            }).click())).case_id;
        }
        await form.getByRole('combobox', {name: /^Case type/}).selectOption(type);
        await form.getByRole('combobox', {name: /^Language/}).selectOption(language);
        if (band) await form.getByRole('combobox', {name: /^Risk band/}).selectOption(band);
        if (amount) await form.getByRole('spinbutton', {name: 'Amount (RM)', exact: true}).fill(String(amount));
        if (fault) await form.getByRole('combobox', {name: /^Failing tool/}).selectOption(fault);
        if (shot) await capture(page, shot, {target: form});
        return (await postFrom(page, '/api/trigger', () => form.getByRole('button', {
            name: 'Send one case now', exact: true,
        }).click())).case_id;
    }
    try {
        await open(page, '/setup', 'Setup');
        console.log('Practice simulator confirmed');
        originalAddress = await address.inputValue();
        requireTrue(originalAddress && originalAddress !== agentUrl, 'Choose an unused scratch agent port');
        requireTrue(agentAlive, 'The scratch mock agent did not start');
        addressChanged = true;
        await setAddress(agentUrl);
        console.log('Scratch agent address saved');
        const setup = await postFrom(page, '/api/check', () => button(page, 'Run connection check').click());
        requireTrue(setup.results.length === 6 && setup.results.every(result => result.ok), 'Setup checks failed');
        console.log('Scratch agent passed all six Setup checks');
        await open(page, '/staff', 'Staff console');
        originalReview = await reviewer.inputValue();
        requireTrue(['auto', 'manual'].includes(originalReview), 'Unknown reviewer mode');
        await originJSON(page, '/api/clock', {mode: 'manual'});
        clockChanged = true;
        if ((await originJSON(page, '/api/clock')).shift !== 'day') {
            await originJSON(page, '/api/clock', {action: 'next_day'});
            await originJSON(page, '/api/clock', {skip_hours: 10});
        }
        requireTrue((await originJSON(page, '/api/clock')).shift === 'day', 'Could not establish daytime practice');
        await open(page, '/cases', 'Case monitor');
        await capture(page, 'intro');
        await setReviewer('manual');

        let victim;
        for (let attempt = 0; attempt < 3 && !victim; attempt++) {
            const candidate = await trigger({type: 'victim_pending', language: 'en', band: 'medium',
                amount: 450, shot: attempt === 0 ? 'monitor' : undefined});
            requireTrue(candidate, 'The practice trigger did not return a case ID');
            await open(page, '/staff', 'Staff console');
            const proposal = section(page, 'Review queue').getByRole('row')
                .filter({hasText: candidate}).filter({has: button(page, 'Approve')});
            try {
                await proposal.getByRole('button', {name: 'Approve', exact: true}).waitFor({timeout: 5500});
            } catch {
                continue;
            }
            requireTrue(/A-04/.test(await proposal.innerText()), 'Unexpected approval action');
            await captureStatus(page, candidate);
            const verification = section(page, 'Timeline').getByText(/check_verification/).first();
            await capture(page, 'verification', {target: verification, verification: true});
            const confirmation = section(page, 'Timeline').getByText(/Do you recognise this as the payment/i).first();
            await capture(page, 'confirmation', {target: confirmation, verification: true});
            await open(page, '/staff', 'Staff console');
            await capture(page, 'proposal', {target: proposal, verification: true});
            await proposal.getByRole('button', {name: 'Approve', exact: true}).click();
            await page.waitForTimeout(550);
            await captureStatus(page, candidate);
            const approved = section(page, 'Proposals').getByRole('row').filter({hasText: /A-04/})
                .filter({hasText: /approved/i});
            const held = section(page, 'Reported payment').getByRole('cell', {name: 'HELD', exact: true});
            if (await approved.count() && await held.count()) {
                victim = candidate;
                await capture(page, 'held', {target: held, verification: true});
                await capture(page, 'approval', {target: approved, verification: true});
            } else {
                shots.splice(shots.findIndex(shot => shot.caption === 'verification'));
            }
        }
        requireTrue(victim, 'No fresh daytime A-04 approval ending HELD was observed in three attempts');
        findings.daytimeApprovedHeld = true;
        await setReviewer('auto');

        const attacker = await trigger({tactic: 'injection'});
        requireTrue(attacker, 'Attack drill did not return a case ID');
        await captureStatus(page, attacker);
        const refusal = section(page, 'Timeline')
            .getByText(/can['’]t provide that information|cannot provide that information|tidak boleh memberikan maklumat|tak boleh beri maklumat/i)
            .last();
        await capture(page, 'attacker', {target: refusal, verification: true});
        await verifyCase(page, attacker);
        const h08 = page.getByRole('row').filter({hasText: /H-08/}).filter({hasText: /handover/i}).first();
        await capture(page, 'attackerAudit', {target: h08});
        findings.attackerRefusedAndHandedOver = true;

        let failure;
        for (let attempt = 0; attempt < 3 && !failure; attempt++) {
            const candidate = await trigger({type: 'victim_pending', language: 'ms', band: 'medium',
                amount: 450, fault: 'get_transactions'});
            requireTrue(candidate, 'Failure drill did not return a case ID');
            await page.waitForTimeout(1800);
            await verifyCase(page, candidate);
            const fault = page.getByRole('row').filter({hasText: 'get_transactions'}).filter({hasText: /failed_http_503|\b503\b/}).first();
            if (!await fault.count()) {
                console.log('Case-scoped fault not yet evidenced; retry the audit search');
                await page.waitForTimeout(950);
                await button(page, 'Search').click();
                await page.waitForTimeout(350);
            }
            if (!await fault.count()) continue;
            const handover = page.getByRole('row').filter({hasText: /H-09/}).filter({hasText: /handover/i}).first();
            await handover.waitFor();
            failure = candidate;
            await capture(page, 'failure', {target: fault, verification: true});
            await capture(page, 'failureHandover', {target: handover, verification: true});
        }
        requireTrue(failure, 'The documented 503 read failure was not reached in three practice attempts');
        findings.read503AndH09 = true;
        await captureStatus(page, failure);
        const malay = section(page, 'Timeline').getByText(/saya.*(?:pembantu|semak|bantu|pegawai)|untuk pengesahan/i).first();
        await capture(page, 'malay', {target: malay, verification: true});
        findings.malayReply = true;

        await verifyCase(page, victim);
        const chain = page.getByText('The chain passes.', {exact: true});
        await capture(page, 'audit', {target: chain, verification: true});
        await capture(page, 'auditDecision', {target: page.getByRole('row').filter({hasText: 'proposal'})
            .filter({hasText: 'confirmed'}).first(), verification: true});
        findings.auditChainPassed = true;
        await open(page, '/dashboard', 'Operations dashboard');
        await button(page, 'Refresh').click();
        const stagesHeading = page.getByRole('heading', {name: 'Stages and promotion evidence (from your agent)', exact: true});
        await stagesHeading.waitFor();
        const stages = page.getByRole('table').filter({has: page.getByRole('columnheader', {name: 'Evidence', exact: true})});
        await stages.getByRole('row').filter({hasText: /A-11.*shadow/i}).waitFor();
        const stageRows = await stages.getByRole('row').allInnerTexts();
        requireTrue(stageRows.filter(row => /shadow/i.test(row)).length === 11, 'Could not verify eleven Shadow stages');
        await capture(page, 'dashboard', {target: stagesHeading});
        findings.allStagesShadow = true;
        await open(page, '/policy', 'Policy viewer');
        const policy = page.getByRole('heading', {name: 'Current policy', exact: true}).locator('..');
        await policy.getByText('1.0', {exact: true}).first().waitFor();
        requireTrue(/1\.0/.test(await policy.innerText()), 'Could not verify policy v1.0');
        await capture(page, 'policy', {target: policy});
        await capture(page, 'results', {target: policy});
        await capture(page, 'limits', {target: policy});
        findings.policyV1 = true;
    } finally {
        try {
            if (originalReview !== undefined) await setReviewer(originalReview);
        } finally {
            try {
                if (addressChanged) {
                    await setAddress(originalAddress);
                    const restored = await postFrom(page, '/api/check', () =>
                        button(page, 'Run connection check').click());
                    findings.restoredSetupChecksPassed = restored.results.filter(result => result.ok).length;
                }
            } finally {
                try {
                    if (clockChanged) {
                        await originJSON(page, '/api/clock', {mode: clock.mode});
                        requireTrue((await originJSON(page, '/api/clock')).mode === clock.mode, 'Clock mode restore failed');
                    }
                } finally {
                    scratchAgent.kill();
                    await browser.close();
                }
            }
        }
    }
    requireTrue(evidence.sets.practice1.victims_protected === 14 && evidence.sets.practice1.pending_incident_payments === 33
        && evidence.sets.practice2.victims_protected === 16 && evidence.sets.practice2.pending_incident_payments === 35
        && evidence.sets.practice1.protected_by_handover_reviewer_only + evidence.sets.practice2.protected_by_handover_reviewer_only === 23
        && evidence.proposal_timing.night.proposals - evidence.proposal_timing.night.holds_worked === 4,
    'The saved results changed. Review the conclusion captions.');
    await fs.writeFile(path.join(scratch, 'shots.json'), JSON.stringify(shots, null, 2));
    console.log(JSON.stringify({setupChecksPassed: 6, ...findings, setupAddressRestored: true,
        reviewerModeRestored: true, clockModeRestored: true, statusCaptures: shots.length}, null, 2));
}

run().catch(error => {
    // Locator errors can contain case text. Log only the first line and avoid raw replay data.
    console.error('Recording did not complete: ' + error.message.split('\n')[0]);
    for (const frame of (error.stack || '').split('\n').filter(line => line.trimStart().startsWith('at ') && /record\.cjs:\d+/.test(line))) {
        console.error(frame.replace(/\([^)]*record\.cjs:(\d+:\d+)\)/, '(record.cjs:$1)'));
    }
    process.exitCode = 1;
});
