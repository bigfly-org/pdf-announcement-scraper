/**
 * Main application logic for the PDF announcement query system.
 */

// State
let currentQueryResultId = null;
let isQuerying = false;
let allAnnouncements = [];  // Store all results for pagination
let currentPage = 1;
const pageSize = 50;  // Show 50 items per page

// Announcement type display mapping
const TYPE_LABELS = {
    refinancing: '再融资',
    reorganization: '重大资产重组',
    board_transfer: '转板',
    general: '一般公告',
    financial_report: '财务报告',
    other: '其他',
};

const TYPE_COLORS = {
    refinancing: 'primary',
    reorganization: 'danger',
    board_transfer: 'warning',
    general: 'info',
    financial_report: 'success',
    other: 'secondary',
};

// DOM Elements
const queryForm = document.getElementById('query-form');
const stockCodeInput = document.getElementById('stock-code');
const startDateInput = document.getElementById('start-date');
const endDateInput = document.getElementById('end-date');
const sourceTypeSelect = document.getElementById('source-type');
const queryBtn = document.getElementById('query-btn');
const loadingDiv = document.getElementById('loading');
const resultsSection = document.getElementById('results-section');
const resultsTable = document.getElementById('results-table');
const resultCount = document.getElementById('result-count');
const queryTimeSpan = document.getElementById('query-time');
const alertContainer = document.getElementById('alert-container');
const exportBtn = document.getElementById('export-btn');
const paginationContainer = document.getElementById('pagination-container');
const pageInfo = document.getElementById('page-info');
const prevPageBtn = document.getElementById('prev-page');
const nextPageBtn = document.getElementById('next-page');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Set default dates (last 6 months)
    const today = new Date();
    const sixMonthsAgo = new Date(today);
    sixMonthsAgo.setMonth(sixMonthsAgo.getMonth() - 6);

    endDateInput.value = formatDate(today);
    startDateInput.value = formatDate(sixMonthsAgo);

    // Load data sources dynamically
    loadDataSources();

    // Bind form submit
    queryForm.addEventListener('submit', handleQuerySubmit);

    // Bind export button
    exportBtn.addEventListener('click', handleExport);

    // Bind pagination buttons
    if (prevPageBtn) prevPageBtn.addEventListener('click', handlePrevPage);
    if (nextPageBtn) nextPageBtn.addEventListener('click', handleNextPage);
});

/**
 * Load available data sources and populate the selector.
 */
async function loadDataSources() {
    try {
        const data = await fetchSources();
        if (data.sources && data.sources.length > 0) {
            sourceTypeSelect.innerHTML = '';
            data.sources.forEach((src) => {
                if (src.enabled) {
                    const option = document.createElement('option');
                    option.value = src.id;
                    option.textContent = src.name;
                    sourceTypeSelect.appendChild(option);
                }
            });
        }
    } catch (e) {
        console.warn('Failed to load data sources, using defaults:', e);
    }
}

/**
 * Handle query form submission.
 * @param {Event} e - Submit event.
 */
async function handleQuerySubmit(e) {
    e.preventDefault();

    if (isQuerying) return;

    // Validate form
    const errors = validateForm();
    if (errors.length > 0) {
        showError(errors.join('；'));
        return;
    }

    // Parse stock codes
    const stockCodes = parseStockCodes(stockCodeInput.value);

    const params = {
        stock_codes: stockCodes,
        start_date: startDateInput.value,
        end_date: endDateInput.value,
        source_type: sourceTypeSelect.value,
    };

    // Show loading state
    setLoading(true);
    clearAlerts();
    resultsSection.classList.add('d-none');

    try {
        const result = await queryAnnouncements(params);

        // Save query result ID for export
        currentQueryResultId = result.query_result_id || null;

        // Handle different statuses
        if (result.status === 'error') {
            showError(result.error_message || '查询失败');
            return;
        }

        if (result.status === 'partial_success') {
            showWarning(result.error_message || '部分查询失败');
        }

        if (result.status === 'no_data') {
            showInfo('未找到符合条件的公告');
        }

        // Store all results and reset to page 1
        allAnnouncements = result.announcements || [];
        currentPage = 1;
        
        // Render first page
        renderResults();
        resultCount.textContent = result.total_count;
        queryTimeSpan.textContent = `耗时 ${result.query_time_ms}ms`;
        
        // Update pagination
        updatePagination();

        // Show export button if there are results
        if (result.total_count > 0 && currentQueryResultId) {
            exportBtn.classList.remove('d-none');
        } else {
            exportBtn.classList.add('d-none');
        }

        resultsSection.classList.remove('d-none');
    } catch (err) {
        // Differentiate error types for user-friendly messages
        if (err.message && err.message.includes('Failed to fetch')) {
            showError('网络连接失败，请检查网络或服务器是否启动');
        } else if (err.status === 400) {
            showError('请求参数错误: ' + (err.message || '请检查输入'));
        } else if (err.status === 503) {
            showError('数据源暂时不可用，请稍后重试');
        } else if (err.status === 502) {
            showError('数据源返回格式异常，请稍后重试');
        } else if (err.message && err.message.includes('timeout')) {
            showError('请求超时，请缩小查询范围后重试');
        } else {
            showError(err.message || '请求失败，请稍后重试');
        }
    } finally {
        setLoading(false);
    }
}

/**
 * Render announcement results into the table (current page only).
 */
