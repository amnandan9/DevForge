/**
 * DevForge Heatmap System v1.2
 * Handles multiple heatmap instances and responsive rendering.
 */

function initHeatmaps() {
    const containers = document.querySelectorAll('.df-heatmap-container');
    
    containers.forEach(container => {
        const username = container.dataset.username;
        if (!username) return;

        // Show loading state
        container.innerHTML = '<p style="color:var(--text-muted);font-size:12px;text-align:center;width:100%;">Loading activity graph...</p>';

        fetch(`/api/heatmap/${username}/`)
            .then(response => {
                if (!response.ok) throw new Error('Network response was not ok');
                return response.json();
            })
            .then(data => {
                renderHeatmap(data, container);
            })
            .catch(error => {
                console.error('Error fetching heatmap data:', error);
                container.innerHTML = '<p style="color:var(--text-muted);font-size:12px;text-align:center;width:100%;">Unable to load activity.</p>';
            });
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
            <div style="display:flex; flex-direction:column; align-items:center; width:100%; overflow-x: auto; padding: 10px 0;">
                <div style="display:flex; width:100%; justify-content:space-between; margin-bottom:8px; font-size:10px; color:var(--text-muted); padding-left:30px; min-width: 720px;">
                    ${months.map(m => `<span style="width: 45px;">${m}</span>`).join('')}
                </div>
                <div style="display:flex; gap:6px; min-width: 720px;">
                    <div style="display:flex; flex-direction:column; justify-content:space-between; font-size:9px; color:var(--text-muted); padding: 4px 0; height: 95px; width: 20px;">
                        <span>Sun</span><span>Tue</span><span>Thu</span><span>Sat</span>
                    </div>
                    <div style="display:flex; gap:3px; flex:1;">
        `;

        let gridDate = new Date(start);
        for (let w = 0; w < 53; w++) {
            html += '<div style="display:flex; flex-direction:column; gap:3px;">';
            for (let d = 0; d < 7; d++) {
                const dateStr = gridDate.toISOString().split('T')[0];
                const dayData = data[dateStr] || {hours: 0, reasons: []};
                const hours = dayData.hours;
                
                // Truncate reasons for tooltip
                const reasonsList = dayData.reasons.length > 0 ? dayData.reasons.slice(0, 5) : [];
                const reasonsStr = reasonsList.length > 0 ? `\n- ${reasonsList.join('\n- ')}${dayData.reasons.length > 5 ? '\n...and more' : ''}` : '';
                
                let color = 'var(--border-muted)';
                if (hours > 0) {
                    if (hours <= 2) color = 'rgba(155, 89, 182, 0.2)';
                    else if (hours <= 5) color = 'rgba(155, 89, 182, 0.4)';
                    else if (hours <= 8) color = 'rgba(155, 89, 182, 0.7)';
                    else color = 'var(--accent)';
                }
                
                const isFuture = gridDate > today;
                const opacity = isFuture ? 0.1 : 1;

                html += `<div title="${dateStr}: ${hours.toFixed(1)}h ${reasonsStr}" style="width:10px; height:10px; border-radius:2px; background:${color}; opacity:${opacity}; cursor:pointer; border: 1px solid rgba(255,255,255,0.03);" onmouseover="this.style.outline='1px solid var(--accent)'" onmouseout="this.style.outline='none'"></div>`;
                
                gridDate.setDate(gridDate.getDate() + 1);
            }
            html += '</div>';
        }

        html += '</div></div>'; // end grid and wrapper
        
        // Legend
        html += `
            <div style="display:flex; justify-content:flex-end; align-items:center; gap:6px; font-size:10px; color:var(--text-muted); margin-top:12px; width:100%;">
                <span>Less</span>
                <div style="width:10px; height:10px; border-radius:2px; background:var(--border-muted);"></div>
                <div style="width:10px; height:10px; border-radius:2px; background:rgba(155, 89, 182, 0.2);"></div>
                <div style="width:10px; height:10px; border-radius:2px; background:rgba(155, 89, 182, 0.4);"></div>
                <div style="width:10px; height:10px; border-radius:2px; background:rgba(155, 89, 182, 0.7);"></div>
                <div style="width:10px; height:10px; border-radius:2px; background:var(--accent);"></div>
                <span>More</span>
            </div>
        </div>`;

        container.innerHTML = html;
        container.style.display = 'block';
    }
}

document.addEventListener('DOMContentLoaded', initHeatmaps);
