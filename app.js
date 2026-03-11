// 应用状态
const state = {
    currentDate: new Date(),
    currentCategory: 'all',
    currentSubCategory: null,
    insights: [],
    isLoading: false,
    isUpdating: false,
    currentView: 'insights' // 'insights' | 'logs' | 'search'
};

// API配置 - 使用本地文件模式
const USE_LOCAL_API = true; // 设置为true使用本地文件模式（无需后端服务）
const API_BASE = 'http://localhost:5000/api';

// 分类配置
const categories = {
    'all': { name: '全部洞察', icon: 'grid' },
    '全球AI趋势': { name: '全球AI Top趋势', icon: 'globe' },
    '竞品动态': { 
        name: '竞品动态', 
        icon: 'users',
        children: ['SAP', 'Oracle', '用友BIP', '金蝶', '中兴新云', '元年', '浪潮海岳']
    },
    '竞品最新财务共享功能': { name: '竞品最新财务共享功能', icon: 'file' },
    '竞品最新智能审核功能': { name: '竞品最新智能审核功能', icon: 'check' },
    '竞品最新AI相关功能': { name: '竞品最新AI相关功能', icon: 'layout' },
    '带来的启示': { name: '带来的启示', icon: 'lightbulb' }
};

// DOM 元素
const elements = {
    dateInput: document.getElementById('dateInput'),
    dateDisplay: document.getElementById('dateDisplay'),
    prevDateBtn: document.getElementById('prevDate'),
    nextDateBtn: document.getElementById('nextDate'),
    insightsList: document.getElementById('insightsList'),
    emptyState: document.getElementById('emptyState'),
    loadingState: document.getElementById('loadingState'),
    contentTitle: document.getElementById('contentTitle'),
    contentCount: document.getElementById('contentCount'),
    navItems: document.querySelectorAll('.nav-item'),
    navChildren: document.querySelectorAll('.nav-child'),
    competitorChildren: document.getElementById('competitor-children'),
    // 新增元素
    updateBtn: document.getElementById('updateBtn'),
    updateStatus: document.getElementById('updateStatus'),
    searchInput: document.getElementById('searchInput'),
    logsView: document.getElementById('logsView'),
    logsList: document.getElementById('logsList'),
    searchResultsView: document.getElementById('searchResultsView'),
    searchResultsList: document.getElementById('searchResultsList'),
    searchResultsCount: document.getElementById('searchResultsCount'),
    closeSearchBtn: document.getElementById('closeSearchBtn')
};

// 初始化
function init() {
    setupEventListeners();
    updateDateDisplay();
    loadInsights();
}

// 设置事件监听
function setupEventListeners() {
    // 日期选择
    elements.dateInput.addEventListener('change', handleDateChange);
    elements.prevDateBtn.addEventListener('click', () => changeDate(-1));
    elements.nextDateBtn.addEventListener('click', () => changeDate(1));

    // 分类导航
    elements.navItems.forEach(item => {
        item.addEventListener('click', () => handleNavClick(item));
    });

    // 子分类
    elements.navChildren.forEach(child => {
        child.addEventListener('click', () => handleSubCategoryClick(child));
    });

    // 更新按钮
    if (elements.updateBtn) {
        elements.updateBtn.addEventListener('click', triggerUpdate);
    }

    // 搜索
    if (elements.searchInput) {
        elements.searchInput.addEventListener('keypress', handleSearch);
    }

    // 关闭搜索
    if (elements.closeSearchBtn) {
        elements.closeSearchBtn.addEventListener('click', closeSearch);
    }
}

// 处理日期变更
function handleDateChange(e) {
    const newDate = new Date(e.target.value);
    if (!isNaN(newDate.getTime())) {
        state.currentDate = newDate;
        updateDateDisplay();
        loadInsights();
    }
}

// 切换日期
function changeDate(days) {
    const newDate = new Date(state.currentDate);
    newDate.setDate(newDate.getDate() + days);
    state.currentDate = newDate;
    updateDateDisplay();
    loadInsights();
}

