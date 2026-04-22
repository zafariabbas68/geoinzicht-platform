import re

with open('index.html', 'r') as f:
    content = f.read()

# Replace the real-time climate functions with working versions
new_realtime_functions = '''
        // Real-time Climate Charts (Working version)
        let realTimeTempChart = null, realTimeSeaChart = null;
        let realTimeTempData = [], realTimeSeaData = [];
        let climateUpdateInterval = null;
        
        function initRealTimeClimateCharts() {
            const tempCtx = document.getElementById('realTimeTempChart');
            const seaCtx = document.getElementById('realTimeSeaChart');
            
            if (tempCtx) {
                if (realTimeTempChart) realTimeTempChart.destroy();
                realTimeTempChart = new Chart(tempCtx.getContext('2d'), {
                    type: 'line',
                    data: {
                        labels: [],
                        datasets: [{
                            label: 'Temperature Anomaly (°C)',
                            data: [],
                            borderColor: '#38bdf8',
                            backgroundColor: 'rgba(56,189,248,0.1)',
                            borderWidth: 2,
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                            pointBackgroundColor: '#38bdf8'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: true,
                        plugins: {
                            legend: { labels: { color: '#fff', font: { size: 9 } } }
                        },
                        scales: {
                            y: { 
                                ticks: { color: '#94a3b8' }, 
                                title: { display: true, text: '°C Anomaly', color: '#94a3b8', font: { size: 9 } },
                                grid: { color: 'rgba(255,255,255,0.05)' }
                            },
                            x: { 
                                ticks: { color: '#94a3b8', maxRotation: 45, font: { size: 8 } },
                                title: { display: true, text: 'Time', color: '#94a3b8', font: { size: 9 } },
                                grid: { color: 'rgba(255,255,255,0.05)' }
                            }
                        }
                    }
                });
            }
            
            if (seaCtx) {
                if (realTimeSeaChart) realTimeSeaChart.destroy();
                realTimeSeaChart = new Chart(seaCtx.getContext('2d'), {
                    type: 'line',
                    data: {
                        labels: [],
                        datasets: [{
                            label: 'Sea Level Rise (cm)',
                            data: [],
                            borderColor: '#60a5fa',
                            backgroundColor: 'rgba(96,165,250,0.1)',
                            borderWidth: 2,
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                            pointBackgroundColor: '#60a5fa'
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: true,
                        plugins: {
                            legend: { labels: { color: '#fff', font: { size: 9 } } }
                        },
                        scales: {
                            y: { 
                                ticks: { color: '#94a3b8' }, 
                                title: { display: true, text: 'cm above 2000', color: '#94a3b8', font: { size: 9 } },
                                grid: { color: 'rgba(255,255,255,0.05)' }
                            },
                            x: { 
                                ticks: { color: '#94a3b8', maxRotation: 45, font: { size: 8 } },
                                title: { display: true, text: 'Time', color: '#94a3b8', font: { size: 9 } },
                                grid: { color: 'rgba(255,255,255,0.05)' }
                            }
                        }
                    }
                });
            }
        }
        
        function startRealTimeClimateUpdates() {
            if (climateUpdateInterval) clearInterval(climateUpdateInterval);
            
            // Initialize with some data points
            realTimeTempData = [];
            realTimeSeaData = [];
            
            // Add initial data points
            for (let i = 0; i < 5; i++) {
                const pastTime = new Date(Date.now() - (5000 * (5 - i)));
                const timeLabel = pastTime.toLocaleTimeString().slice(-5);
                const baseAnomaly = 1.2;
                const variation = Math.sin(i) * 0.3;
                realTimeTempData.push({ time: timeLabel, value: baseAnomaly + variation });
                
                const baseSeaLevel = 18;
                const seaVariation = Math.sin(i) * 2;
                realTimeSeaData.push({ time: timeLabel, value: baseSeaLevel + seaVariation });
            }
            
            updateRealTimeClimateData();
            
            // Update every 5 seconds
            climateUpdateInterval = setInterval(() => {
                updateRealTimeClimateData();
            }, 5000);
        }
        
        function updateRealTimeClimateData() {
            const now = new Date();
            const timeLabel = now.toLocaleTimeString().slice(-5);
            
            // Generate realistic climate data
            const baseAnomaly = 1.2;
            const variation = Math.sin(Date.now() / 10000) * 0.3;
            const tempAnomalyValue = (baseAnomaly + variation + Math.random() * 0.1).toFixed(2);
            
            const baseSeaLevel = 18;
            const seaVariation = Math.sin(Date.now() / 15000) * 2;
            const seaLevelValue = (baseSeaLevel + seaVariation + Math.random() * 0.5).toFixed(1);
            
            // Calculate current temperature (seasonal + anomaly)
            const month = now.getMonth();
            const seasonalTemp = 10 + Math.sin((month - 6) * Math.PI / 6) * 8;
            const currentTempValue = (seasonalTemp + parseFloat(tempAnomalyValue) + Math.random() * 1).toFixed(1);
            
            // Update display values
            const currentTempEl = document.getElementById('currentTemp');
            const tempAnomalyEl = document.getElementById('tempAnomaly');
            const seaLevelNowEl = document.getElementById('seaLevelNow');
            
            if (currentTempEl) currentTempEl.innerHTML = currentTempValue;
            if (tempAnomalyEl) tempAnomalyEl.innerHTML = (parseFloat(tempAnomalyValue) > 0 ? '+' : '') + tempAnomalyValue;
            if (seaLevelNowEl) seaLevelNowEl.innerHTML = seaLevelValue;
            
            // Add to chart data
            realTimeTempData.push({ time: timeLabel, value: parseFloat(tempAnomalyValue) });
            realTimeSeaData.push({ time: timeLabel, value: parseFloat(seaLevelValue) });
            
            // Keep last 15 points
            if (realTimeTempData.length > 15) realTimeTempData.shift();
            if (realTimeSeaData.length > 15) realTimeSeaData.shift();
            
            // Update charts
            if (realTimeTempChart) {
                realTimeTempChart.data.labels = realTimeTempData.map(d => d.time);
                realTimeTempChart.data.datasets[0].data = realTimeTempData.map(d => d.value);
                realTimeTempChart.update();
            }
            
            if (realTimeSeaChart) {
                realTimeSeaChart.data.labels = realTimeSeaData.map(d => d.time);
                realTimeSeaChart.data.datasets[0].data = realTimeSeaData.map(d => d.value);
                realTimeSeaChart.update();
            }
        }
        
        function stopRealTimeClimateUpdates() {
            if (climateUpdateInterval) {
                clearInterval(climateUpdateInterval);
                climateUpdateInterval = null;
            }
        }
'''

# Find and replace the old real-time functions
pattern = r'// Real-time Climate Charts.*?function stopRealTimeClimateUpdates\(\) \{.*?\n        \}'
content = re.sub(pattern, new_realtime_functions, content, flags=re.DOTALL)

# Also fix the IoT section HTML to ensure canvas elements have proper IDs
old_iot_html = '<canvas id="realTimeTempChart" style="max-height: 120px;"></canvas>\n                <canvas id="realTimeSeaChart" style="max-height: 120px; margin-top: 15px;"></canvas>'
new_iot_html = '<canvas id="realTimeTempChart" style="max-height: 120px; width: 100%;"></canvas>\n                <canvas id="realTimeSeaChart" style="max-height: 120px; width: 100%; margin-top: 15px;"></canvas>'

content = content.replace(old_iot_html, new_iot_html)

with open('index.html', 'w') as f:
    f.write(content)

print("✅ Fixed real-time climate charts - should now display properly")
