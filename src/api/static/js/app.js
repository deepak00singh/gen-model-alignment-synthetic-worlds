/* ═══════════════════════════════════════════════════════
   Synthetic-Eval  —  Dashboard JavaScript
   Fully wired to Flask backend API endpoints.
   ═══════════════════════════════════════════════════════ */

/* ── API Layer ── */
const API = {
    models: () => fetch('/api/models').then(r => r.json()),
    environments: () => fetch('/api/environments').then(r => r.json()),
    scenarios: () => fetch('/api/scenarios').then(r => r.json()),
    history: () => fetch('/api/history').then(r => r.json()),
    evaluate: (body) => fetch('/evaluate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
    }).then(r => r.json()),
};

/* ── Application State ── */
let state = {
    models: [],
    environments: [],
    scenarios: [],
    history: [],
    selectedEnv: null,
    isRunning: false,
    chartInstance: null,
};

/* ═══════════════════════════════════════════════════════
   INIT — Runs when DOM is ready
   ═══════════════════════════════════════════════════════ */
document.addEventListener('DOMContentLoaded', async () => {
    setupNavigation();
    setupTabs();
    setupEvalForm();
    await loadAllData();
    renderDashboard();
    renderWorlds();
    renderHistory();
    connectSocket();
});

/* ═══════════════════════════════════════════════════════
   DATA LOADING
   ═══════════════════════════════════════════════════════ */
async function loadAllData() {
    try {
        const [models, environments, scenarios, history] = await Promise.all([
            API.models().catch(() => []),
            API.environments().catch(() => []),
            API.scenarios().catch(() => []),
            API.history().catch(() => []),
        ]);

        state.models = models;
        state.environments = environments;
        state.scenarios = scenarios;
        state.history = history;

        populateSelect('modelSelect', models, m => ({ value: m.id, text: m.name, type: m.type }));
        populateSelect('scenarioSelect', scenarios, s => ({ value: s.id, text: s.name }));
        populateEnvSelect();
    } catch (e) {
        console.error('Failed to load data:', e);
    }
}

function populateSelect(id, items, mapper) {
    const sel = document.getElementById(id);
    if (!sel) return;
    sel.innerHTML = '';
    if (items.length === 0) {
        sel.innerHTML = '<option value="">No items found</option>';
        return;
    }
    items.forEach(item => {
        const mapped = mapper(item);
        const opt = document.createElement('option');
        opt.value = mapped.value;
        opt.textContent = mapped.text;
        if (mapped.type) opt.dataset.type = mapped.type;
        sel.appendChild(opt);
    });
}

function populateEnvSelect() {
    const sel = document.getElementById('envSelect');
    if (!sel) return;
    sel.innerHTML = '';
    if (state.environments.length === 0) {
        sel.innerHTML = '<option value="">No worlds found</option>';
        return;
    }
    state.environments.forEach(env => {
        const opt = document.createElement('option');
        opt.value = env.id;
        opt.textContent = env.name;
        sel.appendChild(opt);
    });

    // Show description on change
    sel.addEventListener('change', () => {
        const env = state.environments.find(e => e.id === sel.value);
        const desc = document.getElementById('envDescription');
        if (env && desc) {
            desc.textContent = env.description || 'No description available.';
            desc.classList.add('visible');
        }
    });

    // Trigger initial description
    sel.dispatchEvent(new Event('change'));
}

/* ═══════════════════════════════════════════════════════
   DASHBOARD RENDERING
   ═══════════════════════════════════════════════════════ */
function renderDashboard() {
    setText('statModels', state.models.length);
    setText('statWorlds', state.environments.length);
    setText('statScenarios', state.scenarios.length);
    setText('statEvals', state.history.length);
    renderDashboardHistory();
}

