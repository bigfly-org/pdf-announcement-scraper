/**
 * API module - Encapsulates all backend API calls.
 */

const API_BASE_URL = window.location.origin;

/**
 * Query announcements from the backend API.
 * @param {Object} params - Query parameters.
 * @param {string[]} params.stock_codes - Array of 6-digit stock codes.
 * @param {string} params.start_date - Start date YYYY-MM-DD.
 * @param {string} params.end_date - End date YYYY-MM-DD.
 * @param {string} params.source_type - Data source type.
 * @returns {Promise<Object>} QueryResult object.
 */
async function queryAnnouncements(params) {
    const response = await fetch(`${API_BASE_URL}/api/v1/announcements/query`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params),
    });

    if (!response.ok) {
        const errorData = await response.json().catch(() => null);
        const detail = errorData?.detail;
        if (typeof detail === 'object' && detail !== null) {
            throw new Error(detail.detail || detail.message || `HTTP ${response.status}`);
        }
        throw new Error(detail || `HTTP ${response.status}: 请求失败`);
    }

    return response.json();
}

/**
 * Export query results as a file download.
 * @param {Object} params - Export parameters.
 * @param {string} params.query_result_id - ID of the cached query result.
 * @param {string} params.format - Export format (csv, excel, json).
 * @param {string} [params.filename] - Optional custom filename.
 * @returns {Promise<Blob>} File blob for download.
 */
async function exportAnnouncements(params) {
    const response = await fetch(`${API_BASE_URL}/api/v1/announcements/export`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(params),
    });

    if (!response.ok) {
        const errorData = await response.json().catch(() => null);
        const detail = errorData?.detail;
        if (typeof detail === 'object' && detail !== null) {
            throw new Error(detail.detail || detail.message || `HTTP ${response.status}`);
        }
        throw new Error(detail || `导出失败: HTTP ${response.status}`);
    }

    return response.blob();
}

/**
 * Fetch available data sources.
 * @returns {Promise<Object>} Object with sources array.
 */
async function fetchSources() {
    const response = await fetch(`${API_BASE_URL}/api/v1/sources`);
    if (!response.ok) {
        throw new Error(`获取数据源列表失败: HTTP ${response.status}`);
    }
    return response.json();
}