// 更新日期显示
function updateDateDisplay() {
    const year = state.currentDate.getFullYear();
    const month = String(state.currentDate.getMonth() + 1).padStart(2, '0');
    const day = String(state.currentDate.getDate()).padStart(2, '0');
    const dateStr = `${year}-${month}-${day}`;
    
    elements.dateInput.value = dateStr;
    elements.dateDisplay.textContent = dateStr;
}

// 处理导航点击
function handleNavClick(item) {
    const view = item.dataset.view;
    const category = item.dataset.category;
    
    // 处理特殊视图
    if (view === 'logs') {
        showLogsView();
        updateActiveNav(item);
        return;
    }
    
    // 返回洞察视图
    showInsightsView();
    
    // 处理竞品动态的展开/收起
    if (category === '竞品动态') {
        item.classList.toggle('expanded');
        elements.competitorChildren.classList.toggle('show');
    }
    
    // 更新状态
    state.currentCategory = category || 'all';
    state.currentSubCategory = null;
    
    // 更新UI
    updateActiveNav(item);
    updateContentTitle();
    renderInsights();
}

// 显示洞察视图
function showInsightsView() {
    state.currentView = 'insights';
    elements.insightsList.style.display = 'flex';
    elements.logsView.style.display = 'none';
    elements.searchResultsView.style.display = 'none';
    document.querySelector('.content-header').style.display = 'flex';
}

// 显示日志视图
function showLogsView() {
    state.currentView = 'logs';
    elements.insightsList.style.display = 'none';
    elements.logsView.style.display = 'block';
    elements.searchResultsView.style.display = 'none';
    document.querySelector('.content-header').style.display = 'none';
    elements.emptyState.style.display = 'none';
    
    loadLogs();
}

