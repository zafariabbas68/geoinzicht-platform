import re

with open('index.html', 'r') as f:
    content = f.read()

# Ensure the IoT chart canvas has proper styling
old_iot_canvas = '<canvas id="iotChart"></canvas>'
new_iot_canvas = '<canvas id="iotChart" style="max-height: 120px; width: 100%; margin-top: 10px;"></canvas>'

content = content.replace(old_iot_canvas, new_iot_canvas)

# Fix updateIoTChart function
old_update_iot = '''function updateIoTChart() { const ctx=document.getElementById('iotChart'); if(!ctx) return; if(iotChart) iotChart.destroy(); if(iotData.length) iotChart=new Chart(ctx,{type:'line',data:{labels:iotData.map(d=>d.time),datasets:[{label:'Temp °C',data:iotData.map(d=>d.temp),borderColor:'#38bdf8',fill:true}]},options:{responsive:true,maintainAspectRatio:true}}); }'''

new_update_iot = '''function updateIoTChart() { 
            const ctx = document.getElementById('iotChart'); 
            if(!ctx) return; 
            if(iotChart) iotChart.destroy(); 
            if(iotData.length > 0) {
                iotChart = new Chart(ctx, {
                    type: 'line', 
                    data: {
                        labels: iotData.map(d => d.time), 
                        datasets: [{
                            label: 'Temperature (°C)', 
                            data: iotData.map(d => d.temp), 
                            borderColor: '#38bdf8', 
                            backgroundColor: 'rgba(56,189,248,0.1)',
                            borderWidth: 2,
                            fill: true, 
                            tension: 0.3,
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
                            y: { ticks: { color: '#94a3b8' }, title: { display: true, text: '°C', color: '#94a3b8', font: { size: 9 } } },
                            x: { ticks: { color: '#94a3b8', maxRotation: 45, font: { size: 8 } } }
                        }
                    }
                });
            }
        }'''

content = content.replace(old_update_iot, new_update_iot)

with open('index.html', 'w') as f:
    f.write(content)

print("✅ Fixed IoT chart display")
