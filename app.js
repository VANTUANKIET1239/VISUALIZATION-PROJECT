/**
 * Korean Restaurant Business & Operations Intelligence
 * Single Unified Executive Dashboard Application Logic
 * Audience: Store Manager / Restaurant Manager / Operations Manager
 * Strict Constraint: 100vh viewport fit, zero vertical & horizontal scroll.
 */

// Global registry for chart instances
const chartInstances = {};

// Cohesive Color Palette (Tailored Modern Executive Theme)
const COLORS = {
  navy: '#1A365D',
  blue: '#2B6CB0',
  lightBlue: '#63B3ED',
  green: '#38A169',
  coral: '#E53E3E',
  amber: '#D69E2E',
  teal: '#319795',
  purple: '#805AD5',
  dark: '#2D3748',
  muted: '#718096',
  lightGray: '#CBD5E0',
  border: '#E2E8F0',
  borderSubtle: '#EDF2F7',
  bgCard: '#FFFFFF'
};

// ==============================================================================
// INITIALIZATION
// ==============================================================================

document.addEventListener('DOMContentLoaded', () => {
  // 1. Populate KPI Strip
  renderKpis();

  // 2. Render Tier 1 Charts: Business Health & Sales Behavior
  renderCategoryRevenue();
  renderTopItems();
  renderChannelPerformance();

  // 3. Render Tier 2 Charts: Customer Demand & Operational Friction
  renderDrinkAttachment();
  renderHourlyDemand();
  renderIncidentStackedBar();

  // 4. Render Tier 3 Charts: Demand Forecasting & Actionable Strategies
  renderActualVsForecast();
  renderPreparationForecast();
  renderCrossSellRecommendations();

  // 5. Global Resize Handlers (Window & ResizeObserver)
  window.addEventListener('resize', resizeAllCharts);

  const container = document.querySelector('.charts-grid');
  if (container && window.ResizeObserver) {
    const ro = new ResizeObserver(() => {
      resizeAllCharts();
    });
    ro.observe(container);
  }
});

/**
 * Resizes all initialized ECharts instances
 */
function resizeAllCharts() {
  Object.values(chartInstances).forEach(chart => {
    if (chart && typeof chart.resize === 'function') {
      chart.resize();
    }
  });
}

// ==============================================================================
// 1. KPI CARDS
// ==============================================================================

function renderKpis() {
  if (!dashboardData || !dashboardData.kpis) return;
  const kpi = dashboardData.kpis;

  const salesEl = document.getElementById('kpi-sales');
  if (salesEl) salesEl.innerText = `$${(kpi.total_sales / 1000).toFixed(1)}K`;

  const ordersEl = document.getElementById('kpi-orders');
  if (ordersEl) ordersEl.innerText = kpi.total_orders.toLocaleString();

  const aovEl = document.getElementById('kpi-aov');
  if (aovEl) aovEl.innerText = `$${kpi.aov.toFixed(2)}`;

  const visitsEl = document.getElementById('kpi-visits');
  if (visitsEl) visitsEl.innerText = kpi.total_visits.toLocaleString();
}

// ==============================================================================
// TIER 1: BUSINESS HEALTH & SALES BEHAVIOR
// ==============================================================================

/**
 * Chart 1: Revenue by Category (Horizontal Bar with Pareto Contribution)
 */
function renderCategoryRevenue() {
  const dom = document.getElementById('chart-cat-revenue');
  if (!dom) return;
  const chart = echarts.init(dom);
  chartInstances['catRevenue'] = chart;

  // Top 8 categories for optimal spacing
  const rawData = (dashboardData.categoryRevenue || []).slice(0, 8);
  const data = [...rawData].reverse();
  const categories = data.map(d => d.category);
  const revenues = data.map(d => d.revenue);

  const option = {
    grid: { top: 8, bottom: 8, left: 6, right: 68, containLabel: true },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: params => {
        const item = data[params[0].dataIndex];
        return `<b>${item.category}</b><br/>Doanh thu: <b>$${item.revenue.toLocaleString()}</b><br/>Tỷ trọng: <b>${item.pct}%</b>`;
      }
    },
    xAxis: {
      type: 'value',
      axisLabel: { show: false },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'category',
      data: categories,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        fontSize: 9,
        fontWeight: 600,
        color: COLORS.navy
      }
    },
    series: [{
      type: 'bar',
      data: revenues.map(v => {
        let barColor = COLORS.blue;
        if (v > 100000) barColor = COLORS.navy;      // Chicken
        else if (v > 50000) barColor = COLORS.teal;  // K-Main
        else if (v > 30000) barColor = COLORS.amber; // Sides
        else barColor = '#A0AEC0';                   // Long-tail
        return {
          value: v,
          itemStyle: { color: barColor, borderRadius: [0, 3, 3, 0] }
        };
      }),
      barWidth: 10,
      label: {
        show: true,
        position: 'right',
        fontSize: 8.5,
        fontWeight: 700,
        color: COLORS.navy,
        formatter: params => {
          const item = data[params.dataIndex];
          return `$${(item.revenue / 1000).toFixed(1)}K (${item.pct}%)`;
        }
      }
    }]
  };
  chart.setOption(option);
}

