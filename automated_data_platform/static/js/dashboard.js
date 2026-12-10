// Dashboard and Chart Helper Functions using Plotly.js

function renderBarChart(divId, xData, yData, title, xTitle, yTitle, color) {
    const trace = {
        x: xData,
        y: yData,
        type: 'bar',
        marker: {
            color: color || '#2563eb',
            opacity: 0.85
        }
    };
    const layout = {
        title: { text: title, font: { size: 14 } },
        xaxis: { title: xTitle, automargin: true },
        yaxis: { title: yTitle, automargin: true },
        margin: { l: 50, r: 20, t: 40, b: 60 },
        height: 320,
        autosize: true
    };
    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot(divId, [trace], layout, config);
}

function renderLineChart(divId, xData, yData, title, xTitle, yTitle, color) {
    const trace = {
        x: xData,
        y: yData,
        type: 'scatter',
        mode: 'lines+markers',
        line: { color: color || '#10b981', width: 2.5 },
        marker: { size: 6 }
    };
    const layout = {
        title: { text: title, font: { size: 14 } },
        xaxis: { title: xTitle, automargin: true },
        yaxis: { title: yTitle, automargin: true },
        margin: { l: 50, r: 20, t: 40, b: 50 },
        height: 320,
        autosize: true
    };
    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot(divId, [trace], layout, config);
}

function renderPieChart(divId, labels, values, title) {
    const trace = {
        labels: labels,
        values: values,
        type: 'pie',
        hole: 0.4,
        marker: {
            colors: ['#2563eb', '#10b981', '#f59e0b', '#06b6d4', '#8b5cf6', '#ec4899']
        }
    };
    const layout = {
        title: { text: title, font: { size: 14 } },
        margin: { l: 20, r: 20, t: 40, b: 20 },
        height: 320,
        autosize: true
    };
    const config = { responsive: true, displayModeBar: false };
    Plotly.newPlot(divId, [trace], layout, config);
}

function renderScatter2D(divId, points, centroids, xLabel, yLabel, title) {
    const clusterMap = {};
    points.forEach(pt => {
        if (!clusterMap[pt.cluster]) clusterMap[pt.cluster] = { x: [], y: [] };
        clusterMap[pt.cluster].x.push(pt.x);
        clusterMap[pt.cluster].y.push(pt.y);
    });

    const traces = [];
    const colors = ['#2563eb', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4', '#ec4899', '#64748b'];

    Object.keys(clusterMap).forEach((c, idx) => {
        traces.push({
            x: clusterMap[c].x,
            y: clusterMap[c].y,
            mode: 'markers',
            type: 'scatter',
            name: `Cluster ${c}`,
            marker: { size: 7, color: colors[idx % colors.length], opacity: 0.7 }
        });
    });

    if (centroids && centroids.length > 0) {
        traces.push({
            x: centroids.map(c => c.x),
            y: centroids.map(c => c.y),
            mode: 'markers',
            type: 'scatter',
            name: 'Centroids',
            marker: { size: 14, color: '#000000', symbol: 'x' }
        });
    }

    const layout = {
        title: { text: title, font: { size: 14 } },
        xaxis: { title: xLabel },
        yaxis: { title: yLabel },
        margin: { l: 50, r: 30, t: 40, b: 50 },
        height: 380,
        autosize: true
    };
    Plotly.newPlot(divId, traces, layout, { responsive: true, displayModeBar: false });
}

function renderElbowCurve(divId, elbowData) {
    const trace = {
        x: elbowData.map(d => d.k),
        y: elbowData.map(d => d.inertia),
        mode: 'lines+markers',
        type: 'scatter',
        marker: { size: 8, color: '#2563eb' },
        line: { color: '#2563eb', width: 2 }
    };
    const layout = {
        title: { text: 'Elbow Method for Optimal K', font: { size: 14 } },
        xaxis: { title: 'Number of Clusters (k)', dtick: 1 },
        yaxis: { title: 'Sum of Squared Errors (Inertia)' },
        margin: { l: 60, r: 20, t: 40, b: 50 },
        height: 320,
        autosize: true
    };
    Plotly.newPlot(divId, [trace], layout, { responsive: true, displayModeBar: false });
}
