/**
 * Document Center — Production Document Management (Phase 26)
 * 
 * Features:
 * - Folder navigation by production phase
 * - Document upload with drag-drop
 * - Status tracking (pending/approved/rejected/expired)
 * - Expiration alerts
 * - Approval workflow with API integration
 */

(function() {
  'use strict';

  // ── State ──────────────────────────────────────────────────────────
  let currentFolder = 'all';
  let currentStatus = 'all';
  let currentType = 'all';
  let searchQuery = '';
  let documents = [];
  let currentProjectId = null; // Set from URL or context

  // ── API Configuration ─────────────────────────────────────────────
  const API_BASE = '/api/v1/user-documents';

  // ── Initialization ────────────────────────────────────────────────
  async function init() {
    cacheElements();
    bindEvents();
    setupDragDrop(els.uploadZone);
    
    // Load storage configuration
    await loadStorageConfig();
    
    // Load documents from API
    loadDocuments();
    loadStats();
  }
  
  async function loadStorageConfig() {
    try {
      const response = await fetch('/api/v1/storage/settings');
      if (response.ok) {
        const config = await response.json();
        window.storageMode = config.mode;
        
        // Show storage mode indicator
        const indicator = document.getElementById('storageModeIndicator');
        if (indicator) {
          indicator.style.display = 'inline-flex';
          indicator.className = `storage-mode-indicator ${config.mode}`;
          
          let label = config.mode === 'local' ? '💻 Local' : 
                      config.mode === 'hybrid' ? '☁️ Hybrid' : 
                      config.mode === 'google_drive' ? '🌐 Cloud' : config.mode;
          
          if (config.mode === 'hybrid') {
            label += ' (syncing to Google Drive)';
          }
          
          indicator.querySelector('.mode-label').textContent = label;
        }
      }
    } catch (e) {
      console.error('Failed to load storage config:', e);
      window.storageMode = 'local';
    }
  }

  let els = {};
  function cacheElements() {
    els.uploadZone = document.getElementById('uploadZone');
    els.uploadModal = document.getElementById('uploadModal');
    els.closeModalBtn = document.getElementById('closeModalBtn');
    els.cancelUploadBtn = document.getElementById('cancelUploadBtn');
    els.confirmUploadBtn = document.getElementById('confirmUploadBtn');
    els.modalFileInput = document.getElementById('modalFileInput');
    els.documentsTbody = document.getElementById('documentsTbody');
    els.emptyState = document.getElementById('emptyState');
    els.searchInput = document.getElementById('searchInput');
    els.filterStatus = document.getElementById('filterStatus');
    els.filterType = document.getElementById('filterType');
    els.statTotal = document.getElementById('statTotal');
    els.statPending = document.getElementById('statPending');
    els.statExpiring = document.getElementById('statExpiring');
    els.statExpired = document.getElementById('statExpired');
    els.docAlertBadge = document.getElementById('doc-alert-count');
    els.folderButtons = document.querySelectorAll('.folder-btn');
  }

  function bindEvents() {
    // Folder navigation
    els.folderButtons.forEach(btn => {
      btn.addEventListener('click', () => {
        const folder = btn.dataset.folder;
        setFolder(folder);
        updateActiveFolder(btn);
      });
    });

    // Search
    els.searchInput?.addEventListener('input', (e) => {
      searchQuery = e.target.value.toLowerCase();
      renderDocuments();
    });

    // Filters
    els.filterStatus?.addEventListener('change', (e) => {
      currentStatus = e.target.value;
      renderDocuments();
    });

    els.filterType?.addEventListener('change', (e) => {
      currentType = e.target.value;
      renderDocuments();
    });

    // Modal
    els.closeModalBtn?.addEventListener('click', closeUploadModal);
    els.cancelUploadBtn?.addEventListener('click', closeUploadModal);
    els.confirmUploadBtn?.addEventListener('click', handleUpload);
    els.modalFileInput?.addEventListener('change', handleFileSelect);

    // Close modal on outside click
    els.uploadModal?.addEventListener('click', (e) => {
      if (e.target === els.uploadModal) closeUploadModal();
    });
  }

  // ── API Integration ───────────────────────────────────────────────
  async function loadDocuments() {
    try {
      const params = new URLSearchParams();
      if (currentFolder !== 'all') {
        params.append('folder', currentFolder);
      }
      if (currentProjectId) {
        params.append('project_id', currentProjectId);
      }
      
      const response = await fetch(`${API_BASE}/?${params.toString()}`);
      if (!response.ok) throw new Error('Failed to load documents');
      
      const data = await response.json();
      documents = data.documents.map(doc => ({
        id: doc.id,
        filename: doc.title,
        title: doc.title,
        category: doc.folder || doc.category.toLowerCase(),
        file_type: getFileExtension(doc.file_type),
        uploaded_at: doc.uploaded_at,
        uploaded_by: doc.uploaded_by,
        status: doc.verification_status === 'verified' ? 'verified' : 
                doc.verification_status === 'rejected' ? 'rejected' : 'pending',
        expiry_date: doc.expiry_date,
        required_for_readiness: doc.required_for_readiness,
        size: formatFileSize(doc.file_size || 0),
        is_expired: doc.is_expired,
        is_expiring_soon: doc.is_expiring_soon,
        reviewed_by: doc.reviewed_by,
        reviewed_at: doc.reviewed_at,
        review_notes: doc.review_notes
      }));
      
      renderDocuments();
      updateStats();
    } catch (error) {
      console.error('Error loading documents:', error);
      showNotification('Failed to load documents. Using demo data.', 'error');
      // Fall back to demo data
      loadDemoData();
    }
  }

  async function loadStats() {
    try {
      const params = new URLSearchParams();
      if (currentProjectId) {
        params.append('project_id', currentProjectId);
      }
      
      const response = await fetch(`${API_BASE}/stats/dashboard?${params.toString()}`);
      if (!response.ok) throw new Error('Failed to load stats');
      
      const stats = await response.json();
      els.statTotal.textContent = stats.total;
      els.statPending.textContent = stats.pending_approval;
      els.statExpiring.textContent = stats.expiring_soon;
      els.statExpired.textContent = stats.expired;
      
      // Show badge if there are issues
      const issues = stats.expiring_soon + stats.expired + stats.pending_approval;
      if (issues > 0 && els.docAlertBadge) {
        els.docAlertBadge.style.display = 'flex';
        els.docAlertBadge.textContent = issues > 9 ? '9+' : issues;
      }
    } catch (error) {
      console.error('Error loading stats:', error);
    }
  }

  async function approveDocument(docId, notes = '') {
    try {
      const response = await fetch(`${API_BASE}/${docId}/verify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          verified_by: getCurrentUserEmail(),
          verified_by_id: getCurrentUserId(),
          review_notes: notes
        })
      });
      
      if (!response.ok) throw new Error('Failed to approve document');
      
      showNotification('Document approved successfully', 'success');
      loadDocuments();
      loadStats();
    } catch (error) {
      console.error('Error approving document:', error);
      showNotification('Failed to approve document', 'error');
    }
  }

  async function rejectDocument(docId, reason) {
    try {
      const response = await fetch(`${API_BASE}/${docId}/reject`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          rejected_by: getCurrentUserEmail(),
          rejected_by_id: getCurrentUserId(),
          reason: reason
        })
      });
      
      if (!response.ok) throw new Error('Failed to reject document');
      
      showNotification('Document rejected', 'success');
      loadDocuments();
      loadStats();
    } catch (error) {
      console.error('Error rejecting document:', error);
      showNotification('Failed to reject document', 'error');
    }
  }

  async function moveDocument(docId, newFolder) {
    try {
      const response = await fetch(`${API_BASE}/${docId}/move`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          folder: newFolder,
          moved_by: getCurrentUserEmail()
        })
      });
      
      if (!response.ok) throw new Error('Failed to move document');
      
      showNotification(`Document moved to ${formatCategory(newFolder)}`, 'success');
      loadDocuments();
    } catch (error) {
      console.error('Error moving document:', error);
      showNotification('Failed to move document', 'error');
    }
  }

  // ── Demo Data (Fallback) ──────────────────────────────────────────
  // Demo data covering all 6 folders matching The_Map_Pro structure
  function loadDemoData() {
    documents = [
      // 01_Development (5 items)
      {
        id: 'doc-dev-1',
        filename: 'Creative_Brief_Project_A.docx',
        title: 'Creative Brief - Project A',
        category: 'development',
        file_type: 'doc',
        uploaded_at: '2026-02-15T16:45:00Z',
        uploaded_by: 'creative@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: false,
        size: '2.1 MB'
      },
      {
        id: 'doc-dev-2',
        filename: 'Treatment_Template.docx',
        title: 'Treatment Template',
        category: 'development',
        file_type: 'doc',
        uploaded_at: '2026-02-10T09:00:00Z',
        uploaded_by: 'director@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: false,
        size: '1.5 MB'
      },
      
      // 02_Pre_Production (10+ items)
      {
        id: 'doc-pre-1',
        filename: 'Production_Insurance_Certificate.pdf',
        title: 'Production Insurance Certificate',
        category: 'insurance',
        file_type: 'pdf',
        uploaded_at: '2026-02-20T10:30:00Z',
        uploaded_by: 'sven@cyberronin.com',
        status: 'verified',
        expiry_date: '2026-12-31',
        required_for_readiness: true,
        size: '2.4 MB'
      },
      {
        id: 'doc-pre-2',
        filename: 'Location_Permit_Downtown.pdf',
        title: 'Location Permit - Downtown',
        category: 'permits',
        file_type: 'pdf',
        uploaded_at: '2026-02-22T14:15:00Z',
        uploaded_by: 'prod@company.com',
        status: 'pending',
        expiry_date: '2026-06-15',
        required_for_readiness: true,
        size: '1.1 MB'
      },
      {
        id: 'doc-pre-3',
        filename: 'Talent_Appearance_Release.pdf',
        title: 'Talent Appearance Release',
        category: 'contracts',
        file_type: 'pdf',
        uploaded_at: '2026-02-23T09:00:00Z',
        uploaded_by: 'legal@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: true,
        size: '856 KB'
      },
      {
        id: 'doc-pre-4',
        filename: 'Master_Budget_2026.xlsx',
        title: 'Master Budget And Schedule',
        category: 'pre-production',
        file_type: 'xls',
        uploaded_at: '2026-02-19T13:30:00Z',
        uploaded_by: 'finance@company.com',
        status: 'pending',
        expiry_date: null,
        required_for_readiness: false,
        size: '3.2 MB'
      },
      {
        id: 'doc-pre-5',
        filename: 'COI_Request_Template.docx',
        title: 'COI Request Template',
        category: 'insurance',
        file_type: 'doc',
        uploaded_at: '2026-02-21T10:00:00Z',
        uploaded_by: 'insurance@broker.com',
        status: 'pending',
        expiry_date: '2026-03-01',
        required_for_readiness: true,
        size: '45 KB'
      },
      {
        id: 'doc-pre-6',
        filename: 'Location_Scout_Checklist.docx',
        title: 'Location Scout Checklist',
        category: 'pre-production',
        file_type: 'doc',
        uploaded_at: '2026-02-18T11:00:00Z',
        uploaded_by: 'locations@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: true,
        size: '780 KB'
      },
      {
        id: 'doc-pre-7',
        filename: 'Crew_Deal_Memo.docx',
        title: 'Crew Deal Memo',
        category: 'contracts',
        file_type: 'doc',
        uploaded_at: '2026-02-17T15:30:00Z',
        uploaded_by: 'hr@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: true,
        size: '520 KB'
      },
      
      // 03_Production (8 items)
      {
        id: 'doc-prod-1',
        filename: 'Callsheet_Day01.xlsx',
        title: 'Callsheet Day 01',
        category: 'production',
        file_type: 'xls',
        uploaded_at: '2026-02-25T06:00:00Z',
        uploaded_by: 'ad@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: true,
        size: '1.2 MB'
      },
      {
        id: 'doc-prod-2',
        filename: 'Daily_Production_Report.pdf',
        title: 'Daily Production Report',
        category: 'production',
        file_type: 'pdf',
        uploaded_at: '2026-02-25T22:00:00Z',
        uploaded_by: 'producer@company.com',
        status: 'pending',
        expiry_date: null,
        required_for_readiness: false,
        size: '890 KB'
      },
      {
        id: 'doc-prod-3',
        filename: 'Safety_Briefing.pdf',
        title: 'Safety Briefing',
        category: 'production',
        file_type: 'pdf',
        uploaded_at: '2026-02-24T08:00:00Z',
        uploaded_by: 'safety@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: true,
        size: '1.5 MB'
      },
      {
        id: 'doc-prod-4',
        filename: 'Risk_Assessment.pdf',
        title: 'Risk Assessment',
        category: 'production',
        file_type: 'pdf',
        uploaded_at: '2026-02-20T10:00:00Z',
        uploaded_by: 'safety@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: true,
        size: '2.1 MB'
      },
      
      // 04_Post_Production (7 items)
      {
        id: 'doc-post-1',
        filename: 'Client_Approval_Workflow.docx',
        title: 'Client Approval Workflow',
        category: 'post-production',
        file_type: 'doc',
        uploaded_at: '2026-03-01T09:00:00Z',
        uploaded_by: 'post@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: false,
        size: '1.8 MB'
      },
      {
        id: 'doc-post-2',
        filename: 'DIT_Handoff_Log.xlsx',
        title: 'DIT Handoff Log',
        category: 'post-production',
        file_type: 'xls',
        uploaded_at: '2026-02-28T18:00:00Z',
        uploaded_by: 'dit@company.com',
        status: 'pending',
        expiry_date: null,
        required_for_readiness: true,
        size: '950 KB'
      },
      {
        id: 'doc-post-3',
        filename: 'Revision_And_Asset_Tracker.xlsx',
        title: 'Revision And Asset Tracker',
        category: 'post-production',
        file_type: 'xls',
        uploaded_at: '2026-03-02T14:00:00Z',
        uploaded_by: 'editor@company.com',
        status: 'pending',
        expiry_date: null,
        required_for_readiness: false,
        size: '1.1 MB'
      },
      {
        id: 'doc-post-4',
        filename: 'Audio_Color_Specs.docx',
        title: 'Audio Color Specs',
        category: 'post-production',
        file_type: 'doc',
        uploaded_at: '2026-03-01T11:00:00Z',
        uploaded_by: 'colorist@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: false,
        size: '2.3 MB'
      },
      
      // 05_Delivery (5 items)
      {
        id: 'doc-del-1',
        filename: 'Delivery_Checklist.docx',
        title: 'Delivery Checklist',
        category: 'delivery',
        file_type: 'doc',
        uploaded_at: '2026-03-10T09:00:00Z',
        uploaded_by: 'delivery@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: true,
        size: '890 KB'
      },
      {
        id: 'doc-del-2',
        filename: 'Archive_Structure_Template.docx',
        title: 'Archive Structure Template',
        category: 'delivery',
        file_type: 'doc',
        uploaded_at: '2026-03-08T10:00:00Z',
        uploaded_by: 'archive@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: false,
        size: '1.2 MB'
      },
      {
        id: 'doc-del-3',
        filename: 'Project_Wrap_Report.docx',
        title: 'Project Wrap Report',
        category: 'delivery',
        file_type: 'doc',
        uploaded_at: '2026-03-12T16:00:00Z',
        uploaded_by: 'producer@company.com',
        status: 'pending',
        expiry_date: null,
        required_for_readiness: false,
        size: '1.5 MB'
      },
      
      // 06_Client_Management (6 items)
      {
        id: 'doc-client-1',
        filename: 'Scope_Of_Work.docx',
        title: 'Scope Of Work',
        category: 'client-management',
        file_type: 'doc',
        uploaded_at: '2026-02-05T10:00:00Z',
        uploaded_by: 'ep@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: true,
        size: '1.8 MB'
      },
      {
        id: 'doc-client-2',
        filename: 'Invoice_Template.xlsx',
        title: 'Invoice Template',
        category: 'client-management',
        file_type: 'xls',
        uploaded_at: '2026-02-01T09:00:00Z',
        uploaded_by: 'finance@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: false,
        size: '650 KB'
      },
      {
        id: 'doc-client-3',
        filename: 'Change_Order.docx',
        title: 'Change Order',
        category: 'client-management',
        file_type: 'doc',
        uploaded_at: '2026-03-05T14:00:00Z',
        uploaded_by: 'producer@company.com',
        status: 'pending',
        expiry_date: null,
        required_for_readiness: true,
        size: '920 KB'
      },
      {
        id: 'doc-client-4',
        filename: 'Client_Communication_Scripts.docx',
        title: 'Client Communication Scripts',
        category: 'client-management',
        file_type: 'doc',
        uploaded_at: '2026-02-10T11:00:00Z',
        uploaded_by: 'ep@company.com',
        status: 'verified',
        expiry_date: null,
        required_for_readiness: false,
        size: '1.1 MB'
      }
    ];
    renderDocuments();
    updateStats();
  }

  // ── Drag & Drop ───────────────────────────────────────────────────
  function setupDragDrop(zone) {
    if (!zone) return;

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
      zone.addEventListener(eventName, preventDefaults, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
      zone.addEventListener(eventName, () => zone.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
      zone.addEventListener(eventName, () => zone.classList.remove('dragover'), false);
    });

    zone.addEventListener('drop', handleDrop, false);
  }

  function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
  }

  function handleDrop(e) {
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      openUploadModal();
      window.pendingFiles = files;
    }
  }

  function handleFileSelect(e) {
    window.pendingFiles = e.target.files;
  }

  // ── Folder Navigation ─────────────────────────────────────────────
  function setFolder(folder) {
    currentFolder = folder;
    loadDocuments(); // Reload with folder filter
  }

  function updateActiveFolder(activeBtn) {
    document.querySelectorAll('.folder-btn').forEach(btn => {
      btn.classList.remove('active');
    });
    activeBtn.classList.add('active');
  }

  // ── Rendering ─────────────────────────────────────────────────────
  function renderDocuments() {
    const filtered = filterDocuments();

    if (filtered.length === 0) {
      els.documentsTbody.innerHTML = '';
      els.emptyState.style.display = 'block';
      return;
    }

    els.emptyState.style.display = 'none';
    els.documentsTbody.innerHTML = filtered.map(doc => renderDocRow(doc)).join('');
    
    // Bind approve/reject buttons
    document.querySelectorAll('.btn-approve').forEach(btn => {
      btn.addEventListener('click', () => {
        const docId = btn.dataset.docId;
        approveDocument(docId);
      });
    });
    
    document.querySelectorAll('.btn-reject').forEach(btn => {
      btn.addEventListener('click', () => {
        const docId = btn.dataset.docId;
        const reason = prompt('Enter rejection reason:');
        if (reason) rejectDocument(docId, reason);
      });
    });
  }

  function filterDocuments() {
    return documents.filter(doc => {
      // Folder filter
      if (currentFolder !== 'all' && doc.category !== currentFolder) {
        if (currentFolder === 'insurance' && doc.category === 'permits') return true;
        return false;
      }

      // Status filter
      if (currentStatus !== 'all' && doc.status !== currentStatus) return false;

      // Type filter
      if (currentType !== 'all' && doc.file_type !== currentType) return false;

      // Search
      if (searchQuery) {
        const searchText = `${doc.title} ${doc.filename}`.toLowerCase();
        if (!searchText.includes(searchQuery)) return false;
      }

      return true;
    });
  }

  function renderDocRow(doc) {
    const iconClass = getFileIconClass(doc.file_type);
    const statusBadge = getStatusBadge(doc);
    const expiryInfo = getExpiryInfo(doc);
    const uploadedDate = formatDate(doc.uploaded_at);
    const actions = getDocActions(doc);
    const syncIndicator = getSyncIndicator(doc);

    return `
      <tr data-doc-id="${doc.id}">
        <td><input type="checkbox" class="doc-checkbox"></td>
        <td>
          <div class="doc-name">
            <div class="doc-icon ${iconClass}">
              ${getFileIconSvg(doc.file_type)}
            </div>
            <div>
              <div class="doc-title">
                ${escapeHtml(doc.title)}
                ${syncIndicator}
              </div>
              <div class="doc-meta">${escapeHtml(doc.filename)} • ${doc.size}</div>
            </div>
          </div>
        </td>
        <td><span class="badge">${formatCategory(doc.category)}</span></td>
        <td>
          <div>${uploadedDate}</div>
          <div class="doc-meta">${escapeHtml(doc.uploaded_by)}</div>
        </td>
        <td>${statusBadge}</td>
        <td>${expiryInfo}</td>
        <td>
          <div style="display: flex; gap: 4px;">
            ${actions}
          </div>
        </td>
      </tr>
    `;
  }

  function getSyncIndicator(doc) {
    // Show cloud icon if synced to secondary storage
    if (doc.has_cloud_backup || doc.storage_secondary_provider) {
      return `<span class="sync-indicator synced" title="Backed up to ${doc.storage_secondary_provider || 'cloud'}">☁️</span>`;
    }
    // Show pending icon if hybrid mode active but not synced
    if (window.storageMode === 'hybrid' && !doc.storage_secondary_provider) {
      return `<span class="sync-indicator pending" title="Pending cloud backup">⏳</span>`;
    }
    return '';
  }

  function getDocActions(doc) {
    const viewBtn = `<button class="btn btn-xs btn-secondary" onclick="previewDoc('${doc.id}')">View</button>`;
    const downloadBtn = `<button class="btn btn-xs btn-secondary" onclick="downloadDoc('${doc.id}')">↓</button>`;
    
    if (doc.status === 'pending') {
      const approveBtn = `<button class="btn btn-xs btn-success btn-approve" data-doc-id="${doc.id}">✓</button>`;
      const rejectBtn = `<button class="btn btn-xs btn-danger btn-reject" data-doc-id="${doc.id}">✗</button>`;
      return `${viewBtn} ${approveBtn} ${rejectBtn} ${downloadBtn}`;
    }
    
    return `${viewBtn} ${downloadBtn}`;
  }

  function getFileIconClass(type) {
    const map = { pdf: 'pdf', doc: 'doc', docx: 'doc', xls: 'xls', xlsx: 'xls' };
    return map[type] || 'default';
  }

  function getFileIconSvg(type) {
    const icons = {
      pdf: '<svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><path d="M4 1h5l3 3v11H4V1z"/><path d="M9 1v3h3"/></svg>',
      doc: '<svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><path d="M4 1h5l3 3v11H4V1z"/><path d="M9 1v3h3"/><path d="M6 6h4M6 9h4M6 12h4"/></svg>',
      xls: '<svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor"><path d="M4 1h5l3 3v11H4V1z"/><path d="M9 1v3h3"/><rect x="6" y="7" width="2" height="2"/><rect x="9" y="7" width="2" height="2"/><rect x="6" y="10" width="2" height="2"/><rect x="9" y="10" width="2" height="2"/></svg>'
    };
    return icons[type] || icons.pdf;
  }

  function getStatusBadge(doc) {
    const statusConfig = {
      verified: { class: 'verified', icon: '✓', text: 'Approved' },
      pending: { class: 'pending', icon: '⏳', text: 'Pending' },
      rejected: { class: 'rejected', icon: '✗', text: 'Rejected' },
      expired: { class: 'expired', icon: '⚠️', text: 'Expired' }
    };

    // Check if expiring soon
    if (doc.expiry_date && doc.status !== 'expired') {
      const days = daysUntilExpiry(doc.expiry_date);
      if (days <= 7 && days >= 0) {
        return `<span class="status-badge expiring">⚠️ Expires in ${days}d</span>`;
      }
    }

    const config = statusConfig[doc.status] || statusConfig.pending;
    return `<span class="status-badge ${config.class}">${config.icon} ${config.text}</span>`;
  }

  function getExpiryInfo(doc) {
    if (!doc.expiry_date) return '<span class="doc-meta">No expiry</span>';
    
    const days = daysUntilExpiry(doc.expiry_date);
    const dateStr = formatDateShort(doc.expiry_date);
    
    if (days < 0) return `<span style="color: var(--red); font-weight: 500;">${dateStr}</span>`;
    if (days <= 7) return `<span style="color: var(--yellow); font-weight: 500;">${dateStr} (${days}d)</span>`;
    return dateStr;
  }

  // ── Stats ──────────────────────────────────────────────────────────
  function updateStats() {
    const now = new Date();
    const expiringSoon = documents.filter(d => {
      if (!d.expiry_date || d.status === 'expired') return false;
      const days = daysUntilExpiry(d.expiry_date);
      return days >= 0 && days <= 7;
    }).length;

    const expired = documents.filter(d => d.status === 'expired').length;
    const pending = documents.filter(d => d.status === 'pending').length;

    els.statTotal.textContent = documents.length;
    els.statPending.textContent = pending;
    els.statExpiring.textContent = expiringSoon;
    els.statExpired.textContent = expired;

    // Show badge if there are issues
    const issues = expiringSoon + expired + pending;
    if (issues > 0 && els.docAlertBadge) {
      els.docAlertBadge.style.display = 'flex';
      els.docAlertBadge.textContent = issues > 9 ? '9+' : issues;
    }
  }

  // ── Modal Actions ─────────────────────────────────────────────────
  function openUploadModal() {
    els.uploadModal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
  }

  function closeUploadModal() {
    els.uploadModal.style.display = 'none';
    document.body.style.overflow = '';
    window.pendingFiles = null;
    els.modalFileInput.value = '';
  }

  async function handleUpload() {
    if (!window.pendingFiles || window.pendingFiles.length === 0) {
      alert('Please select files to upload');
      return;
    }

    // Get form values
    const category = document.getElementById('upload-category').value;
    const expiry = document.getElementById('upload-expiry').value;
    const required = document.getElementById('upload-required').checked;

    // Upload each file
    for (const file of window.pendingFiles) {
      try {
        // First, upload file to storage (you'll need to implement this endpoint)
        const formData = new FormData();
        formData.append('file', file);
        
        // For now, create the document record
        const docData = {
          production_id: null,
          project_id: currentProjectId,
          category: mapCategoryToApi(category || autoDetectCategory(file.name)),
          folder: category || autoDetectCategory(file.name),
          title: file.name.replace(/\.[^/.]+$/, ''),
          file_path: `/uploads/documents/${file.name}`, // Placeholder
          file_type: file.type || 'application/octet-stream',
          file_size: file.size,
          uploaded_by: getCurrentUserEmail(),
          uploaded_by_id: getCurrentUserId(),
          expiry_date: expiry || null,
          required_for_readiness: required
        };

        const response = await fetch(API_BASE + '/', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(docData)
        });

        if (!response.ok) throw new Error('Upload failed');
        
      } catch (error) {
        console.error('Upload error:', error);
        showNotification(`Failed to upload ${file.name}`, 'error');
      }
    }

    closeUploadModal();
    loadDocuments();
    loadStats();
    showNotification(`${window.pendingFiles.length} document(s) uploaded successfully`, 'success');
  }

  // ── Helpers ───────────────────────────────────────────────────────
  function mapCategoryToApi(category) {
    const map = {
      'insurance': 'INSURANCE',
      'permits': 'PERMIT',
      'contracts': 'CONTRACT',
      'development': 'CUSTOM',
      'pre-production': 'TECHNICAL_SPEC',
      'production': 'SAFETY_DOCUMENT',
      'post-production': 'CUSTOM',
      'delivery': 'CUSTOM',
      'client-management': 'CONTRACT'
    };
    return map[category] || 'CUSTOM';
  }

  /**
   * Auto-detect document folder based on filename.
   * Matches The_Map_Pro folder structure:
   * 01_Development, 02_Pre_Production, 03_Production, 
   * 04_Post_Production, 05_Delivery, 06_Client_Management
   */
  function autoDetectCategory(filename) {
    const lower = filename.toLowerCase().replace(/[_-]/g, ' ');
    
    // ═══════════════════════════════════════════════════════════════
    // 01_DEVELOPMENT - Creative & planning docs
    // ═══════════════════════════════════════════════════════════════
    if (lower.includes('creative') || lower.includes('brief') || 
        lower.includes('treatment') || lower.includes('pitch') ||
        lower.includes('feasibility') || lower.includes('assessment') ||
        lower.includes('decision') || lower.includes('matrix')) {
      return 'development';
    }
    
    // ═══════════════════════════════════════════════════════════════
    // 02_PRE_PRODUCTION - Planning, permits, crew, locations
    // ═══════════════════════════════════════════════════════════════
    // Insurance & COI
    if (lower.includes('insurance') || lower.includes('coi')) {
      return 'insurance';
    }
    // Permits
    if (lower.includes('permit')) {
      return 'permits';
    }
    // Contracts & legal
    if (lower.includes('contract') || lower.includes('deal') || 
        lower.includes('release') || lower.includes('memo') ||
        lower.includes('agreement')) {
      return 'contracts';
    }
    // Budget & scheduling
    if (lower.includes('budget') || lower.includes('cost') || 
        lower.includes('schedule')) {
      return 'pre-production';
    }
    // Location docs
    if (lower.includes('location') || lower.includes('scout')) {
      return 'pre-production';
    }
    // Crew & talent
    if (lower.includes('crew') || lower.includes('talent') || 
        lower.includes('appearance')) {
      return 'pre-production';
    }
    // Equipment
    if (lower.includes('equipment') || lower.includes('manifest')) {
      return 'pre-production';
    }
    // Tech specs
    if (lower.includes('tech') || lower.includes('spec') || 
        lower.includes('checklist')) {
      return 'pre-production';
    }
    
    // ═══════════════════════════════════════════════════════════════
    // 03_PRODUCTION - Daily operations, safety, logistics
    // ═══════════════════════════════════════════════════════════════
    if (lower.includes('callsheet') || lower.includes('call sheet') || 
        lower.includes('daily') || lower.includes('report') ||
        lower.includes('production report')) {
      return 'production';
    }
    if (lower.includes('safety') || lower.includes('risk') || 
        lower.includes('legal') || lower.includes('briefing')) {
      return 'production';
    }
    if (lower.includes('catering') || lower.includes('walkie') || 
        lower.includes('weather') || lower.includes('channel')) {
      return 'production';
    }
    
    // ═══════════════════════════════════════════════════════════════
    // 04_POST_PRODUCTION - Editing, color, sound, delivery prep
    // ═══════════════════════════════════════════════════════════════
    if (lower.includes('audio') || lower.includes('color') || 
        lower.includes('subtitle') || lower.includes('transcript') ||
        lower.includes('post') || lower.includes('revision') || 
        lower.includes('asset') || lower.includes('tracker') ||
        lower.includes('dit') || lower.includes('handoff') ||
        lower.includes('approval') || lower.includes('workflow') ||
        lower.includes('pack')) {
      return 'post-production';
    }
    
    // ═══════════════════════════════════════════════════════════════
    // 05_DELIVERY - Final delivery, archive, wrap
    // ═══════════════════════════════════════════════════════════════
    if (lower.includes('delivery') || lower.includes('archive') || 
        lower.includes('naming') || lower.includes('guide') ||
        lower.includes('wrap') || lower.includes('report') ||
        lower.includes('testimonial')) {
      return 'delivery';
    }
    
    // ═══════════════════════════════════════════════════════════════
    // 06_CLIENT_MANAGEMENT - Invoices, change orders, SOW
    // ═══════════════════════════════════════════════════════════════
    if (lower.includes('invoice') || lower.includes('change order') || 
        lower.includes('scope') || lower.includes('sow') ||
        lower.includes('communication') || lower.includes('script') ||
        lower.includes('negotiation') || lower.includes('tips')) {
      return 'client-management';
    }
    
    // Default to pre-production if unclear
    return 'pre-production';
  }

  function getFileExtension(filename) {
    return filename.split('.').pop().toLowerCase();
  }

  function formatFileSize(bytes) {
    if (!bytes || bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
  }

  function formatCategory(category) {
    const map = {
      // Main folders matching The_Map_Pro structure
      'development': '01_Development',
      'pre-production': '02_Pre_Production',
      'production': '03_Production',
      'post-production': '04_Post_Production',
      'delivery': '05_Delivery',
      'client-management': '06_Client_Management',
      // Sub-categories
      'insurance': 'Insurance',
      'permits': 'Permits',
      'contracts': 'Contracts'
    };
    return map[category] || category;
  }

  function formatDate(isoString) {
    const date = new Date(isoString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  }

  function formatDateShort(isoString) {
    const date = new Date(isoString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  }

  function daysUntilExpiry(expiryDate) {
    const expiry = new Date(expiryDate);
    const now = new Date();
    const diff = expiry - now;
    return Math.floor(diff / (1000 * 60 * 60 * 24));
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      padding: 12px 20px;
      background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#6366f1'};
      color: white;
      border-radius: 8px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.15);
      z-index: 9999;
      font-size: 14px;
      animation: slideIn 0.3s ease;
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
      notification.style.animation = 'slideOut 0.3s ease';
      setTimeout(() => notification.remove(), 300);
    }, 3000);
  }

  function getCurrentUserEmail() {
    // Get from global user context or default
    return window.currentUser?.email || 'user@cyberronin.com';
  }

  function getCurrentUserId() {
    return window.currentUser?.id || null;
  }

  // ── Global Functions (for inline onclick handlers) ────────────────
  window.previewDoc = function(docId) {
    const doc = documents.find(d => d.id === docId);
    if (doc) {
      // Open preview modal or new tab
      console.log('Preview document:', doc);
      alert(`Preview: ${doc.title}\n\nThis would open a preview of the document.`);
    }
  };

  window.downloadDoc = function(docId) {
    const doc = documents.find(d => d.id === docId);
    if (doc) {
      console.log('Download document:', doc);
      showNotification(`Downloading: ${doc.filename}`, 'success');
    }
  };

  // ── Initialize ────────────────────────────────────────────────────
  init();

})();