function renderResults() {
    resultsTable.innerHTML = '';

    if (!allAnnouncements || allAnnouncements.length === 0) {
        resultsTable.innerHTML =
            '<tr><td colspan="7" class="text-center text-muted py-4">暂无数据</td></tr>';
        paginationContainer.classList.add('d-none');
        return;
    }

    // Calculate pagination bounds
    const startIdx = (currentPage - 1) * pageSize;
    const endIdx = Math.min(startIdx + pageSize, allAnnouncements.length);
    const pageAnnouncements = allAnnouncements.slice(startIdx, endIdx);

    pageAnnouncements.forEach((ann, idx) => {
        const globalIdx = startIdx + idx + 1;  // Global index across all pages
        const typeLabel = TYPE_LABELS[ann.announcement_type] || ann.announcement_type;
        const typeColor = TYPE_COLORS[ann.announcement_type] || 'secondary';

        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${globalIdx}</td>
            <td title="${escapeHtml(ann.title)}">${escapeHtml(truncate(ann.title, 50))}</td>
            <td><code>${ann.stock_code}</code></td>
            <td>${escapeHtml(ann.stock_name || '-')}</td>
            <td>${ann.publish_date}</td>
            <td><span class="badge bg-${typeColor} badge-type">${typeLabel}</span></td>
            <td><a href="${ann.pdf_url}" target="_blank" class="btn btn-outline-primary btn-sm">📄 查看PDF</a></td>
        `;
        resultsTable.appendChild(tr);
    });
}

/**
 * Handle export button click.
 */
async function handleExport() {
    if (!currentQueryResultId) {
        showError('没有可导出的查询结果');
        return;
    }

    try {
        exportBtn.disabled = true;
        exportBtn.textContent = '导出中...';

        const blob = await exportAnnouncements({
            query_result_id: currentQueryResultId,
            format: 'csv',
        });

        // Trigger browser download
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `公告查询结果_${new Date().toISOString().slice(0, 10)}.csv`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    } catch (err) {
        showError(err.message || '导出失败');
    } finally {
        exportBtn.disabled = false;
        exportBtn.textContent = '📥 导出CSV';
    }
}

/**
 * Validate the query form inputs.
 * @returns {string[]} Array of error messages (empty if valid).
 */
function validateForm() {
    const errors = [];
    const raw = stockCodeInput.value.trim();

    if (!raw) {
        errors.push('请输入股票代码');
        stockCodeInput.classList.add('is-invalid');
    } else {
        const codes = parseStockCodes(raw);
        const invalid = codes.filter((c) => !/^\d{6}$/.test(c));
        if (invalid.length > 0) {
            errors.push(`无效的股票代码: ${invalid.join(', ')}（必须为6位数字）`);
            stockCodeInput.classList.add('is-invalid');
        } else if (codes.length > 10) {
            errors.push('最多支持10个股票代码');
            stockCodeInput.classList.add('is-invalid');
        } else {
            stockCodeInput.classList.remove('is-invalid');
        }
    }

    if (!startDateInput.value) {
        errors.push('请选择开始日期');
        startDateInput.classList.add('is-invalid');
    } else {
        startDateInput.classList.remove('is-invalid');
    }

    if (!endDateInput.value) {
        errors.push('请选择结束日期');
        endDateInput.classList.add('is-invalid');
    } else {
        endDateInput.classList.remove('is-invalid');
    }

    if (startDateInput.value && endDateInput.value) {
        if (startDateInput.value > endDateInput.value) {
            errors.push('开始日期不能晚于结束日期');
        }
    }

    return errors;
}

/**
 * Parse stock codes from user input (comma-separated).
 * @param {string} input - Raw user input.
 * @returns {string[]} Array of trimmed stock codes.
 */
function parseStockCodes(input) {
    return input
        .split(/[,，\s]+/)
        .map((s) => s.trim())
        .filter((s) => s.length > 0);
}

// --- UI Helper Functions ---

function setLoading(loading) {
    isQuerying = loading;
    queryBtn.disabled = loading;
    queryBtn.textContent = loading ? '查询中...' : '查询';
    loadingDiv.classList.toggle('d-none', !loading);
}

function showError(message) {
    showAlert(message, 'danger');
}

function showWarning(message) {
    showAlert(message, 'warning');
}

function showInfo(message) {
    showAlert(message, 'info');
}

function showAlert(message, type) {
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show`;
    alert.innerHTML = `
        ${escapeHtml(message)}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    alertContainer.appendChild(alert);
}

function clearAlerts() {
    alertContainer.innerHTML = '';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function truncate(str, maxLen) {
    if (!str) return '';
    return str.length > maxLen ? str.substring(0, maxLen) + '...' : str;
}

function formatDate(date) {
    return date.toISOString().split('T')[0];
}

/**
 * Update pagination controls visibility and state.
 */
function updatePagination() {
    if (!allAnnouncements || allAnnouncements.length === 0) {
        paginationContainer.classList.add('d-none');
        return;
    }

    const totalPages = Math.ceil(allAnnouncements.length / pageSize);
    
    if (totalPages <= 1) {
        paginationContainer.classList.add('d-none');
        return;
    }

    paginationContainer.classList.remove('d-none');
    pageInfo.textContent = `第 ${currentPage} / ${totalPages} 页`;
    
    // Disable/enable buttons
    prevPageBtn.disabled = currentPage === 1;
    nextPageBtn.disabled = currentPage === totalPages;
}

/**
 * Handle previous page button click.
 */
function handlePrevPage() {
    if (currentPage > 1) {
        currentPage--;
        renderResults();
        updatePagination();
        // Scroll to top of results
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}

/**
 * Handle next page button click.
 */
function handleNextPage() {
    const totalPages = Math.ceil(allAnnouncements.length / pageSize);
    if (currentPage < totalPages) {
        currentPage++;
        renderResults();
        updatePagination();
        resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}
