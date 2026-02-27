/**
 * Dynamic Document Form Renderer
 * 
 * Features:
 * - Renders forms from JSON Schema
 * - Real-time validation
 * - Live preview updates
 * - Auto-save drafts
 */

(function() {
  'use strict';

  // State
  let schema = null;
  let formData = {};
  let sections = [];
  let autoSaveInterval = null;

  // Initialize
  document.addEventListener('DOMContentLoaded', init);

  async function init() {
    await loadSchema();
    setupEventListeners();
    startAutoSave();
    loadDraft();
    updatePreview();
  }

  // Load Form Schema
  async function loadSchema() {
    try {
      const response = await fetch(`/api/v1/document-generator/templates/${window.TEMPLATE_ID}/schema`);
      const data = await response.json();
      schema = data.schema;
      
      // Parse schema into sections
      parseSchema();
      renderForm();
      renderSidebar();
      
    } catch (error) {
      console.error('Failed to load schema:', error);
      document.getElementById('formContent').innerHTML = `
        <div class="error-state">
          <p>Failed to load form. Please try again.</p>
          <button class="btn btn-secondary" onclick="location.reload()">Retry</button>
        </div>
      `;
    }
  }

  function parseSchema() {
    // Group fields by section based on schema structure
    const properties = schema.properties || {};
    const required = schema.required || [];
    
    sections = [{
      id: 'main',
      title: 'Document Details',
      icon: '📝',
      fields: Object.entries(properties).map(([key, field]) => ({
        key,
        ...field,
        required: required.includes(key)
      }))
    }];
  }

  // Render Form
  function renderForm() {
    const container = document.getElementById('formContent');
    
    container.innerHTML = sections.map(section => `
      <div class="form-section" id="section-${section.id}">
        <h3 class="form-section-title">
          <span>${section.icon}</span>
          ${escapeHtml(section.title)}
        </h3>
        ${section.fields.map(field => renderField(field)).join('')}
      </div>
    `).join('');
    
    // Bind field events
    bindFieldEvents();
  }

  function renderField(field) {
    const value = formData[field.key] || '';
    const requiredAttr = field.required ? 'required' : '';
    const requiredLabel = field.required ? '<span class="required">*</span>' : '';
    
    // Handle different field types
    switch (field.type) {
      case 'string':
        if (field.format === 'date') {
          return renderDateField(field, value, requiredAttr, requiredLabel);
        } else if (field.format === 'date-time') {
          return renderDateTimeField(field, value, requiredAttr, requiredLabel);
        } else if (field.enum) {
          return renderSelectField(field, value, requiredAttr, requiredLabel);
        } else if (field.maxLength && field.maxLength > 200) {
          return renderTextareaField(field, value, requiredAttr, requiredLabel);
        } else {
          return renderTextField(field, value, requiredAttr, requiredLabel);
        }
        
      case 'number':
      case 'integer':
        return renderNumberField(field, value, requiredAttr, requiredLabel);
        
      case 'boolean':
        return renderCheckboxField(field, value, requiredAttr, requiredLabel);
        
      case 'array':
        return renderArrayField(field, value, requiredAttr, requiredLabel);
        
      case 'object':
        return renderObjectField(field, value, requiredAttr, requiredLabel);
        
      default:
        return renderTextField(field, value, requiredAttr, requiredLabel);
    }
  }

  function renderTextField(field, value, requiredAttr, requiredLabel) {
    return `
      <div class="form-group" data-field="${field.key}">
        <label class="form-label">
          ${escapeHtml(field.title || field.key)}${requiredLabel}
        </label>
        <input 
          type="text" 
          class="form-input" 
          name="${field.key}" 
          value="${escapeHtml(value)}"
          placeholder="${escapeHtml(field.description || '')}"
          ${requiredAttr}
        >
        ${field.description ? `<span class="form-hint">${escapeHtml(field.description)}</span>` : ''}
      </div>
    `;
  }

  function renderTextareaField(field, value, requiredAttr, requiredLabel) {
    return `
      <div class="form-group" data-field="${field.key}">
        <label class="form-label">
          ${escapeHtml(field.title || field.key)}${requiredLabel}
        </label>
        <textarea 
          class="form-textarea" 
          name="${field.key}" 
          placeholder="${escapeHtml(field.description || '')}"
          ${requiredAttr}
        >${escapeHtml(value)}</textarea>
        ${field.description ? `<span class="form-hint">${escapeHtml(field.description)}</span>` : ''}
      </div>
    `;
  }

  function renderDateField(field, value, requiredAttr, requiredLabel) {
    return `
      <div class="form-group" data-field="${field.key}">
        <label class="form-label">
          ${escapeHtml(field.title || field.key)}${requiredLabel}
        </label>
        <input 
          type="date" 
          class="form-input" 
          name="${field.key}" 
          value="${value}"
          ${requiredAttr}
        >
      </div>
    `;
  }

  function renderDateTimeField(field, value, requiredAttr, requiredLabel) {
    return `
      <div class="form-group" data-field="${field.key}">
        <label class="form-label">
          ${escapeHtml(field.title || field.key)}${requiredLabel}
        </label>
        <input 
          type="datetime-local" 
          class="form-input" 
          name="${field.key}" 
          value="${value}"
          ${requiredAttr}
        >
      </div>
    `;
  }

  function renderSelectField(field, value, requiredAttr, requiredLabel) {
    const options = field.enum.map(opt => `
      <option value="${escapeHtml(opt)}" ${opt === value ? 'selected' : ''}>
        ${escapeHtml(opt)}
      </option>
    `).join('');
    
    return `
      <div class="form-group" data-field="${field.key}">
        <label class="form-label">
          ${escapeHtml(field.title || field.key)}${requiredLabel}
        </label>
        <select class="form-select" name="${field.key}" ${requiredAttr}>
          <option value="">Select...</option>
          ${options}
        </select>
      </div>
    `;
  }

  function renderNumberField(field, value, requiredAttr, requiredLabel) {
    return `
      <div class="form-group" data-field="${field.key}">
        <label class="form-label">
          ${escapeHtml(field.title || field.key)}${requiredLabel}
        </label>
        <input 
          type="number" 
          class="form-input" 
          name="${field.key}" 
          value="${value}"
          ${field.minimum !== undefined ? `min="${field.minimum}"` : ''}
          ${field.maximum !== undefined ? `max="${field.maximum}"` : ''}
          ${requiredAttr}
        >
      </div>
    `;
  }

  function renderCheckboxField(field, value, requiredAttr, requiredLabel) {
    return `
      <div class="form-group" data-field="${field.key}">
        <label class="form-check">
          <input 
            type="checkbox" 
            class="form-check-input" 
            name="${field.key}" 
            ${value ? 'checked' : ''}
          >
          <span class="form-check-label">
            ${escapeHtml(field.title || field.key)}${requiredLabel}
          </span>
        </label>
      </div>
    `;
  }

  function renderArrayField(field, value, requiredAttr, requiredLabel) {
    const items = value || [];
    const itemsHtml = items.map((item, idx) => `
      <div class="array-item">
        <input 
          type="text" 
          class="form-input" 
          value="${escapeHtml(item)}"
          data-array="${field.key}"
          data-index="${idx}"
        >
        <button type="button" class="btn btn-sm btn-danger" onclick="removeArrayItem('${field.key}', ${idx})">×</button>
      </div>
    `).join('');
    
    return `
      <div class="form-group" data-field="${field.key}">
        <label class="form-label">
          ${escapeHtml(field.title || field.key)}${requiredLabel}
        </label>
        <div class="array-field" id="array-${field.key}">
          ${itemsHtml}
        </div>
        <button type="button" class="btn-add-item" onclick="addArrayItem('${field.key}')">
          <span>+</span> Add Item
        </button>
      </div>
    `;
  }

  function renderObjectField(field, value, requiredAttr, requiredLabel) {
    // For nested objects, render as a subsection
    const subFields = Object.entries(field.properties || {}).map(([subKey, subField]) => {
      const fullKey = `${field.key}.${subKey}`;
      const subValue = (value || {})[subKey] || '';
      return renderField({ ...subField, key: fullKey, title: subField.title || subKey });
    }).join('');
    
    return `
      <div class="form-group object-field" data-field="${field.key}">
        <label class="form-label">${escapeHtml(field.title || field.key)}${requiredLabel}</label>
        <div class="object-fields">
          ${subFields}
        </div>
      </div>
    `;
  }

  // Sidebar Navigation
  function renderSidebar() {
    const sidebar = document.getElementById('formSections');
    
    sidebar.innerHTML = sections.map((section, idx) => `
      <div class="section-nav-item ${idx === 0 ? 'active' : ''}" data-section="${section.id}">
        <span>${section.icon}</span>
        <span>${escapeHtml(section.title)}</span>
        <span class="section-status" id="status-${section.id}"></span>
      </div>
    `).join('');
    
    // Bind click events
    sidebar.querySelectorAll('.section-nav-item').forEach(item => {
      item.addEventListener('click', () => {
        sidebar.querySelectorAll('.section-nav-item').forEach(i => i.classList.remove('active'));
        item.classList.add('active');
        
        const sectionId = item.dataset.section;
        const sectionEl = document.getElementById(`section-${sectionId}`);
        sectionEl?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });
  }

  // Event Listeners
  function setupEventListeners() {
    // Form field changes
    bindFieldEvents();
    
    // Save draft
    document.getElementById('saveDraftBtn')?.addEventListener('click', saveDraft);
    
    // Generate
    document.getElementById('generateBtn')?.addEventListener('click', openGenerateModal);
    document.getElementById('closeGenerateModal')?.addEventListener('click', closeGenerateModal);
    document.getElementById('cancelGenerateBtn')?.addEventListener('click', closeGenerateModal);
    document.getElementById('confirmGenerateBtn')?.addEventListener('click', generateDocument);
    
    // Refresh preview
    document.getElementById('refreshPreviewBtn')?.addEventListener('click', updatePreview);
  }

  function bindFieldEvents() {
    // Text inputs
    document.querySelectorAll('.form-input, .form-textarea, .form-select').forEach(input => {
      input.addEventListener('change', handleFieldChange);
      input.addEventListener('blur', handleFieldChange);
    });
    
    // Checkboxes
    document.querySelectorAll('.form-check-input').forEach(input => {
      input.addEventListener('change', handleFieldChange);
    });
  }

  function handleFieldChange(e) {
    const field = e.target.name;
    let value = e.target.value;
    
    if (e.target.type === 'checkbox') {
      value = e.target.checked;
    } else if (e.target.type === 'number') {
      value = parseFloat(value) || 0;
    }
    
    formData[field] = value;
    
    // Debounce preview update
    debounce(updatePreview, 500)();
    updateCompletionStatus();
  }

  // Array Field Functions
  window.addArrayItem = function(fieldKey) {
    if (!formData[fieldKey]) formData[fieldKey] = [];
    formData[fieldKey].push('');
    renderForm();
    bindFieldEvents();
  };

  window.removeArrayItem = function(fieldKey, index) {
    if (formData[fieldKey]) {
      formData[fieldKey].splice(index, 1);
      renderForm();
      bindFieldEvents();
    }
  };

  // Preview
  async function updatePreview() {
    if (!schema) return;
    
    try {
      const response = await fetch('/api/v1/document-generator/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          template_id: window.TEMPLATE_ID,
          form_data: formData,
          project_id: window.PROJECT_ID
        })
      });
      
      if (!response.ok) throw new Error('Preview failed');
      
      const result = await response.json();
      
      // Fetch HTML content
      const htmlResponse = await fetch(result.html_url);
      const html = await htmlResponse.text();
      
      // Update iframe
      const iframe = document.getElementById('previewFrame');
      iframe.srcdoc = html;
      
      // Enable buttons
      document.getElementById('downloadPdfBtn').disabled = false;
      document.getElementById('sendForSignatureBtn').disabled = false;
      
    } catch (error) {
      console.error('Preview error:', error);
    }
  }

  // Auto-save
  function startAutoSave() {
    autoSaveInterval = setInterval(saveDraft, 30000); // Every 30 seconds
  }

  function saveDraft() {
    const draft = {
      template_id: window.TEMPLATE_ID,
      form_data: formData,
      saved_at: new Date().toISOString()
    };
    
    localStorage.setItem(`draft_${window.TEMPLATE_ID}`, JSON.stringify(draft));
    
    // Show toast
    showToast('Draft saved', 'success');
  }

  function loadDraft() {
    const draft = localStorage.getItem(`draft_${window.TEMPLATE_ID}`);
    if (draft) {
      const parsed = JSON.parse(draft);
      formData = parsed.form_data || {};
      renderForm();
      bindFieldEvents();
    }
  }

  // Generate Document
  function openGenerateModal() {
    document.getElementById('generateModal').style.display = 'flex';
  }

  function closeGenerateModal() {
    document.getElementById('generateModal').style.display = 'none';
  }

  async function generateDocument() {
    const btn = document.getElementById('confirmGenerateBtn');
    const format = document.querySelector('input[name="outputFormat"]:checked').value;
    
    btn.disabled = true;
    btn.querySelector('.btn-text').style.display = 'none';
    btn.querySelector('.btn-loading').style.display = 'inline';
    
    try {
      // Generate
      const response = await fetch('/api/v1/document-generator/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          template_id: window.TEMPLATE_ID,
          form_data: formData,
          project_id: window.PROJECT_ID
        })
      });
      
      if (!response.ok) throw new Error('Generation failed');
      
      const result = await response.json();
      
      // Clear draft
      localStorage.removeItem(`draft_${window.TEMPLATE_ID}`);
      
      // Redirect to document view
      window.location.href = `/ui/documents/${result.document_id}/preview`;
      
    } catch (error) {
      console.error('Generate error:', error);
      showToast('Failed to generate document', 'error');
      
      btn.disabled = false;
      btn.querySelector('.btn-text').style.display = 'inline';
      btn.querySelector('.btn-loading').style.display = 'none';
    }
  }

  // Completion Status
  function updateCompletionStatus() {
    const totalFields = sections.reduce((sum, s) => sum + s.fields.length, 0);
    const filledFields = Object.values(formData).filter(v => v && v !== '').length;
    const percent = Math.round((filledFields / totalFields) * 100);
    
    document.getElementById('completionText').textContent = `${percent}% complete`;
    document.getElementById('completionBar').style.width = `${percent}%`;
  }

  // Helpers
  function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
  }

  let debounceTimer;
  function debounce(fn, ms) {
    return function() {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(() => fn.apply(this, arguments), ms);
    };
  }

  function showToast(message, type) {
    // Simple toast notification
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    toast.style.cssText = `
      position: fixed;
      bottom: 20px;
      right: 20px;
      padding: 12px 20px;
      background: ${type === 'success' ? '#10b981' : '#ef4444'};
      color: white;
      border-radius: 8px;
      z-index: 9999;
      animation: slideIn 0.3s ease;
    `;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
  }

})();
