/**
 * Cyber Ronin Control — Phase 25 API Client
 *
 * Handles:
 *   - Auth state (access_token + org context in localStorage)
 *   - Authenticated fetch with auto-redirect on 401
 *   - Production package localStorage cache
 *   - Utility helpers for UI pages
 */

const CRC = {

  // ── Auth State ────────────────────────────────────────────────

  getAuth() {
    try {
      const raw = localStorage.getItem('cr_auth');
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  },

  setAuth(data) {
    localStorage.setItem('cr_auth', JSON.stringify({
      access_token: data.access_token,
      org_id: String(data.org_id),
      user_id: String(data.user_id),
      email: data.email,
      role: data.role,
      tier: data.tier,
    }));
  },

  clearAuth() {
    localStorage.removeItem('cr_auth');
  },

  requireAuth() {
    const auth = this.getAuth();
    if (!auth || !auth.access_token) {
      window.location.href = '/ui/login';
      return null;
    }
    try {
      const payload = JSON.parse(atob(auth.access_token.split('.')[1]));
      if (payload.exp && payload.exp * 1000 <= Date.now()) {
        this.clearAuth();
        window.location.href = '/ui/login';
        return null;
      }
    } catch { /* malformed token — fall through to 401 from API */ }
    return auth;
  },

  // ── Fetch Wrapper ─────────────────────────────────────────────

  async fetch(path, options = {}) {
    const auth = this.getAuth();
    const headers = {
      'Content-Type': 'application/json',
      ...(auth?.access_token ? { 'Authorization': `Bearer ${auth.access_token}` } : {}),
      ...(options.headers || {}),
    };

    let response;
    try {
      response = await window.fetch(path, { ...options, headers });
    } catch (err) {
      throw new Error(`Network error: ${err.message}`);
    }

    if (response.status === 401) {
      this.clearAuth();
      window.location.href = '/ui/login';
      return null;
    }

    return response;
  },

  // ── Auth Actions ──────────────────────────────────────────────

  async login(email, password) {
    const response = await window.fetch('/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    });

    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      throw new Error(data.detail || 'Login failed');
    }

    const data = await response.json();
    this.setAuth(data);
    return data;
  },

  async logout() {
    try {
      await this.fetch('/auth/logout', { method: 'POST' });
    } catch { /* best effort */ }
    this.clearAuth();
    window.location.href = '/ui/login';
  },

  // ── Org Data ──────────────────────────────────────────────────

  async getReadiness(orgId) {
    const r = await this.fetch(`/orgs/${orgId}/readiness/latest`);
    if (!r) return null;
    if (r.status === 404) return null;
    if (!r.ok) throw new Error(`Readiness fetch failed: ${r.status}`);
    return r.json();
  },

  async getAlerts(orgId, status = 'ACTIVE') {
    const r = await this.fetch(`/orgs/${orgId}/alerts?status=${status}`);
    if (!r) return null;
    if (!r.ok) throw new Error(`Alerts fetch failed: ${r.status}`);
    return r.json();
  },

  async acknowledgeAlert(orgId, alertId) {
    const r = await this.fetch(`/orgs/${orgId}/alerts/${alertId}/acknowledge`, {
      method: 'POST',
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Acknowledge failed: ${r.status}`);
    return r.json();
  },

  // ── SHOGUN Generate ───────────────────────────────────────────

  async generateProduction(orgId, input) {
    const r = await this.fetch(`/orgs/${orgId}/shogun/generate`, {
      method: 'POST',
      body: JSON.stringify(input),
    });
    if (!r) return null;
    if (!r.ok) {
      const data = await r.json().catch(() => ({}));
      throw new Error(data.detail || `Generation failed: ${r.status}`);
    }
    const pkg = await r.json();
    this.addProduction(pkg);
    return pkg;
  },

  // ── Production Cache (localStorage) ──────────────────────────

  getProductions() {
    try {
      const raw = localStorage.getItem('cr_productions');
      return raw ? JSON.parse(raw) : [];
    } catch {
      return [];
    }
  },

  addProduction(pkg) {
    const productions = this.getProductions();
    const summary = {
      reasoning_id: pkg.reasoning_id,
      project_name: pkg.project_name,
      complexity: pkg.classification?.complexity || '—',
      archetype: pkg.classification?.archetype || '—',
      budget_pressure: pkg.classification?.budget_pressure || '—',
      risk_count: (pkg.risk_matrix || []).length,
      created_at: pkg.generated_at,
    };
    // Prepend; keep last 10
    const updated = [summary, ...productions.filter(p => p.reasoning_id !== pkg.reasoning_id)];
    localStorage.setItem('cr_productions', JSON.stringify(updated.slice(0, 10)));
    // Store full package keyed by reasoning_id
    try {
      localStorage.setItem(`cr_pkg_${pkg.reasoning_id}`, JSON.stringify(pkg));
    } catch {
      // localStorage quota — not critical
    }
  },

  getPackage(reasoningId) {
    try {
      const raw = localStorage.getItem(`cr_pkg_${reasoningId}`);
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  },

  // ── Formatting Helpers ────────────────────────────────────────

  formatDate(isoString) {
    if (!isoString) return '—';
    try {
      return new Date(isoString).toLocaleString(undefined, {
        dateStyle: 'medium',
        timeStyle: 'short',
      });
    } catch {
      return isoString;
    }
  },

  pressureBadge(level) {
    const map = { HIGH: 'badge-red', MEDIUM: 'badge-yellow', LOW: 'badge-green' };
    return map[level] || 'badge-gray';
  },

  likelihoodBadge(level) {
    const map = { HIGH: 'badge-red', MEDIUM: 'badge-yellow', LOW: 'badge-green' };
    return map[level] || 'badge-gray';
  },

  severityBadge(level) {
    const map = { HIGH: 'badge-red', MEDIUM: 'badge-yellow', LOW: 'badge-green',
                  CRITICAL: 'badge-red', WARNING: 'badge-yellow', INFO: 'badge-blue' };
    return map[level] || 'badge-gray';
  },

  complexityBadge(level) {
    const map = { MEGA: 'badge-red', COMPLEX: 'badge-yellow', MEDIUM: 'badge-blue', SIMPLE: 'badge-gray' };
    return map[level] || 'badge-gray';
  },

  readinessClass(score) {
    if (score >= 80) return 'green';
    if (score >= 50) return 'yellow';
    return 'red';
  },

  readinessStatus(score) {
    if (score >= 80) return { label: 'OPERATIONAL', cls: 'badge-green' };
    if (score >= 50) return { label: 'AT RISK', cls: 'badge-yellow' };
    return { label: 'CRITICAL', cls: 'badge-red' };
  },

  // Render a key-value list from a plain object
  renderKVList(obj) {
    if (!obj || typeof obj !== 'object') return '<span class="text-muted">No data</span>';
    const entries = Object.entries(obj).filter(([, v]) => v !== null && v !== undefined && v !== '');
    if (!entries.length) return '<span class="text-muted">No structured data</span>';
    return entries.map(([k, v]) => {
      const key = k.replace(/_/g, ' ');
      const val = Array.isArray(v) ? v.join(', ') : String(v);
      return `<div class="kv-item"><span class="kv-key">${this.escHtml(key)}</span><span class="kv-value">${this.escHtml(val)}</span></div>`;
    }).join('');
  },

  escHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  },

  // Show/hide loading overlay
  showLoading(title = 'Processing…', sub = '') {
    const el = document.getElementById('loading-overlay');
    if (!el) return;
    el.querySelector('.loading-title').textContent = title;
    el.querySelector('.loading-sub').textContent = sub;
    el.classList.add('visible');
  },

  hideLoading() {
    document.getElementById('loading-overlay')?.classList.remove('visible');
  },

  // ── Projects (Phase 25A) ──────────────────────────────────────

  async createProject(orgId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Create project failed: ${r.status}`);
    }
    return r.json();
  },

  async getProjects(orgId, params = {}) {
    const qs = new URLSearchParams(params).toString();
    const r = await this.fetch(`/orgs/${orgId}/projects${qs ? '?' + qs : ''}`);
    if (!r) return null;
    if (!r.ok) throw new Error(`List projects failed: ${r.status}`);
    return r.json();
  },

  async getProject(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}`);
    if (!r) return null;
    if (r.status === 404) return null;
    if (!r.ok) throw new Error(`Get project failed: ${r.status}`);
    return r.json();
  },

  async updateProject(orgId, projectId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Update project failed: ${r.status}`);
    }
    return r.json();
  },

  async updatePhase(orgId, projectId, phaseName, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/phases/${phaseName}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Update phase failed: ${r.status}`);
    }
    return r.json();
  },

  async addMilestone(orgId, projectId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/milestones`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Add milestone failed: ${r.status}`);
    }
    return r.json();
  },

  async updateMilestone(orgId, projectId, milestoneId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/milestones/${milestoneId}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Update milestone failed: ${r.status}`);
    }
    return r.json();
  },

  async deleteMilestone(orgId, projectId, milestoneId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/milestones/${milestoneId}`, {
      method: 'DELETE',
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Delete milestone failed: ${r.status}`);
    return true;
  },

  async linkCallSheet(orgId, projectId, callSheetId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/link-call-sheet`, {
      method: 'POST',
      body: JSON.stringify({ call_sheet_id: callSheetId }),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Link call sheet failed: ${r.status}`);
    }
    return r.json();
  },

  projectStatusBadge(status) {
    const map = {
      planning: 'badge-blue',
      active: 'badge-green',
      on_hold: 'badge-yellow',
      closed: 'badge-gray',
      archived: 'badge-gray',
    };
    return map[status] || 'badge-gray';
  },

  milestoneStatusBadge(status) {
    const map = {
      not_started: 'badge-gray',
      in_progress: 'badge-blue',
      complete: 'badge-green',
      blocked: 'badge-red',
      skipped: 'badge-gray',
    };
    return map[status] || 'badge-gray';
  },

  phaseStatusBadge(status) {
    const map = {
      not_required: 'badge-gray',
      planned: 'badge-blue',
      active: 'badge-green',
      complete: 'badge-green',
      skipped: 'badge-gray',
    };
    return map[status] || 'badge-gray';
  },

  csStatusBadge(status) {
    const map = {
      draft: 'badge-blue',
      locked: 'badge-yellow',
      sent: 'badge-green',
    };
    return map[status] || 'badge-gray';
  },

  // ── Call Sheet Engine (Phase 25B) ─────────────────────────────

  async generateCallSheet(orgId, projectId, data) {
    const r = await this.fetch(
      `/orgs/${orgId}/projects/${projectId}/call-sheets/generate`,
      { method: 'POST', body: JSON.stringify(data) },
    );
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Generate failed: ${r.status}`);
    }
    return r.json();
  },

  async getProjectCallSheets(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/call-sheets?limit=100`);
    if (!r || !r.ok) return [];
    const all = await r.json();
    return all.filter(cs => cs.project_id === projectId);
  },

  async getOrgCallSheets(orgId, params = {}) {
    const qs = new URLSearchParams(params).toString();
    const r = await this.fetch(`/orgs/${orgId}/call-sheets${qs ? '?' + qs : ''}`);
    if (!r || !r.ok) return [];
    return r.json();
  },

  async getCallSheetEngine(callSheetId) {
    const r = await this.fetch(`/call-sheets/${callSheetId}`);
    if (!r) return null;
    if (r.status === 404) return null;
    if (!r.ok) throw new Error(`Get call sheet failed: ${r.status}`);
    return r.json();
  },

  // ── Scene Breakdown (Sprint 1) ───────────────────────────────

  async createScene(orgId, projectId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/scenes`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Create scene failed: ${r.status}`);
    }
    return r.json();
  },

  async getScenes(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/scenes`);
    if (!r) return [];
    if (!r.ok) throw new Error(`List scenes failed: ${r.status}`);
    return r.json();
  },

  async getShootSchedule(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/shooting-schedule`);
    if (!r) return null;
    if (!r.ok) throw new Error(`Shoot schedule failed: ${r.status}`);
    return r.json();
  },

  async updateScene(orgId, projectId, sceneId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/scenes/${sceneId}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Update scene failed: ${r.status}`);
    }
    return r.json();
  },

  async deleteScene(orgId, projectId, sceneId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/scenes/${sceneId}`, {
      method: 'DELETE',
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Delete scene failed: ${r.status}`);
    return true;
  },

  // ── Budget Lines (Sprint 1) ───────────────────────────────────

  async createBudgetLine(orgId, projectId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/budget`, {
      method: 'POST',
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Create budget line failed: ${r.status}`);
    }
    return r.json();
  },

  async getBudget(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/budget`);
    if (!r) return null;
    if (!r.ok) throw new Error(`Get budget failed: ${r.status}`);
    return r.json();
  },

  async updateBudgetLine(orgId, projectId, lineId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/budget/${lineId}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      throw new Error(d.detail || `Update budget line failed: ${r.status}`);
    }
    return r.json();
  },

  async deleteBudgetLine(orgId, projectId, lineId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/budget/${lineId}`, {
      method: 'DELETE',
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Delete budget line failed: ${r.status}`);
    return true;
  },

  // ── Crew Roster (Sprint 2) ────────────────────────────────────

  async createCrewMember(orgId, projectId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/crew`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Create crew member failed: ${r.status}`);
    return r.json();
  },

  async getCrewRoster(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/crew`);
    if (!r) return null;
    if (!r.ok) throw new Error(`Crew roster fetch failed: ${r.status}`);
    return r.json();
  },

  async getCrewSummary(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/crew/summary`);
    if (!r) return null;
    if (!r.ok) throw new Error(`Crew summary fetch failed: ${r.status}`);
    return r.json();
  },

  async updateCrewMember(orgId, projectId, memberId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/crew/${memberId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Update crew member failed: ${r.status}`);
    return r.json();
  },

  async deleteCrewMember(orgId, projectId, memberId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/crew/${memberId}`, {
      method: 'DELETE',
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Delete crew member failed: ${r.status}`);
    return true;
  },

  // ── Deliverables (Sprint 2) ───────────────────────────────────

  async createDeliverable(orgId, projectId, data) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/deliverables`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Create deliverable failed: ${r.status}`);
    return r.json();
  },

  async getDeliverables(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/deliverables`);
    if (!r) return null;
    if (!r.ok) throw new Error(`Deliverables fetch failed: ${r.status}`);
    return r.json();
  },

  async updateDeliverable(orgId, projectId, deliverableId, data) {
    const r = await this.fetch(
      `/orgs/${orgId}/projects/${projectId}/deliverables/${deliverableId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Update deliverable failed: ${r.status}`);
    return r.json();
  },

  async deleteDeliverable(orgId, projectId, deliverableId) {
    const r = await this.fetch(
      `/orgs/${orgId}/projects/${projectId}/deliverables/${deliverableId}`, {
      method: 'DELETE',
    });
    if (!r) return null;
    if (!r.ok) throw new Error(`Delete deliverable failed: ${r.status}`);
    return true;
  },

  // ── Badge helpers (Sprint 2) ──────────────────────────────────

  contractStatusBadge(s) {
    const map = {
      pending: 'badge-gray', offered: 'badge-blue',
      signed: 'badge-green', declined: 'badge-red', completed: 'badge-gray',
    };
    return `<span class="badge ${map[s] || 'badge-gray'}">${s}</span>`;
  },

  deliverableStatusBadge(s) {
    const map = {
      pending: 'badge-gray', in_progress: 'badge-blue',
      submitted: 'badge-yellow', approved: 'badge-green', rejected: 'badge-red',
    };
    return `<span class="badge ${map[s] || 'badge-gray'}">${s.replace('_', ' ')}</span>`;
  },

  // ── Locations (Sprint 3A) ─────────────────────────────────────

  async createLocation(orgId, projectId, payload) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/locations`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!r.ok) throw new Error(await r.text());
    return r.json();
  },

  async getLocations(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/locations`);
    if (!r) return [];
    if (!r.ok) throw new Error(`Locations fetch failed: ${r.status}`);
    return r.json();
  },

  async getPermitSummary(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/locations/permit-summary`);
    if (!r) return null;
    if (!r.ok) throw new Error(`Permit summary fetch failed: ${r.status}`);
    return r.json();
  },

  async updateLocation(orgId, projectId, locationId, payload) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/locations/${locationId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!r.ok) throw new Error(await r.text());
    return r.json();
  },

  async deleteLocation(orgId, projectId, locationId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/locations/${locationId}`, {
      method: 'DELETE',
    });
    if (!r.ok && r.status !== 204) throw new Error(await r.text());
  },

  permitStatusBadge(s) {
    const map = {
      not_required: 'badge-gray', pending: 'badge-yellow',
      applied: 'badge-gray', approved: 'badge-green', denied: 'badge-red',
    };
    return `<span class="badge ${map[s] || 'badge-gray'}">${s.replace(/_/g,' ')}</span>`;
  },

  // ── Cast Management (Sprint 3B) ───────────────────────────────

  async createCastMember(orgId, projectId, payload) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/cast`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!r.ok) throw new Error(await r.text());
    return r.json();
  },

  async getCastRoster(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/cast`);
    if (!r) return [];
    if (!r.ok) throw new Error(`Cast roster fetch failed: ${r.status}`);
    return r.json();
  },

  async getCastSummary(orgId, projectId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/cast/summary`);
    if (!r) return null;
    if (!r.ok) throw new Error(`Cast summary fetch failed: ${r.status}`);
    return r.json();
  },

  async updateCastMember(orgId, projectId, memberId, payload) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/cast/${memberId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!r.ok) throw new Error(await r.text());
    return r.json();
  },

  async deleteCastMember(orgId, projectId, memberId) {
    const r = await this.fetch(`/orgs/${orgId}/projects/${projectId}/cast/${memberId}`, {
      method: 'DELETE',
    });
    if (!r.ok && r.status !== 204) throw new Error(await r.text());
  },

  castStatusBadge(s) {
    const map = {
      confirmed: 'badge-green', offered: 'badge-yellow',
      enquiry: 'badge-gray', declined: 'badge-red', released: 'badge-gray',
    };
    return `<span class="badge ${map[s] || 'badge-gray'}">${s.toUpperCase()}</span>`;
  },

  // ── Audit / Events (Phase 26B) ────────────────────────────────

  async getOrgEvents(orgId, params = {}) {
    const qs = new URLSearchParams(params).toString();
    const r  = await this.fetch(`/orgs/${orgId}/events${qs ? '?' + qs : ''}`);
    if (!r) return null;
    if (!r.ok) throw new Error(`Events fetch failed: ${r.status}`);
    return r.json();
  },

  // Flash an error message into an element
  showError(elementId, message) {
    const el = document.getElementById(elementId);
    if (!el) return;
    el.textContent = message;
    el.style.display = 'block';
  },

  clearError(elementId) {
    const el = document.getElementById(elementId);
    if (!el) return;
    el.textContent = '';
    el.style.display = 'none';
  },
};

// Global: update sidebar user info if present
document.addEventListener('DOMContentLoaded', () => {
  const emailEl = document.getElementById('sidebar-user-email');
  if (emailEl) {
    const auth = CRC.getAuth();
    if (auth?.email) emailEl.textContent = auth.email;
  }
});