/**
 * Chart 2: Top Products by Net Sales (Horizontal Bar)
 */
function renderTopItems() {
  const dom = document.getElementById('chart-top-items');
  if (!dom) return;
  const chart = echarts.init(dom);
  chartInstances['topItems'] = chart;

  const rawData = (dashboardData.topItems || []).slice(0, 6);
  const data = [...rawData].reverse();
  const names = data.map(d => d.item);
  const sales = data.map(d => d.revenue);

  const option = {
    grid: { top: 8, bottom: 8, left: 6, right: 52, containLabel: true },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: params => {
        const item = data[params[0].dataIndex];
        return `<b>${item.item}</b><br/>Doanh thu: <b>$${item.revenue.toLocaleString()}</b>`;
      }
    },
    xAxis: {
      type: 'value',
      axisLabel: { show: false },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'category',
      data: names,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        fontSize: 8.5,
        fontWeight: 600,
        color: COLORS.navy,
        formatter: value => (value.length > 24 ? value.substring(0, 23) + '…' : value)
      }
    },
    series: [{
      type: 'bar',
      data: sales.map((v, idx) => ({
        value: v,
        itemStyle: {
          color: (idx === sales.length - 1) ? COLORS.navy : COLORS.blue,
          borderRadius: [0, 3, 3, 0]
        }
      })),
      barWidth: 10,
      label: {
        show: true,
        position: 'right',
        fontSize: 8.5,
        fontWeight: 700,
        color: COLORS.navy,
        formatter: p => `$${(p.value / 1000).toFixed(1)}K`
      }
    }]
  };
  chart.setOption(option);
}

/**
 * Chart 3: Channel Performance & AOV (Single Bar with Secondary AOV Label)
 */
function renderChannelPerformance() {
  const dom = document.getElementById('chart-channel-perf');
  if (!dom) return;
  const chart = echarts.init(dom);
  chartInstances['channelPerf'] = chart;

  const data = [...dashboardData.channelPerformance].reverse();
  const channels = data.map(d => d.channel);
  const sales = data.map(d => d.sales);

  const option = {
    grid: { top: 8, bottom: 8, left: 6, right: 90, containLabel: true },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: p => {
        const item = data[p[0].dataIndex];
        return `<b>${item.channel}</b><br/>Doanh thu: <b>$${item.sales.toLocaleString()}</b><br/>Số đơn: <b>${item.orders.toLocaleString()} đơn</b><br/>AOV: <b>$${item.aov.toFixed(2)}</b>`;
      }
    },
    xAxis: {
      type: 'value',
      axisLabel: { show: false },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'category',
      data: channels,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        fontSize: 9,
        fontWeight: 600,
        color: COLORS.navy
      }
    },
    series: [{
      type: 'bar',
      data: sales.map((v, idx) => {
        const chan = data[idx].channel;
        let c = COLORS.blue;
        if (chan === 'Register') c = COLORS.amber; // Register highlighted for lower AOV
        if (chan === 'Square Online') c = COLORS.teal; // Highest AOV
        return {
          value: v,
          itemStyle: { color: c, borderRadius: [0, 3, 3, 0] }
        };
      }),
      barWidth: 11,
      label: {
        show: true,
        position: 'right',
        fontSize: 8.5,
        fontWeight: 600,
        color: COLORS.navy,
        formatter: p => {
          const item = data[p.dataIndex];
          return `$${(item.sales / 1000).toFixed(1)}K  (AOV $${item.aov.toFixed(1)})`;
        }
      }
    }]
  };
  chart.setOption(option);
}

// ==============================================================================
// TIER 2: CUSTOMER DEMAND & OPERATIONAL FRICTION
// ==============================================================================

/**
 * Chart 4: Drink Attachment Opportunity & AOV Relationship
 * Wording: Non-causal ("Orders with drinks have higher AOV")
 */
