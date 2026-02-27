/**
 * Document Templates Gallery & AI Converter
 * 
 * Features:
 * - Template gallery with filtering
 * - AI document upload and conversion
 * - Step-by-step conversion wizard
 */

(function() {
  'use strict';

  // State
  let templates = [];
  let currentFolder = 'all';
  let currentStep = 1;
  let uploadedFile = null;
  let analysisResult = null;

  // Initialize
  document.addEventListener('DOMContentLoaded', init);

  function init() {
    loadTemplates();
    setupEventListeners();
  }

  // Load Templates
  async function loadTemplates() {
    try {
      const response = await fetch('/api/v1/document-generator/templates');
      const data = await response.json();
      templates = data.templates;
      renderTemplates();
    } catch (error) {
      console.error('Failed to load templates:', error);
      showError('Failed to load templates');
    }
  }

  function renderTemplates() {
    const grid = document.getElementById('templatesGrid');
    
    const filtered = currentFolder === 'all' 
      ? templates 
      : templates.filter(t => t.folder === currentFolder);
    
    if (filtered.length === 0) {
      grid.innerHTML = `
        <div class="empty-state">
          <p>No templates found for this category</p>
        </div>
      `;
      return;
    }

    grid.innerHTML = filtered.map(template => `
      <div class="template-card" data-template-id="${template.id}">
        <div class="template-icon">${template.icon}</div>
        <div class="template-folder">${formatFolder(template.folder)}</div>
        <div class="template-name">${escapeHtml(template.name)}</div>
        <div class="template-desc">${escapeHtml(template.description)}</div>
        <div class="template-actions">
          <a href="/ui/document-templates/${template.id}/form" class="btn btn-sm btn-primary">Create</a>
          <button class="btn btn-sm btn-secondary" onclick="previewTemplate('${template.id}')">Preview</button>
        </div>
      </div>
    `).join('');
  }

  // Event Listeners
  function setupEventListeners() {
    // Filter tabs
    document.querySelectorAll('.filter-tab').forEach(tab => {
      tab.addEventListener('click', () => {
        document.querySelectorAll('.filter-tab').forEach(t => t.classList.remove('active'));
        tab.classList.add('active');
        currentFolder = tab.dataset.folder;
        renderTemplates();
      });
    });

    // Search
    const searchInput = document.getElementById('templateSearch');
    searchInput?.addEventListener('input', (e) => {
      const query = e.target.value.toLowerCase();
      const cards = document.querySelectorAll('.template-card');
      
      cards.forEach(card => {
        const name = card.querySelector('.template-name').textContent.toLowerCase();
        const desc = card.querySelector('.template-desc').textContent.toLowerCase();
        const match = name.includes(query) || desc.includes(query);
        card.style.display = match ? 'block' : 'none';
      });
    });

    // AI Convert Modal
    document.getElementById('aiConvertBtn')?.addEventListener('click', openAiModal);
    document.getElementById('closeAiModal')?.addEventListener('click', closeAiModal);
    document.getElementById('cancelConvertBtn')?.addEventListener('click', closeAiModal);
    
    // Upload zone
    const uploadZone = document.getElementById('aiUploadZone');
    const fileInput = document.getElementById('aiFileInput');
    
    uploadZone?.addEventListener('click', () => fileInput?.click());
    uploadZone?.addEventListener('dragover', (e) => {
      e.preventDefault();
      uploadZone.classList.add('dragover');
    });
    uploadZone?.addEventListener('dragleave', () => {
      uploadZone.classList.remove('dragover');
    });
    uploadZone?.addEventListener('drop', (e) => {
      e.preventDefault();
      uploadZone.classList.remove('dragover');
      const files = e.dataTransfer.files;
      if (files.length > 0) handleFileUpload(files[0]);
    });
    
    fileInput?.addEventListener('change', (e) => {
      if (e.target.files.length > 0) handleFileUpload(e.target.files[0]);
    });

    // Next step button
    document.getElementById('nextStepBtn')?.addEventListener('click', nextStep);
  }

  // AI Convert Modal Functions
  function openAiModal() {
    document.getElementById('aiConvertModal').style.display = 'flex';
    resetConvertWizard();
  }

  function closeAiModal() {
    document.getElementById('aiConvertModal').style.display = 'none';
  }

  function resetConvertWizard() {
    currentStep = 1;
    uploadedFile = null;
    analysisResult = null;
    updateStepIndicator();
    showStep(1);
  }

  function updateStepIndicator() {
    document.querySelectorAll('.step').forEach((step, index) => {
      step.classList.remove('active', 'completed');
      if (index + 1 < currentStep) {
        step.classList.add('completed');
      } else if (index + 1 === currentStep) {
        step.classList.add('active');
      }
    });
  }

  function showStep(stepNum) {
    document.querySelectorAll('.convert-step-content').forEach((el, index) => {
      el.style.display = index + 1 === stepNum ? 'block' : 'none';
    });
    
    const nextBtn = document.getElementById('nextStepBtn');
    nextBtn.style.display = stepNum === 3 ? 'inline-flex' : 'none';
  }

  // File Upload & Analysis
  async function handleFileUpload(file) {
    uploadedFile = file;
    currentStep = 2;
    updateStepIndicator();
    showStep(2);
    
    // Animate progress
    const progressBar = document.getElementById('analysisProgress');
    const statusText = document.getElementById('analysisStatus');
    
    const steps = [
      { progress: 20, text: 'Extracting text...' },
      { progress: 50, text: 'Analyzing content...' },
      { progress: 80, text: 'Matching templates...' },
      { progress: 100, text: 'Complete!' }
    ];
    
    // Simulate progress (replace with real progress in production)
    for (const step of steps) {
      await new Promise(r => setTimeout(r, 600));
      progressBar.style.width = step.progress + '%';
      statusText.textContent = step.text;
    }
    
    // Actually call API
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const response = await fetch('/api/v1/document-generator/analyze', {
        method: 'POST',
        body: formData
      });
      
      if (!response.ok) throw new Error('Analysis failed');
      
      analysisResult = await response.json();
      
      // Move to review step
      setTimeout(() => {
        currentStep = 3;
        updateStepIndicator();
        showStep(3);
        populateAnalysisResults();
      }, 500);
      
    } catch (error) {
      console.error('Analysis error:', error);
      statusText.textContent = 'Analysis failed. Please try again.';
      statusText.style.color = 'var(--red)';
    }
  }

  function populateAnalysisResults() {
    if (!analysisResult) return;
    
    // Detected type
    document.getElementById('detectedType').textContent = 
      analysisResult.detected_type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    
    // Confidence
    const confidence = Math.round(analysisResult.confidence * 100);
    document.getElementById('confidenceScore').textContent = `${confidence}% confidence`;
    
    // Suggested template dropdown
    const select = document.getElementById('suggestedTemplate');
    select.innerHTML = templates.map(t => `
      <option value="${t.id}" ${t.id === analysisResult.suggested_template ? 'selected' : ''}>
        ${t.icon} ${t.name}
      </option>
    `).join('');
    
    // Extracted fields
    const fieldsList = document.querySelector('.fields-list');
    const fields = analysisResult.extracted_fields || {};
    
    if (Object.keys(fields).length === 0) {
      fieldsList.innerHTML = '<p class="text-muted">No fields automatically extracted</p>';
    } else {
      fieldsList.innerHTML = Object.entries(fields).map(([key, value]) => `
        <div class="field-item">
          <span class="field-name">${key.replace(/_/g, ' ')}</span>
          <span class="field-value">${value}</span>
        </div>
      `).join('');
    }
    
    // Formatting issues
    const issuesDiv = document.getElementById('formattingIssues');
    if (analysisResult.formatting_issues?.length > 0) {
      issuesDiv.style.display = 'block';
      issuesDiv.querySelector('.issues-list').innerHTML = 
        analysisResult.formatting_issues.map(i => `<li>${i}</li>`).join('');
    }
  }

  function nextStep() {
    if (currentStep === 3) {
      // Submit conversion
      currentStep = 4;
      updateStepIndicator();
      showStep(4);
      
      // Store selected template for edit button
      const selectedTemplate = document.getElementById('suggestedTemplate').value;
      document.getElementById('editConvertedBtn').onclick = () => {
        window.location.href = `/ui/document-templates/${selectedTemplate}/form?convert=true`;
      };
    }
  }

  // Helpers
  function formatFolder(folder) {
    const map = {
      'development': '01_Development',
      'pre-production': '02_Pre_Production',
      'production': '03_Production',
      'post-production': '04_Post_Production',
      'delivery': '05_Delivery',
      'client-management': '06_Client_Management'
    };
    return map[folder] || folder;
  }

  function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  function showError(message) {
    const grid = document.getElementById('templatesGrid');
    grid.innerHTML = `
      <div class="empty-state">
        <p style="color: var(--red)">${message}</p>
        <button class="btn btn-secondary" onclick="location.reload()">Retry</button>
      </div>
    `;
  }

  // Global functions
  window.previewTemplate = function(templateId) {
    // Open preview modal or new tab
    console.log('Preview template:', templateId);
  };

})();