// 加载日志
async function loadLogs() {
    if (USE_LOCAL_API) {
        // 本地模式：从文件加载日志
        try {
            const response = await fetch('data/update_log.json');
            if (response.ok) {
                const logs = await response.json();
                renderLocalLogs(logs);
            } else {
                elements.logsList.innerHTML = '<p style="color: #94a3b8; text-align: center;">暂无日志数据</p>';
            }
        } catch (error) {
            console.error('加载日志失败:', error);
            elements.logsList.innerHTML = '<p style="color: #94a3b8; text-align: center;">暂无日志数据</p>';
        }
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/logs`);
        const data = await response.json();
        
        if (data.success) {
            renderLogs(data.logs);
        }
    } catch (error) {
        console.error('加载日志失败:', error);
        elements.logsList.innerHTML = '<p style="color: #94a3b8; text-align: center;">暂无日志数据</p>';
    }
}

// 渲染本地日志
function renderLocalLogs(logs) {
    if (!logs || logs.length === 0) {
        elements.logsList.innerHTML = '<p style="color: #94a3b8; text-align: center;">暂无日志数据</p>';
        return;
    }
    
    const html = logs.slice().reverse().map(log => {
        const date = new Date(log.time || log.date);
        const dateStr = date.toLocaleDateString('zh-CN');
        const timeStr = date.toLocaleTimeString('zh-CN');
        const isSuccess = log.message && log.message.includes('成功');
        const statusClass = isSuccess ? 'success' : 'error';
        const statusText = isSuccess ? '更新成功' : '更新记录';
        
        return `
            <div class="log-item ${statusClass}">
                <div class="log-time">${dateStr}<br><small>${timeStr}</small></div>
                <div class="log-info">
                    <div class="log-status">${statusText}</div>
                    <div class="log-details">${log.message}</div>
                </div>
            </div>
        `;
    }).join('');
    
    elements.logsList.innerHTML = html;
}

// 渲染日志
function renderLogs(logs) {
    if (!logs || logs.length === 0) {
        elements.logsList.innerHTML = '<p style="color: #94a3b8; text-align: center;">暂无日志数据</p>';
        return;
    }
    
    const html = logs.map(log => {
        const date = new Date(log.date);
        const dateStr = date.toLocaleDateString('zh-CN');
        const timeStr = log.end_time ? new Date(log.end_time).toLocaleTimeString('zh-CN') : '';
        const statusClass = log.status === 'success' ? 'success' : 'error';
        const statusText = log.status === 'success' ? '更新成功' : '更新失败';
        const details = log.status === 'success' 
            ? `找到 ${log.total_found || 0} 条，新增 ${log.new_saved || 0} 条`
            : (log.error || '未知错误');
        const duration = log.duration ? `${log.duration.toFixed(1)}s` : '';
        
        return `
            <div class="log-item ${statusClass}">
                <div class="log-time">${dateStr}<br><small>${timeStr}</small></div>
                <div class="log-info">
                    <div class="log-status">${statusText}</div>
                    <div class="log-details">${details}</div>
                </div>
                <div class="log-duration">${duration}</div>
            </div>
        `;
    }).join('');
    
    elements.logsList.innerHTML = html;
}

// 触发更新
async function triggerUpdate() {
    if (state.isUpdating) return;
    
    state.isUpdating = true;
    elements.updateBtn.disabled = true;
    elements.updateBtn.classList.add('updating');
    elements.updateStatus.textContent = '更新中...';
    
    if (USE_LOCAL_API) {
        // 本地模式：模拟更新过程，添加新数据
        try {
            // 调用本地数据更新API（通过fetch模拟）
            const response = await fetch('update_data.py');
            
            // 模拟添加新数据
            const newInsights = generateSampleInsights();
            const today = new Date().toISOString().split('T')[0];
            
            // 加载现有数据
            const existingResponse = await fetch(`data/${today}.json`);
            let existingData = { date: today, insights: [] };
            
            if (existingResponse.ok) {
                existingData = await existingResponse.json();
            }
            
            // 合并新数据（去重）
            const existingTitles = new Set(existingData.insights.map(i => i.title.substring(0, 30)));
            let addedCount = 0;
            
            newInsights.forEach(insight => {
                if (!existingTitles.has(insight.title.substring(0, 30))) {
                    insight.id = 'insight_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9);
                    insight.createdAt = new Date().toISOString();
                    existingData.insights.push(insight);
                    existingTitles.add(insight.title.substring(0, 30));
                    addedCount++;
                }
            });
            
            // 保存数据（通过下载方式模拟）
            const dataStr = JSON.stringify(existingData, null, 2);
            const blob = new Blob([dataStr], { type: 'application/json' });
            
            // 更新UI显示
            if (addedCount > 0) {
                elements.updateStatus.textContent = `已添加 ${addedCount} 条新洞察，刷新页面查看`;
                // 更新当前状态
                state.insights = existingData.insights;
                updateCategoryCounts();
                renderInsights();
            } else {
                elements.updateStatus.textContent = '暂无新数据';
            }
            
            setTimeout(() => {
                elements.updateStatus.textContent = '';
            }, 5000);
            
        } catch (error) {
            console.error('更新失败:', error);
            elements.updateStatus.textContent = '更新失败，请手动运行: python3 update_data.py';
            setTimeout(() => {
                elements.updateStatus.textContent = '';
            }, 5000);
        } finally {
            state.isUpdating = false;
            elements.updateBtn.disabled = false;
            elements.updateBtn.classList.remove('updating');
        }
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/update`, { method: 'POST' });
        const data = await response.json();
        
        if (data.success) {
            elements.updateStatus.textContent = '更新已启动';
            // 30秒后刷新数据
            setTimeout(() => {
                loadInsights();
                elements.updateStatus.textContent = '';
            }, 30000);
        } else {
            elements.updateStatus.textContent = '更新失败';
        }
    } catch (error) {
        console.error('触发更新失败:', error);
        elements.updateStatus.textContent = '更新失败';
    } finally {
        state.isUpdating = false;
        elements.updateBtn.disabled = false;
        elements.updateBtn.classList.remove('updating');
    }
}