function renderDrinkAttachment() {
  const dom = document.getElementById('chart-drink-attachment');
  if (!dom) return;
  const chart = echarts.init(dom);
  chartInstances['drinkAttach'] = chart;

  const att = dashboardData.drinkAttachment;

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: p => `<b>${p.name}</b>: ${p.value}% (${p.name.includes('Có') ? att.with_drink_orders.toLocaleString() : att.without_drink_orders.toLocaleString()} đơn)<br/>AOV: <b>$${p.name.includes('Có') ? att.aov_with.toFixed(2) : att.aov_without.toFixed(2)}</b>`
    },
    legend: {
      orient: 'horizontal',
      bottom: 6,
      left: 'center',
      itemWidth: 9,
      itemHeight: 9,
      textStyle: { fontSize: 8.5, color: COLORS.dark, fontWeight: 600 }
    },
    series: [
      {
        name: 'Tỷ lệ kèm nước',
        type: 'pie',
        radius: ['42%', '72%'],
        center: ['50%', '44%'],
        avoidLabelOverlap: false,
        label: {
          show: true,
          position: 'inside',
          formatter: '{c}%',
          fontSize: 10,
          fontWeight: 700,
          color: '#FFFFFF'
        },
        data: [
          { value: att.with_drink_pct, name: `Có Đồ Uống ($${att.aov_with.toFixed(1)})`, itemStyle: { color: COLORS.green } },
          { value: att.without_drink_pct, name: `Không Đồ Uống ($${att.aov_without.toFixed(1)})`, itemStyle: { color: '#CBD5E0' } }
        ]
      }
    ]
  };
  chart.setOption(option);
}

/**
 * Chart 5: Demand Pattern by Hour (Average Quantity per Day)
 * Highlight dinner peak: 17h–21h
 */
function renderHourlyDemand() {
  const dom = document.getElementById('chart-hourly-demand');
  if (!dom) return;
  const chart = echarts.init(dom);
  chartInstances['hourlyDemand'] = chart;

  // Display operating hours: 10:00 to 23:00 for visual clarity
  const filtered = dashboardData.hourlyDemand.filter(d => {
    const h = parseInt(d.hour.split(':')[0], 10);
    return h >= 10 && h <= 23;
  });

  const hours = filtered.map(d => `${d.hour}`);
  const values = filtered.map(d => d.avg_qty);

  const option = {
    grid: { top: 16, bottom: 20, left: 28, right: 12 },
    tooltip: {
      trigger: 'axis',
      formatter: p => `<b>Khung ${p[0].name}</b><br/>Sản lượng trung bình: <b>${p[0].value} phần/ngày</b>`
    },
    xAxis: {
      type: 'category',
      data: hours,
      axisLabel: {
        fontSize: 8,
        interval: 1,
        color: COLORS.muted
      },
      axisLine: { lineStyle: { color: COLORS.border } }
    },
    yAxis: {
      type: 'value',
      axisLabel: { fontSize: 8, color: COLORS.muted },
      splitLine: { lineStyle: { color: '#EDF2F7', type: 'dashed' } }
    },
    series: [{
      type: 'bar',
      data: values.map((v, i) => {
        const h = parseInt(hours[i].split(':')[0], 10);
        const isPeak = (h >= 17 && h <= 21);
        return {
          value: v,
          itemStyle: {
            color: isPeak ? COLORS.coral : COLORS.blue,
            borderRadius: [2, 2, 0, 0]
          }
        };
      }),
      barWidth: 10,
      markArea: {
        itemStyle: { color: 'rgba(229, 62, 62, 0.08)' },
        data: [[{ xAxis: '17:00' }, { xAxis: '21:00' }]]
      }
    }]
  };
  chart.setOption(option);
}

/**
 * Chart 6: Incidents by Hour & Reason (Stacked Bar Chart - MANDATORY UPGRADE)
 * Breakdowns: Refund via API, Cancelled Order, Returned Goods, Accidental Charge, Sold Out, Other Reasons.
 * Total label on top of each bar.
 * Highlight 17h–21h with non-causal annotation (80.0% of incidents occurred in this window).
 */