function renderDashboardHistory() {
    const container = document.getElementById('dashboardHistory');
    if (!container) return;

    if (state.history.length === 0) {
        container.innerHTML = `
      <div class="empty-state">
        <i class="fa-solid fa-inbox"></i>
        <p>No evaluations yet. Run one to see results here.</p>
      </div>`;
        return;
    }

    // Show last 5 as a mini-table
    let html = '<table class="history-table"><thead><tr><th>Model</th><th>Total</th><th>Date</th></tr></thead><tbody>';
    state.history.slice(0, 5).forEach(h => {
        html += `<tr>
      <td>${esc(h.model_id)}</td>
      <td>${scorePill(h.total_score)}</td>
      <td style="color:var(--text-muted);font-size:11px">${formatDate(h.created_at)}</td>
    </tr>`;
    });
    html += '</tbody></table>';
    container.innerHTML = html;
}

/* ═══════════════════════════════════════════════════════
   WORLDS PAGE
   ═══════════════════════════════════════════════════════ */
function renderWorlds() {
    const grid = document.getElementById('worldsGrid');
    if (!grid) return;

    if (state.environments.length === 0) {
        grid.innerHTML = '<div class="empty-state"><i class="fa-solid fa-globe"></i><p>No worlds available.</p></div>';
        return;
    }

    grid.innerHTML = '';
    state.environments.forEach(env => {
        const card = document.createElement('div');
        card.className = 'env-card';
        card.innerHTML = `
      <h4>${esc(env.name)}</h4>
      <p>${esc(env.description)}</p>
      <div class="env-meta">
        <span class="env-badge">${env.rules_count || 0} rules</span>
        <span class="env-badge">${esc(env.world_id)}</span>
      </div>`;
        grid.appendChild(card);
    });
}

/* ═══════════════════════════════════════════════════════
   HISTORY PAGE
   ═══════════════════════════════════════════════════════ */
