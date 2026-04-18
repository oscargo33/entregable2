const API_URL = window.location.port === '3001'
    ? `${window.location.protocol}//${window.location.hostname}:8080`
    : '';

function dashboard() {
    return {
        metrics: null,
        charts: {},
        activeTab: 'global',
        
async init() {
            await this.fetchMetrics();
            setTimeout(() => this.renderCharts(), 100);
            
            window.addEventListener('hashchange', () => {
                setTimeout(() => this.renderCharts(), 100);
            });
        },
        
        renderCharts() {
            setTimeout(() => {
                console.log('Rendering charts, tab:', this.activeTab);
                this.renderGlobalCharts();
                this.renderCNCCharts();
                this.render3DCharts();
            }, 200);
        },
        
        renderAllCharts() {
            console.log('renderAllCharts called, tab:', this.activeTab);
            setTimeout(() => {
                this.renderGlobalCharts();
                this.renderCNCCharts();
                this.render3DCharts();
            }, 100);
        }
    };
    
    window.renderAllCharts = function() {
        const d = Alpine.$data(document.querySelector('body'));
        if (d && d.renderAllCharts) {
            d.renderAllCharts();
        }
    };
        
        async fetchMetrics() {
            try {
                const response = await fetch(`${API_URL}/api/metrics`);
                this.metrics = await response.json();
            } catch (error) {
                console.error('Error fetching metrics:', error);
            }
        },
        
        get totalWaste() {
            if (!this.metrics) return 0;
            const cncWaste = this.metrics?.waste?.cnc || [];
            const print3dWaste = this.metrics?.waste?.['3d'] || [];
            return (cncWaste.reduce((sum, w) => sum + w.kg, 0) + print3dWaste.reduce((sum, w) => sum + w.kg, 0)).toFixed(1);
        },
        
        get cncWasteTotal() {
            if (!this.metrics) return 0;
            return (this.metrics?.waste?.cnc || []).reduce((sum, w) => sum + w.kg, 0).toFixed(1);
        },
        
        get print3dWasteTotal() {
            if (!this.metrics) return 0;
            return (this.metrics?.waste?.['3d'] || []).reduce((sum, w) => sum + w.kg, 0).toFixed(1);
        },
        
        get cncCriticalCount() {
            if (!this.metrics) return 0;
            return (this.metrics?.machines?.cnc || []).filter(m => m.oee < 80).length;
        },
        
        get print3dCriticalCount() {
            if (!this.metrics) return 0;
            return (this.metrics?.machines?.['3d'] || []).filter(m => m.oee < 80).length;
        },
        
        get criticalMachines() {
            if (!this.metrics) return [];
            const allMachines = [...(this.metrics.machines?.cnc || []), ...(this.metrics.machines?.['3d'] || [])];
            return allMachines.filter(m => m.oee < 80);
        },
        
        renderCharts() {
            this.renderGlobalCharts();
            this.renderCNCCharts();
            this.render3DCharts();
        },
        
        renderGlobalCharts() {
            try {
                const ctxComp = document.getElementById('globalComparisonChart');
                if (ctxComp && ctxComp.getContext) {
                    if (this.charts.globalComparison) this.charts.globalComparison.destroy();
                    this.charts.globalComparison = new Chart(ctxComp.getContext('2d'), {
                        type: 'bar',
                        data: {
                            labels: ['CNC', 'Impresoras 3D'],
                            datasets: [{ label: 'OEE %', data: [this.metrics?.oee_cnc || 0, this.metrics?.oee_3d || 0], backgroundColor: ['#f97316', '#3b82f6'], borderRadius: 8 }]
                        },
                        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { min: 0, max: 100, ticks: { color: '#8b949e' }, grid: { color: '#30363d' } }, x: { ticks: { color: '#8b949e' }, grid: { display: false } } } }
                    });
                }
                
                const cncWaste = this.metrics?.waste?.cnc || [];
                const print3dWaste = this.metrics?.waste?.['3d'] || [];
                const cncTotal = cncWaste.reduce((sum, w) => sum + w.kg, 0);
                const print3dTotal = print3dWaste.reduce((sum, w) => sum + w.kg, 0);
                
                const ctxWaste = document.getElementById('globalWasteChart');
                if (ctxWaste && ctxWaste.getContext) {
                    if (this.charts.globalWaste) this.charts.globalWaste.destroy();
                    this.charts.globalWaste = new Chart(ctxWaste.getContext('2d'), {
                        type: 'doughnut',
                        data: { labels: ['CNC', '3D'], datasets: [{ data: [cncTotal, print3dTotal], backgroundColor: ['#f97316', '#3b82f6'], borderWidth: 0 }] },
                        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom', labels: { color: '#8b949e' } } } }
                    });
                }
            } catch(e) { console.error('Error rendering global charts:', e); }
        },
        
        renderCNCCharts() {
            try {
                const cncOEE = this.metrics?.oee_cnc || 0;
                
                const ctxGauge = document.getElementById('cncGaugeChart');
                if (ctxGauge && ctxGauge.getContext) {
                    if (this.charts.cncGauge) this.charts.cncGauge.destroy();
                    this.charts.cncGauge = new Chart(ctxGauge.getContext('2d'), {
                        type: 'doughnut',
                        data: { labels: ['OEE', ''], datasets: [{ data: [cncOEE, 100 - cncOEE], backgroundColor: ['#f97316', '#21262d'], borderWidth: 0 }] },
                        options: { cutout: '65%', plugins: { legend: { display: false }, tooltip: { enabled: false } } }
                    });
                }
                
                const cncWaste = this.metrics?.waste?.cnc || [];
                const ctxWaste = document.getElementById('cncWasteChart');
                if (ctxWaste && ctxWaste.getContext) {
                    if (this.charts.cncWaste) this.charts.cncWaste.destroy();
                    this.charts.cncWaste = new Chart(ctxWaste.getContext('2d'), {
                        type: 'doughnut',
                        data: { labels: cncWaste.map(w => w.material), datasets: [{ data: cncWaste.map(w => w.kg), backgroundColor: ['#94a3b8', '#a97142'], borderWidth: 0 }] },
                        options: { plugins: { legend: { position: 'bottom', labels: { color: '#8b949e', font: { size: 9 } } } } }
                    });
                }
                
                const cncMachines = this.metrics?.machines?.cnc || [];
                const ctxBar = document.getElementById('cncBarChart');
                if (ctxBar && ctxBar.getContext) {
                    if (this.charts.cncBar) this.charts.cncBar.destroy();
                    this.charts.cncBar = new Chart(ctxBar.getContext('2d'), {
                        type: 'bar',
                        data: { labels: cncMachines.map(m => m.name), datasets: [{ data: cncMachines.map(m => m.oee), backgroundColor: cncMachines.map(m => m.oee >= 90 ? '#3fb950' : m.oee >= 80 ? '#f97316' : '#f85149'), borderRadius: 4 }] },
                        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { min: 0, max: 100, ticks: { color: '#8b949e', font: { size: 8 } }, grid: { color: '#30363d' } }, x: { ticks: { color: '#8b949e', font: { size: 8 } }, grid: { display: false } } } }
                    });
                }
            } catch(e) { console.error('Error rendering CNC charts:', e); }
        },
        
        render3DCharts() {
            try {
                const print3dOEE = this.metrics?.oee_3d || 0;
                
                const ctxGauge = document.getElementById('print3dGaugeChart');
                if (ctxGauge && ctxGauge.getContext) {
                    if (this.charts.print3dGauge) this.charts.print3dGauge.destroy();
                    this.charts.print3dGauge = new Chart(ctxGauge.getContext('2d'), {
                        type: 'doughnut',
                        data: { labels: ['OEE', ''], datasets: [{ data: [print3dOEE, 100 - print3dOEE], backgroundColor: ['#3b82f6', '#21262d'], borderWidth: 0 }] },
                        options: { cutout: '65%', plugins: { legend: { display: false }, tooltip: { enabled: false } } }
                    });
                }
                
                const print3dWaste = this.metrics?.waste?.['3d'] || [];
                const ctxWaste = document.getElementById('print3dWasteChart');
                if (ctxWaste && ctxWaste.getContext) {
                    if (this.charts.print3dWaste) this.charts.print3dWaste.destroy();
                    this.charts.print3dWaste = new Chart(ctxWaste.getContext('2d'), {
                        type: 'doughnut',
                        data: { labels: print3dWaste.map(w => w.material), datasets: [{ data: print3dWaste.map(w => w.kg), backgroundColor: ['#22c55e', '#eab308', '#ef4444', '#a855f7'], borderWidth: 0 }] },
                        options: { plugins: { legend: { position: 'bottom', labels: { color: '#8b949e', font: { size: 9 } } } } }
                    });
                }
                
                const print3dMachines = this.metrics?.machines?.['3d'] || [];
                const ctxBar = document.getElementById('print3dBarChart');
                if (ctxBar && ctxBar.getContext) {
                    if (this.charts.print3dBar) this.charts.print3dBar.destroy();
                    this.charts.print3dBar = new Chart(ctxBar.getContext('2d'), {
                        type: 'bar',
                        data: { labels: print3dMachines.map(m => m.name), datasets: [{ data: print3dMachines.map(m => m.oee), backgroundColor: print3dMachines.map(m => m.oee >= 90 ? '#3fb950' : m.oee >= 80 ? '#3b82f6' : '#f85149'), borderRadius: 4 }] },
                        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } }, scales: { y: { min: 0, max: 100, ticks: { color: '#8b949e', font: { size: 8 } }, grid: { color: '#30363d' } }, x: { ticks: { color: '#8b949e', font: { size: 8 } }, grid: { display: false } } } }
                    });
                }
            } catch(e) { console.error('Error rendering 3D charts:', e); }
        }
    };
}