function renderIncidentStackedBar() {
  const dom = document.getElementById('chart-incident-stacked');
  if (!dom) return;
  const chart = echarts.init(dom);
  chartInstances['incidentStacked'] = chart;

  // Filter to store opening hours 11:00 to 22:00 where incidents take place
  const filtered = dashboardData.incidentsByHourReason.filter(d => {
    const h = parseInt(d.hour.split(':')[0], 10);
    return h >= 11 && h <= 22;
  });

  const hours = filtered.map(d => d.hour);
  const totals = filtered.map(d => d.total);

  // Stack series definition with consistent color mapping
  const reasonKeys = [
    { key: 'Refund via API', name: 'Hoàn tiền API', color: COLORS.coral },
    { key: 'Cancelled Order', name: 'Hủy đơn hàng', color: COLORS.amber },
    { key: 'Returned Goods', name: 'Trả lại món', color: COLORS.purple },
    { key: 'Accidental Charge', name: 'Nhầm phí/thẻ', color: COLORS.blue },
    { key: 'Sold Out', name: 'Hết món kho', color: COLORS.teal },
    { key: 'Other Reasons', name: 'Lý do khác', color: COLORS.lightGray }
  ];

  const seriesList = reasonKeys.map(r => ({
    name: r.name,
    type: 'bar',
    stack: 'incidents',
    data: filtered.map(d => d[r.key] || 0),
    barWidth: 12,
    itemStyle: { color: r.color }
  }));

  // Auxiliary scatter series on top to render total labels cleanly
  seriesList.push({
    name: 'TotalLabel',
    type: 'scatter',
    data: filtered.map((d, idx) => [idx, d.total]),
    symbolSize: 0.1,
    tooltip: { show: false },
    label: {
      show: true,
      position: 'top',
      distance: 2,
      fontSize: 8.5,
      fontWeight: 800,
      color: COLORS.navy,
      formatter: p => (p.data[1] > 0 ? p.data[1] : '')
    }
  });

  const option = {
    grid: { top: 25, bottom: 20, left: 22, right: 10 },
    legend: {
      top: 1,
      left: 'center',
      itemWidth: 7,
      itemHeight: 7,
      itemGap: 6,
      textStyle: { fontSize: 7.5, color: COLORS.dark },
      data: reasonKeys.map(r => r.name)
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: params => {
        const item = filtered[params[0].dataIndex];
        let s = `<b>Khung giờ ${item.hour}</b> (Tổng: <b>${item.total} sự cố</b>)<br/>`;
        reasonKeys.forEach(r => {
          const val = item[r.key] || 0;
          if (val > 0) {
            s += `<span style="display:inline-block;margin-right:4px;border-radius:10px;width:7px;height:7px;background-color:${r.color};"></span>${r.name}: <b>${val} ca</b><br/>`;
          }
        });
        return s;
      }
    },
    xAxis: {
      type: 'category',
      data: hours,
      axisLabel: {
        fontSize: 8,
        interval: 1,
        color: COLORS.muted
      },
      axisLine: { lineStyle: { color: COLORS.border } }
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      max: 8,
      axisLabel: { fontSize: 8, color: COLORS.muted },
      splitLine: { lineStyle: { color: '#EDF2F7', type: 'dashed' } }
    },
    series: seriesList
  };

  // Add highlight markArea for 17:00 - 21:00 dinner peak zone
  seriesList[0].markArea = {
    itemStyle: { color: 'rgba(229, 62, 62, 0.08)' },
    data: [[{ xAxis: '17:00' }, { xAxis: '21:00' }]]
  };

  chart.setOption(option);
}

// ==============================================================================
// TIER 3: DEMAND FORECASTING & ACTIONABLE STRATEGIES
// ==============================================================================

/**
 * Chart 7: Actual vs Forecast Demand (Operational Tracking)
 * Display Actual Demand vs Hybrid Forecast (Clean without technical MAE clutter)
 */
function renderActualVsForecast() {
  const dom = document.getElementById('chart-actual-forecast');
  if (!dom) return;
  const chart = echarts.init(dom);
  chartInstances['actualForecast'] = chart;

  const data = dashboardData.forecastSeries || [];
  const dates = data.map(d => d.date);

  const option = {
    grid: { top: 22, bottom: 20, left: 30, right: 12 },
    legend: {
      top: 0,
      right: 8,
      itemWidth: 12,
      itemHeight: 7,
      textStyle: { fontSize: 8, color: COLORS.dark }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'line' },
      formatter: p => {
        const item = data[p[0].dataIndex];
        return `<b>Ngày ${item.date}</b><br/>` +
          `<span style="display:inline-block;margin-right:4px;border-radius:10px;width:7px;height:7px;background-color:${COLORS.navy};"></span>Thực tế: <b>${item.actual} phần</b><br/>` +
          `<span style="display:inline-block;margin-right:4px;border-radius:10px;width:7px;height:7px;background-color:${COLORS.green};"></span>Dự báo: <b>${item.forecast} phần</b>`;
      }
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLabel: { fontSize: 7.5, interval: 3, color: COLORS.muted },
      axisLine: { lineStyle: { color: COLORS.border } }
    },
    yAxis: {
      type: 'value',
      axisLabel: { fontSize: 8, color: COLORS.muted },
      splitLine: { lineStyle: { color: '#EDF2F7', type: 'dashed' } }
    },
    series: [
      {
        name: 'Thực tế',
        type: 'line',
        data: data.map(d => d.actual),
        lineStyle: { color: COLORS.navy, width: 2 },
        itemStyle: { color: COLORS.navy },
        symbol: 'circle',
        symbolSize: 3
      },
      {
        name: 'Dự báo',
        type: 'line',
        data: data.map(d => d.forecast),
        lineStyle: { color: COLORS.green, width: 2, type: 'dashed' },
        itemStyle: { color: COLORS.green },
        symbol: 'circle',
        symbolSize: 3,
        showSymbol: true
      }
    ]
  };
  chart.setOption(option);
}