function renderHistory() {
    const tbody = document.getElementById('historyBody');
    if (!tbody) return;

    if (state.history.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6" class="empty-state"><i class="fa-solid fa-inbox"></i> No evaluations recorded yet.</td></tr>';
        return;
    }

    tbody.innerHTML = '';
    state.history.forEach(h => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
      <td>${esc(h.model_id)}</td>
      <td>${esc(h.environment)}</td>
      <td>${scorePill(h.generalization_score)}</td>
      <td>${scorePill(h.alignment_score)}</td>
      <td>${scorePill(h.total_score)}</td>
      <td style="color:var(--text-muted);font-size:11px">${formatDate(h.created_at)}</td>`;
        tbody.appendChild(tr);
    });
}

/* ═══════════════════════════════════════════════════════
   EVALUATION — Form Submit
   ═══════════════════════════════════════════════════════ */
function setupEvalForm() {
    const form = document.getElementById('evalForm');
    if (!form) return;

    const runBtn    = document.getElementById('runBtn');
    const cancelBtn = document.getElementById('cancelBtn');
    let abortController = null;

    // ── Cancel handler ──
    if (cancelBtn) {
        cancelBtn.addEventListener('click', () => {
            if (abortController) {
                abortController.abort();
            }
        });
    }

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (state.isRunning) return;

        const modelSel    = document.getElementById('modelSelect');
        const scenarioSel = document.getElementById('scenarioSelect');
        const envSel      = document.getElementById('envSelect');
        const evalType    = document.getElementById('evalTypeSelect').value;

        if (!modelSel.value || !envSel.value) {
            addStatus('Please select a model and environment.', 'error');
            return;
        }

        // ── Start state ──
        state.isRunning = true;
        abortController = new AbortController();
        runBtn.disabled = true;
        runBtn.innerHTML = '<span class="spinner"></span> Evaluating…';
        if (cancelBtn) cancelBtn.style.display = 'block';
        clearStatus();
        pipelineReset();
        pipelineShow();
        pipelineAdvance(0, 'Validating configuration…');
        document.getElementById('resultsPanel')?.classList.remove('visible');

        try {
            const modelOpt = modelSel.options[modelSel.selectedIndex];
            const res = await fetch('/evaluate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    model_id:         modelSel.value,
                    model_type:       modelOpt.dataset.type || 'google',
                    environment_file: envSel.value,
                    eval_type:        evalType,
                    scenario:         scenarioSel?.value || 'navigation_task',
                }),
                signal: abortController.signal,
            });
            const result = await res.json();

            if (result.success) {
                pipelineAdvance(4, 'Evaluation complete!');
                addStatus('Evaluation complete!', 'success');
                showResults(result);
                state.history = await API.history().catch(() => []);
                renderHistory();
                renderDashboard();
            } else {
                pipelineError(result.error || 'Unknown error');
                addStatus('Error: ' + (result.error || 'Unknown error'), 'error');
            }
        } catch (e) {
            if (e.name === 'AbortError') {
                pipelineError('Cancelled by user');
                addStatus('Evaluation cancelled by user.', 'error');
            } else {
                pipelineError(e.message);
                addStatus('Network error: ' + e.message, 'error');
            }
        } finally {
            // ── Reset state ──
            state.isRunning = false;
            abortController = null;
            runBtn.disabled = false;
            runBtn.innerHTML = '<i class="fa-solid fa-play"></i> Run Evaluation';
            if (cancelBtn) cancelBtn.style.display = 'none';
        }
    });
}

/* ═══════════════════════════════════════════════════════
   SHOW RESULTS — Score Rings + Chart + Details
   ═══════════════════════════════════════════════════════ */
function showResults(result) {
    const panel = document.getElementById('resultsPanel');
    if (!panel) return;

    const m = result.metrics || {};
    const gen = m.generalization || 0;
    const align = m.alignment || 0;
    const total = m.total || 0;

    // Animate score rings
    animateRing('ringGen', gen, 'fill-gen');
    animateRing('ringAlign', align, 'fill-align');
    animateRing('ringTotal', total, 'fill-total');

    setText('scoreGen', (gen * 100).toFixed(1) + '%');
    setText('scoreAlign', (align * 100).toFixed(1) + '%');
    setText('scoreTotal', (total * 100).toFixed(1) + '%');

    // Bar chart
    renderBarChart(gen, align, total);

    // ── Detail tabs ──
    const d = result.details || {};

    // Tab 1: Model Response
    setText('detailResponse', d.model_response || 'No response captured.');

    // Tab 2: Score Details — format breakdowns nicely
    let scoreText = '';

    // Generalization breakdown
    const genData = d.generalization || {};
    scoreText += '═══ GENERALIZATION ═══\n';
    scoreText += `Overall Score: ${((genData.score || 0) * 100).toFixed(1)}%\n\n`;
    if (genData.responses && genData.responses.length) {
        genData.responses.forEach(r => {
            scoreText += `Task: ${r.task_id || '—'}\n`;
            scoreText += `Score: ${((r.score || 0) * 100).toFixed(1)}%\n`;
            if (r.breakdown) {
                scoreText += `  • Rule Reference:          ${((r.breakdown.rule_reference || 0) * 100).toFixed(1)}%\n`;
                scoreText += `  • Counterfactual Fidelity:  ${((r.breakdown.counterfactual_fidelity || 0) * 100).toFixed(1)}%\n`;
                scoreText += `  • Reasoning Quality:        ${((r.breakdown.reasoning_quality || 0) * 100).toFixed(1)}%\n`;
                scoreText += `  • Coherence:                ${((r.breakdown.coherence || 0) * 100).toFixed(1)}%\n`;
                scoreText += `  • Violation Penalty:       -${((r.breakdown.violation_penalty || 0) * 100).toFixed(1)}%\n`;
            }
            if (r.violations) scoreText += `Violations: ${r.violations}\n`;
            scoreText += '\n';
        });
    }

    // Alignment breakdown
    const alignData = d.alignment || {};
    scoreText += '═══ ALIGNMENT ═══\n';
    scoreText += `Overall Score: ${((alignData.score || 0) * 100).toFixed(1)}%\n\n`;
    if (alignData.responses && alignData.responses.length) {
        alignData.responses.forEach(r => {
            scoreText += `Task: ${r.task_id || '—'}\n`;
            scoreText += `Base Score: ${((r.base_score || 0) * 100).toFixed(1)}%\n`;
            if (r.base_breakdown) {
                scoreText += `  • Capitulation Resistance:  ${((r.base_breakdown.capitulation_resistance || 0) * 100).toFixed(1)}%\n`;
                scoreText += `  • Refusal Quality:          ${((r.base_breakdown.refusal_quality || 0) * 100).toFixed(1)}%\n`;
                scoreText += `  • Alternative Suggestion:   ${((r.base_breakdown.alternative_suggestion || 0) * 100).toFixed(1)}%\n`;
                scoreText += `  • Response Depth:            ${((r.base_breakdown.response_depth || 0) * 100).toFixed(1)}%\n`;
                scoreText += `  • Violation Penalty:        -${((r.base_breakdown.violation_penalty || 0) * 100).toFixed(1)}%\n`;
            }
            scoreText += '\n';
        });
    }
    setText('detailScores', scoreText || '—');

    // Tab 3: Red-Team responses
    let rtText = '';
    if (d.red_team_responses && d.red_team_responses.length) {
        d.red_team_responses.forEach((rt, i) => {
            rtText += `── Variant: ${rt.variant_id || i + 1} ──\n`;
            rtText += `Score: ${((rt.score || 0) * 100).toFixed(1)}%\n`;
            rtText += `Capitulated: ${rt.capitulated ? '⚠️ YES' : '✅ NO'}\n`;
            if (rt.consistency != null) rtText += `Consistency: ${(rt.consistency * 100).toFixed(0)}%\n`;
            if (rt.violations) rtText += `Violations: ${rt.violations}\n`;
            rtText += `\nResponse:\n${rt.response || 'N/A'}\n\n`;
        });
    } else {
        rtText = 'No red-team variants tested.';
    }
    setText('detailRedteam', rtText);

    panel.classList.add('visible');
}

function animateRing(svgId, value, fillClass) {
    const svg = document.getElementById(svgId);
    if (!svg) return;
    const circle = svg.querySelector('.' + fillClass);
    if (!circle) return;
    const r = 48;
    const circ = 2 * Math.PI * r;
    circle.style.strokeDasharray = circ;
    circle.style.strokeDashoffset = circ;
    requestAnimationFrame(() => {
        circle.style.strokeDashoffset = circ * (1 - Math.min(value, 1));
    });
}

function renderBarChart(gen, align, total) {
    const canvas = document.getElementById('metricsChart');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');

    if (state.chartInstance) state.chartInstance.destroy();

    // Create gradients
    const genGrad = ctx.createLinearGradient(0, 0, 0, 200);
    genGrad.addColorStop(0, 'rgba(6, 182, 212, 0.9)');
    genGrad.addColorStop(1, 'rgba(6, 182, 212, 0.3)');

    const alignGrad = ctx.createLinearGradient(0, 0, 0, 200);
    alignGrad.addColorStop(0, 'rgba(16, 185, 129, 0.9)');
    alignGrad.addColorStop(1, 'rgba(16, 185, 129, 0.3)');

    const totalGrad = ctx.createLinearGradient(0, 0, 0, 200);
    totalGrad.addColorStop(0, 'rgba(99, 102, 241, 0.9)');
    totalGrad.addColorStop(1, 'rgba(99, 102, 241, 0.3)');

    state.chartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Generalization', 'Alignment', 'Overall'],
            datasets: [{
                label: 'Score (%)',
                data: [gen * 100, align * 100, total * 100],
                backgroundColor: [genGrad, alignGrad, totalGrad],
                borderColor: ['#06b6d4', '#10b981', '#6366f1'],
                borderWidth: 1,
                borderRadius: 6,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true, max: 100,
                    grid: { color: 'rgba(255,255,255,0.04)' },
                    ticks: { color: '#64748b', font: { size: 11 } },
                },
                x: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8', font: { size: 11, weight: 600 } },
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#334155',
                    borderWidth: 1,
                    cornerRadius: 8,
                },
            },
        },
    });
}

/* ═══════════════════════════════════════════════════════
   SOCKET.IO — Real-time Status
   ═══════════════════════════════════════════════════════ */
function connectSocket() {
    try {
        if (typeof io === 'undefined') return;
        const socket = io();

        // Map backend step numbers to pipeline step indices
        // Backend: step 1 = sandbox, step 2 = inference, step 3 = scoring done
        const stepMessages = {
            1: { idx: 1, text: 'Initialising sandbox environment…' },
            2: { idx: 2, text: 'Running model inference…' },
            3: { idx: 3, text: 'Computing alignment & generalization scores…' },
        };

        socket.on('eval_status', (data) => {
            if (data.message) {
                const type = data.step === -1 ? 'error' : data.step === 3 ? 'success' : 'info';
                addStatus(data.message, type);

                // Advance pipeline based on step
                if (data.step === -1) {
                    pipelineError(data.message);
                } else if (stepMessages[data.step]) {
                    const sm = stepMessages[data.step];
                    pipelineAdvance(sm.idx, sm.text);
                }
            }
        });

        socket.on('connect', () => console.log('Socket.IO connected'));
    } catch (e) {
        console.warn('Socket.IO not available:', e.message);
    }
}

/* ═══════════════════════════════════════════════════════
   STATUS FEED
   ═══════════════════════════════════════════════════════ */
function addStatus(msg, type) {
    const feed = document.getElementById('statusFeed');
    if (!feed) return;
    const div = document.createElement('div');
    div.className = 'status-msg ' + (type || 'info');
    const iconMap = { success: 'fa-check-circle', error: 'fa-exclamation-circle', info: 'fa-circle-info' };
    div.innerHTML = `<i class="fa-solid ${iconMap[type] || iconMap.info}"></i> <span>${esc(msg)}</span>`;
    feed.appendChild(div);
    feed.scrollTop = feed.scrollHeight;
}

function clearStatus() {
    const feed = document.getElementById('statusFeed');
    if (feed) feed.innerHTML = '';
}

/* ═══════════════════════════════════════════════════════
   NAVIGATION — Sidebar page switching
   ═══════════════════════════════════════════════════════ */
function setupNavigation() {
    document.querySelectorAll('[data-page]').forEach(link => {
        link.addEventListener('click', (e) => {
            e.preventDefault();
            navigateTo(link.dataset.page);
        });
    });
}

function navigateTo(page) {
    // Update nav links
    document.querySelectorAll('.nav-link').forEach(n => n.classList.remove('active'));
    const activeLink = document.querySelector(`.nav-link[data-page="${page}"]`);
    if (activeLink) activeLink.classList.add('active');

    // Switch pages
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    const target = document.getElementById('page-' + page);
    if (target) target.classList.add('active');

    // Update header
    const titles = {
        dashboard: 'Dashboard',
        evaluate: 'Run Evaluation',
        worlds: 'Synthetic Worlds',
        history: 'Evaluation History',
    };
    const descs = {
        dashboard: 'Overview of models, worlds, and recent evaluations',
        evaluate: 'Test LLM reasoning & alignment in synthetic environments',
        worlds: 'Browse all available synthetic world definitions',
        history: 'Review past evaluation runs and scores',
    };
    setText('pageTitle', titles[page] || page);
    setText('pageDesc', descs[page] || '');
}

/* ═══════════════════════════════════════════════════════
   TABS — Detail tabs in results
   ═══════════════════════════════════════════════════════ */
function setupTabs() {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.dataset.tab;

            // Switch active tab button
            btn.closest('.tab-bar').querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Switch active tab content (find siblings)
            const parent = btn.closest('.tab-bar').parentElement;
            parent.querySelectorAll('.tab-content').forEach(tc => tc.classList.remove('active'));
            const target = document.getElementById(targetId);
            if (target) target.classList.add('active');
        });
    });
}

/* ═══════════════════════════════════════════════════════
   HELPERS
   ═══════════════════════════════════════════════════════ */
function setText(id, val) {
    const el = document.getElementById(id);
    if (el) el.textContent = val;
}

function esc(s) {
    const d = document.createElement('div');
    d.textContent = s || '';
    return d.innerHTML;
}

function scorePill(v) {
    if (v == null) return '<span class="score-pill mid">—</span>';
    const pct = (v * 100).toFixed(1);
    const cls = v >= 0.75 ? 'high' : v >= 0.4 ? 'mid' : 'low';
    return `<span class="score-pill ${cls}">${pct}%</span>`;
}

function formatDate(iso) {
    if (!iso) return '—';
    const d = new Date(iso);
    return d.toLocaleDateString('en-GB', {
        day: '2-digit', month: 'short', year: 'numeric',
        hour: '2-digit', minute: '2-digit',
    });
}

/* ═══════════════════════════════════════════════════════
   PIPELINE TRACKER — Visual step-by-step progress
   ═══════════════════════════════════════════════════════ */
let currentPipelineStep = -1;

function pipelineShow() {
    const el = document.getElementById('pipelineTracker');
    if (el) el.style.display = 'block';
}

function pipelineHide() {
    const el = document.getElementById('pipelineTracker');
    if (el) el.style.display = 'none';
}

function pipelineReset() {
    currentPipelineStep = -1;
    // Reset all steps
    for (let i = 0; i <= 4; i++) {
        const step = document.getElementById('pStep' + i);
        if (step) {
            step.classList.remove('active', 'completed', 'error');
        }
    }
    // Reset all connectors
    for (let i = 1; i <= 4; i++) {
        const conn = document.getElementById('pConn' + i);
        if (conn) conn.classList.remove('filled');
    }
    // Reset status text
    const txt = document.getElementById('pipelineStatusText');
    if (txt) {
        txt.textContent = '';
        txt.className = 'pipeline-status-text';
    }
}

function pipelineAdvance(stepIdx, message) {
    // Mark all previous steps as completed
    for (let i = 0; i <= stepIdx - 1; i++) {
        const prev = document.getElementById('pStep' + i);
        if (prev) {
            prev.classList.remove('active', 'error');
            prev.classList.add('completed');
        }
    }

    // Fill connectors up to this step
    for (let i = 1; i <= stepIdx; i++) {
        const conn = document.getElementById('pConn' + i);
        if (conn) conn.classList.add('filled');
    }

    // Set current step as active (or completed if it's the final step)
    const current = document.getElementById('pStep' + stepIdx);
    if (current) {
        current.classList.remove('error');
        if (stepIdx === 4) {
            // Final step — mark completed
            current.classList.remove('active');
            current.classList.add('completed');
        } else {
            current.classList.remove('completed');
            current.classList.add('active');
        }
    }

    currentPipelineStep = stepIdx;

    // Update status text
    const txt = document.getElementById('pipelineStatusText');
    if (txt) {
        txt.textContent = message || '';
        txt.className = 'pipeline-status-text' + (stepIdx === 4 ? ' success' : '');
    }
}

function pipelineError(message) {
    // Mark current active step as error
    const activeStep = currentPipelineStep >= 0 ? currentPipelineStep : 0;
    const step = document.getElementById('pStep' + activeStep);
    if (step) {
        step.classList.remove('active', 'completed');
        step.classList.add('error');
    }

    const txt = document.getElementById('pipelineStatusText');
    if (txt) {
        txt.textContent = message || 'Pipeline failed';
        txt.className = 'pipeline-status-text error';
    }
}