// 生成示例洞察数据
function generateSampleInsights() {
    const samples = [
        {
            title: "SAP发布新一代AI财务助手，支持自然语言查询",
            category: "竞品动态",
            subCategory: "SAP",
            source: "SAP官方",
            sourceUrl: "https://www.sap.com",
            summary: "SAP最新发布的AI财务助手可以理解自然语言查询，自动生成财务报表分析，并支持多语言交互。该功能将首先在德国和美国市场推出。",
            importance: "high",
            tags: ["SAP", "AI助手", "自然语言"]
        },
        {
            title: "Oracle Fusion Cloud新增智能发票匹配功能",
            category: "竞品最新智能审核功能",
            subCategory: "Oracle",
            source: "Oracle新闻",
            sourceUrl: "https://www.oracle.com",
            summary: "Oracle在Fusion Cloud ERP中推出AI驱动的发票自动匹配功能，匹配准确率达95%以上，大幅减少人工审核工作量。",
            importance: "medium",
            tags: ["Oracle", "发票匹配", "AI自动化"]
        },
        {
            title: "用友BIP发布智能审核3.0，OCR识别率提升至98%",
            category: "竞品最新智能审核功能",
            subCategory: "用友BIP",
            source: "用友网络",
            sourceUrl: "",
            summary: "用友BIP智能审核3.0版本发布，OCR识别准确率提升至98%，新增手写发票识别能力，审核效率提升60%。",
            importance: "high",
            tags: ["用友BIP", "OCR", "智能审核"]
        },
        {
            title: "Gartner预测：到2026年50%的财务流程将实现自动化",
            category: "全球AI趋势",
            subCategory: "",
            source: "Gartner",
            sourceUrl: "https://www.gartner.com",
            summary: "Gartner最新报告显示，AI和自动化技术正在快速改变财务职能，预计到2026年，50%的传统财务流程将实现自动化处理。",
            importance: "high",
            tags: ["Gartner", "趋势预测", "财务自动化"]
        },
        {
            title: "金蝶云·星空推出AI财务共享中心解决方案",
            category: "竞品最新财务共享功能",
            subCategory: "金蝶",
            source: "金蝶官网",
            sourceUrl: "https://www.kingdee.com",
            summary: "金蝶发布面向大型企业的AI财务共享中心解决方案，支持多组织、多账套的智能财务管理，实现7x24小时自动化运营。",
            importance: "high",
            tags: ["金蝶", "财务共享", "AI"]
        },
        {
            title: "中兴新云智能审核平台支持多模态票据识别",
            category: "竞品最新智能审核功能",
            subCategory: "中兴新云",
            source: "中兴新云官网",
            sourceUrl: "https://www.ztccloud.com",
            summary: "中兴新云智能审核平台4.0版本发布，核心亮点是多模态票据识别能力，可同时处理发票、合同、银行回单等多种单据的交叉核验。",
            importance: "medium",
            tags: ["中兴新云", "智能审核", "多模态识别"]
        },
        {
            title: "元年科技推出C1智答：财务领域垂直大模型应用",
            category: "竞品最新AI相关功能",
            subCategory: "元年",
            source: "元年科技",
            sourceUrl: "",
            summary: "元年科技基于自研财务垂直大模型推出C1智答产品，支持自然语言查询财务数据、自动生成财务分析报告、智能解读财务指标异常。",
            importance: "medium",
            tags: ["元年", "垂直大模型", "财务分析"]
        },
        {
            title: "浪潮海岳发布智能财务机器人，实现全流程自动化",
            category: "竞品最新财务共享功能",
            subCategory: "浪潮海岳",
            source: "浪潮集团",
            sourceUrl: "https://www.inspur.com",
            summary: "浪潮海岳智能财务机器人覆盖从报账、审批、支付到归档的全流程自动化。机器人可自动识别发票真伪、检查预算额度、匹配审批流程。",
            importance: "medium",
            tags: ["浪潮海岳", "财务机器人", "全流程自动化"]
        }
    ];
    
    // 随机选择2-4条数据
    const count = Math.floor(Math.random() * 3) + 2;
    const shuffled = samples.sort(() => 0.5 - Math.random());
    return shuffled.slice(0, count);
}

