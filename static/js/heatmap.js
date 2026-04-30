document.addEventListener('DOMContentLoaded', function() {
    const heatmapContainer = document.getElementById('heatmap-container');
    if (!heatmapContainer) return;
    
    const username = heatmapContainer.dataset.username;
    
    fetch(`/api/heatmap/${username}/`)
        .then(response => response.json())
        .then(data => {
            renderHeatmap(data, heatmapContainer);
        })
        .catch(error => {
            console.error('Error fetching heatmap data:', error);
            heatmapContainer.innerHTML = '<p style="color:var(--text-muted);font-size:13px;">Unable to load heatmap data.</p>';
        });
        
    function renderHeatmap(data, container) {
        const today = new Date();
        const start = new Date();
        start.setDate(today.getDate() - 364);
        // Align to start of week (Sunday)
        start.setDate(start.getDate() - start.getDay());

        let months = [];
        let tempDate = new Date(start);
        for (let i = 0; i < 52; i++) {
            const monthName = tempDate.toLocaleString('default', { month: 'short' });
            if (!months.includes(monthName)) months.push(monthName);
            tempDate.setDate(tempDate.getDate() + 7);
        }

        let html = `
            <div style="display:flex; flex-direction:column; align-items:center; width:100%; overflow-x: auto; padding: 20px;">
                <div style="display:flex; width:100%; justify-content:space-between; margin-bottom:8px; font-size:11px; color:var(--text-muted); padding-left:35px; min-width: 750px;">
                    ${months.map(m => `<span style="width: 50px;">${m}</span>`).join('')}
                </div>
                <div style="display:flex; gap:8px; min-width: 750px;">
                    <div style="display:flex; flex-direction:column; justify-content:space-between; font-size:10px; color:var(--text-muted); padding: 5px 0; height: 105px; width: 25px;">
                        <span>Sun</span><span>Tue</span><span>Thu</span><span>Sat</span>
                    </div>
                    <div style="display:flex; gap:4px; flex:1;">
        `;

        let gridDate = new Date(start);
        for (let w = 0; w < 53; w++) {
            html += '<div style="display:flex; flex-direction:column; gap:4px;">';
            for (let d = 0; d < 7; d++) {
                const dateStr = gridDate.toISOString().split('T')[0];
                const dayData = data[dateStr] || {hours: 0, reasons: []};
                const hours = dayData.hours;
                const reasonsStr = dayData.reasons.length > 0 ? `\n- ${dayData.reasons.join('\n- ')}` : '';
                
                let color = 'var(--border-muted)';
                if (hours > 0) {
                    if (hours <= 2) color = 'rgba(155, 89, 182, 0.2)';
                    else if (hours <= 5) color = 'rgba(155, 89, 182, 0.4)';
                    else if (hours <= 8) color = 'rgba(155, 89, 182, 0.7)';
                    else color = 'var(--accent)';
                }
                
                const isFuture = gridDate > today;
                const opacity = isFuture ? 0 : 1;

                html += `<div title="${dateStr}: ${hours}h ${reasonsStr}" style="width:11px; height:11px; border-radius:2px; background:${color}; opacity:${opacity}; cursor:pointer; border: 1px solid rgba(255,255,255,0.05);" onmouseover="this.style.outline='1px solid var(--accent)'" onmouseout="this.style.outline='none'"></div>`;
                
                gridDate.setDate(gridDate.getDate() + 1);
            }
            html += '</div>';
        }

        html += '</div></div>'; // end grid and wrapper
        
        // Legend
        html += `
            <div style="display:flex; justify-content:flex-end; align-items:center; gap:6px; font-size:11px; color:var(--text-muted); margin-top:16px; width:100%; padding-right: 20px;">
                <span>Less</span>
                <div style="width:11px; height:11px; border-radius:2px; background:var(--border-muted); border:1px solid rgba(255,255,255,0.05);"></div>
                <div style="width:11px; height:11px; border-radius:2px; background:rgba(155, 89, 182, 0.2); border:1px solid rgba(255,255,255,0.05);"></div>
                <div style="width:11px; height:11px; border-radius:2px; background:rgba(155, 89, 182, 0.4); border:1px solid rgba(255,255,255,0.05);"></div>
                <div style="width:11px; height:11px; border-radius:2px; background:rgba(155, 89, 182, 0.7); border:1px solid rgba(255,255,255,0.05);"></div>
                <div style="width:11px; height:11px; border-radius:2px; background:var(--accent); border:1px solid rgba(255,255,255,0.05);"></div>
                <span>More</span>
            </div>
        </div>`;

        container.innerHTML = html;
        container.style.display = 'block';
    }
});