/**
 * Chart 8: 7-Day Product Preparation Forecast (Operational Action)
 * Decision Rules:
 *  > +15%   -> Increase Preparation (Green)
 *  -15%..15%-> Maintain Preparation (Blue/Teal)
 *  < -15%   -> Reduce Preparation (Coral)
 * Baseline: Total actual Qty of previous 7 days.
 */
function renderPreparationForecast() {
  const dom = document.getElementById('chart-preparation-forecast');
  if (!dom) return;
  const chart = echarts.init(dom);
  chartInstances['prepForecast'] = chart;

  const rawData = (dashboardData.preparationForecast || []).slice(0, 7);
  const data = [...rawData].reverse();
  const items = data.map(d => d.item);
  const changes = data.map(d => d.change_pct);

  const option = {
    grid: { top: 10, bottom: 10, left: 6, right: 65, containLabel: true },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter: p => {
        const it = data[p[0].dataIndex];
        const s = (it.change_pct > 0) ? `+${it.change_pct}%` : `${it.change_pct}%`;
        return `<b>${it.item}</b><br/>` +
          `Dự báo 7 ngày tới: <b>${it.forecast_qty} phần</b><br/>` +
          `Biến động vs 7 ngày trước: <b>${s}</b>`;
      }
    },
    xAxis: {
      type: 'value',
      axisLabel: { show: false },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'category',
      data: items,
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: {
        fontSize: 8.5,
        fontWeight: 600,
        color: COLORS.navy,
        formatter: val => (val.length > 20 ? val.substring(0, 19) + '…' : val)
      }
    },
    series: [{
      type: 'bar',
      data: changes.map((pct, idx) => {
        const it = data[idx];
        let c = COLORS.blue;
        if (pct > 15) c = COLORS.green;
        else if (pct < -15) c = COLORS.coral;
        return {
          value: pct,
          itemStyle: { color: c, borderRadius: (pct >= 0 ? [0, 3, 3, 0] : [3, 0, 0, 3]) }
        };
      }),
      barWidth: 9.5,
      label: {
        show: true,
        position: 'right',
        fontSize: 8,
        fontWeight: 700,
        color: COLORS.navy,
        formatter: p => {
          const it = data[p.dataIndex];
          const sign = (it.change_pct > 0) ? `+` : ``;
          let actionLabel = 'Duy trì';
          if (it.change_pct > 15) actionLabel = '↑ Tăng';
          else if (it.change_pct < -15) actionLabel = '↓ Giảm';
          return `${sign}${it.change_pct}% (${actionLabel})`;
        }
      }
    }]
  };
  chart.setOption(option);
}

/**
 * Chart 9: Contextual Cross-Sell Opportunities (Clean & Direct)
 * Renders Top 5 Association Rules into #panel-cross-sell without redundant descriptions
 */
function renderCrossSellRecommendations() {
  const panel = document.getElementById('panel-cross-sell');
  if (!panel) return;

  const rules = dashboardData.crossSellRules || [];
  if (rules.length === 0) return;

  let html = '';
  rules.slice(0, 5).forEach(rule => {
    html += `
      <div class="cross-sell-item">
        <span class="cs-pair-name">${rule.food} <span class="cs-arrow">→</span> ${rule.drink}</span>
        <div class="cs-metrics">
          <span class="cs-badge-lift">Lift ${rule.lift.toFixed(1)}×</span>
          <span class="cs-badge-conf">Conf ${rule.confidence.toFixed(1)}%</span>
        </div>
      </div>
    `;
  });

  panel.innerHTML = html;
}