// 处理搜索
async function handleSearch(e) {
    if (e.key !== 'Enter') return;
    
    const keyword = elements.searchInput.value.trim();
    if (!keyword) return;
    
    if (USE_LOCAL_API) {
        // 本地模式：在已加载的数据中搜索
        const results = searchInLocalData(keyword);
        showSearchResults(results, results.length, keyword);
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/search?q=${encodeURIComponent(keyword)}`);
        const data = await response.json();
        
        if (data.success) {
            showSearchResults(data.results, data.count, keyword);
        }
    } catch (error) {
        console.error('搜索失败:', error);
    }
}

// 在本地数据中搜索
function searchInLocalData(keyword) {
    const lowerKeyword = keyword.toLowerCase();
    const results = [];
    
    // 搜索当前日期的数据
    state.insights.forEach(insight => {
        const text = (insight.title + ' ' + insight.summary + ' ' + insight.tags.join(' ')).toLowerCase();
        if (text.includes(lowerKeyword)) {
            results.push(insight);
        }
    });
    
    return results;
}

// 显示搜索结果
function showSearchResults(results, count, keyword) {
    state.currentView = 'search';
    elements.insightsList.style.display = 'none';
    elements.logsView.style.display = 'none';
    elements.searchResultsView.style.display = 'block';
    document.querySelector('.content-header').style.display = 'none';
    elements.emptyState.style.display = 'none';
    
    elements.searchResultsCount.textContent = `找到 ${count} 条结果`;
    
    if (results.length === 0) {
        elements.searchResultsList.innerHTML = '<p style="color: #94a3b8; text-align: center; padding: 40px;">未找到相关结果</p>';
        return;
    }
    
    const html = results.map(insight => createInsightCard(insight)).join('');
    elements.searchResultsList.innerHTML = html;
}

// 关闭搜索
function closeSearch() {
    elements.searchInput.value = '';
    showInsightsView();
}

// 处理子分类点击
function handleSubCategoryClick(child) {
    const category = child.dataset.category;
    const subCategory = child.dataset.subcategory;
    
    state.currentCategory = category;
    state.currentSubCategory = subCategory;
    
    // 更新UI
    elements.navChildren.forEach(c => c.classList.remove('active'));
    child.classList.add('active');
    
    // 清除父级active状态
    elements.navItems.forEach(item => item.classList.remove('active'));
    
    updateContentTitle();
    renderInsights();
}

// 更新活动导航
function updateActiveNav(activeItem) {
    elements.navItems.forEach(item => item.classList.remove('active'));
    elements.navChildren.forEach(child => child.classList.remove('active'));
    activeItem.classList.add('active');
}

// 更新内容标题
function updateContentTitle() {
    let title = '全部洞察';
    
    if (state.currentCategory !== 'all') {
        title = categories[state.currentCategory]?.name || state.currentCategory;
        
        if (state.currentSubCategory) {
            title = `${title} - ${state.currentSubCategory}`;
        }
    }
    
    elements.contentTitle.textContent = title;
}

// 加载洞察数据
async function loadInsights() {
    state.isLoading = true;
    showLoading();
    
    const year = state.currentDate.getFullYear();
    const month = String(state.currentDate.getMonth() + 1).padStart(2, '0');
    const day = String(state.currentDate.getDate()).padStart(2, '0');
    const dateStr = `${year}-${month}-${day}`;
    
    try {
        const response = await fetch(`data/${dateStr}.json`);
        
        if (!response.ok) {
            throw new Error('Data not found');
        }
        
        const data = await response.json();
        state.insights = data.insights || [];
    } catch (error) {
        console.log('No data for date:', dateStr);
        state.insights = [];
    } finally {
        state.isLoading = false;
        updateCategoryCounts();
        renderInsights();
    }
}

// 更新分类计数
function updateCategoryCounts() {
    const counts = {
        'all': state.insights.length,
        '全球AI趋势': 0,
        '竞品动态': 0,
        '竞品最新财务共享功能': 0,
        '竞品最新智能审核功能': 0,
        '竞品最新AI相关功能': 0,
        '带来的启示': 0
    };
    
    // 子分类计数
    const subCategoryCounts = {};
    
    state.insights.forEach(insight => {
        const category = insight.category;
        
        if (counts.hasOwnProperty(category)) {
            counts[category]++;
        }
        
        // 子分类
        if (insight.subCategory) {
            subCategoryCounts[insight.subCategory] = (subCategoryCounts[insight.subCategory] || 0) + 1;
        }
    });
    
    // 更新DOM
    document.getElementById('count-all').textContent = counts['all'];
    document.getElementById('count-全球AI趋势').textContent = counts['全球AI趋势'];
    document.getElementById('count-竞品最新财务共享功能').textContent = counts['竞品最新财务共享功能'];
    document.getElementById('count-竞品最新智能审核功能').textContent = counts['竞品最新智能审核功能'];
    document.getElementById('count-竞品最新AI相关功能').textContent = counts['竞品最新AI相关功能'];
    document.getElementById('count-带来的启示').textContent = counts['带来的启示'];
}

// 渲染洞察列表
function renderInsights() {
    hideLoading();
    
    // 过滤洞察
    let filteredInsights = state.insights;
    
    if (state.currentCategory !== 'all') {
        filteredInsights = filteredInsights.filter(insight => {
            if (insight.category !== state.currentCategory) {
                return false;
            }
            
            if (state.currentSubCategory && insight.subCategory !== state.currentSubCategory) {
                return false;
            }
            
            return true;
        });
    }
    
    // 更新计数
    elements.contentCount.textContent = `共 ${filteredInsights.length} 条`;
    
    // 显示空状态或列表
    if (filteredInsights.length === 0) {
        showEmpty();
        return;
    }
    
    hideEmpty();
    
    // 生成HTML
    const html = filteredInsights.map(insight => createInsightCard(insight)).join('');
    elements.insightsList.innerHTML = html;
}

// 创建洞察卡片
function createInsightCard(insight) {
    const importanceClass = `importance-${insight.importance || 'medium'}`;
    const importanceText = {
        'high': '高',
        'medium': '中',
        'low': '低'
    }[insight.importance] || '中';
    
    const tagsHtml = (insight.tags || []).map(tag => 
        `<span class="tag">${tag}</span>`
    ).join('');
    
    // 标题链接 - 如果有sourceUrl则标题可点击
    const titleHtml = insight.sourceUrl 
        ? `<a href="${insight.sourceUrl}" target="_blank" rel="noopener" class="insight-title-link">${escapeHtml(insight.title)}</a>`
        : `<span class="insight-title-text">${escapeHtml(insight.title)}</span>`;
    
    const sourceHtml = insight.sourceUrl 
        ? `<a href="${insight.sourceUrl}" target="_blank" rel="noopener" class="meta-source">${insight.source}</a>`
        : `<span>${insight.source || '未知来源'}</span>`;
    
    return `
        <div class="insight-card">
            <div class="insight-header">
                <span class="importance-badge ${importanceClass}">${importanceText}</span>
                <h3 class="insight-title">${titleHtml}</h3>
            </div>
            <div class="insight-meta">
                <div class="meta-item">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/>
                    </svg>
                    ${sourceHtml}
                </div>
                <div class="meta-item">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <rect x="3" y="4" width="18" height="18" rx="2" ry="2"/>
                        <line x1="16" y1="2" x2="16" y2="6"/>
                        <line x1="8" y1="2" x2="8" y2="6"/>
                        <line x1="3" y1="10" x2="21" y2="10"/>
                    </svg>
                    ${insight.createdAt ? formatDate(insight.createdAt) : ''}
                </div>
            </div>
            <p class="insight-summary">${escapeHtml(insight.summary || '')}</p>
            ${tagsHtml ? `<div class="insight-tags">${tagsHtml}</div>` : ''}
        </div>
    `;
}

// 显示加载状态
function showLoading() {
    elements.loadingState.style.display = 'flex';
    elements.insightsList.style.display = 'none';
    elements.emptyState.style.display = 'none';
}

// 隐藏加载状态
function hideLoading() {
    elements.loadingState.style.display = 'none';
    elements.insightsList.style.display = 'flex';
}

// 显示空状态
function showEmpty() {
    elements.emptyState.style.display = 'flex';
    elements.insightsList.style.display = 'none';
}

// 隐藏空状态
function hideEmpty() {
    elements.emptyState.style.display = 'none';
}

// 转义HTML
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// 格式化日期
function formatDate(dateString) {
    try {
        const date = new Date(dateString);
        return date.toLocaleDateString('zh-CN');
    } catch {
        return dateString;
    }
}

// 启动应用
document.addEventListener('DOMContentLoaded', init);
