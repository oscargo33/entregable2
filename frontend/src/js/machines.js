const API_URL = window.location.port === '3001'
    ? `${window.location.protocol}//${window.location.hostname}:8080`
    : '';

const MATERIAL_COSTS = {
    "Aluminio 6061": 220,
    "Madera MDF": 25,
    "Madera Solida": 45,
    "Acrilico": 180,
    "PLA": 400,
    "PETG": 500,
    "ABS": 420,
    "TPU": 600
};

function machinesPage() {
    return {
        machines: null,
        filteredMachines: [],
        selectedMachine: null,
        machineOrders: [],
        filterType: 'all',
        filterStatus: 'all',
        charts: {},
        
        async init() {
            await this.fetchMachines();
        },
        
        async fetchMachines() {
            try {
                const response = await fetch(`${API_URL}/api/machines`);
                this.machines = await response.json();
                this.filterMachines();
            } catch (error) {
                console.error('Error fetching machines:', error);
            }
        },
        
        filterMachines() {
            this.filteredMachines = this.machines.filter(m => {
                const typeMatch = this.filterType === 'all' || m.type === this.filterType;
                const statusMatch = this.filterStatus === 'all' || m.status === this.filterStatus;
                return typeMatch && statusMatch;
            });
        },
        
        get totalWasteKg() {
            if (!this.machines) return 0;
            return this.machines.reduce((sum, m) => sum + m.total_waste_kg, 0).toFixed(1);
        },
        
        get totalWasteCost() {
            if (!this.machines) return 0;
            return Math.round(this.machines.reduce((sum, m) => sum + m.total_waste_cost, 0));
        },
        
        get totalOrders() {
            if (!this.machines) return 0;
            return this.machines.reduce((sum, m) => sum + m.orders_count, 0);
        },
        
        getMaterialCost(materialName) {
            return MATERIAL_COSTS[materialName] || 100;
        },
        
        async selectMachine(machine) {
            this.selectedMachine = machine;
            await this.fetchMachineOrders(machine.id);
            this.$nextTick(() => {
                setTimeout(() => this.renderDetailCharts(), 100);
            });
        },
        
        async fetchMachineOrders(machineId) {
            try {
                const response = await fetch(`${API_URL}/api/machines/${machineId}`);
                const data = await response.json();
                this.machineOrders = data.orders || [];
            } catch (error) {
                console.error('Error fetching machine orders:', error);
                this.machineOrders = [];
            }
        },
        
        renderDetailCharts() {
            if (!this.selectedMachine) return;
            
            this.renderWasteByMaterialChart();
            this.renderCostByMaterialChart();
        },
        
        renderWasteByMaterialChart() {
            const ctx = document.getElementById('wasteByMaterialChart');
            if (!ctx) return;
            
            if (this.charts.wasteByMaterial) {
                this.charts.wasteByMaterial.destroy();
            }
            
            const wasteData = this.selectedMachine.waste_by_material || [];
            const colors = ['#f97316', '#3b82f6', '#22c55e', '#eab308', '#ef4444', '#a855f7', '#ec4899', '#14b8a6'];
            
            this.charts.wasteByMaterial = new Chart(ctx.getContext('2d'), {
                type: 'bar',
                data: {
                    labels: wasteData.map(w => w.material),
                    datasets: [{
                        label: 'Desperdicio (kg)',
                        data: wasteData.map(w => w.kg),
                        backgroundColor: colors.slice(0, wasteData.length),
                        borderRadius: 6
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { ticks: { color: '#8b949e' }, grid: { color: '#30363d' } },
                        x: { ticks: { color: '#8b949e' }, grid: { display: false } }
                    }
                }
            });
        },
        
        renderCostByMaterialChart() {
            const ctx = document.getElementById('costByMaterialChart');
            if (!ctx) return;
            
            if (this.charts.costByMaterial) {
                this.charts.costByMaterial.destroy();
            }
            
            const wasteData = this.selectedMachine.waste_by_material || [];
            const colors = ['#f97316', '#3b82f6', '#22c55e', '#eab308', '#ef4444', '#a855f7', '#ec4899', '#14b8a6'];
            
            this.charts.costByMaterial = new Chart(ctx.getContext('2d'), {
                type: 'doughnut',
                data: {
                    labels: wasteData.map(w => w.material),
                    datasets: [{
                        data: wasteData.map(w => w.cost),
                        backgroundColor: colors.slice(0, wasteData.length),
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { position: 'bottom', labels: { color: '#8b949e' } }
                    }
                }
            });
        }
    };
}