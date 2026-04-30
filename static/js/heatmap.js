/**
 * DevForge Heatmap System v1.2
 * Handles multiple heatmap instances and responsive rendering.
 */

function initHeatmaps() {
    const containers = document.querySelectorAll('.df-heatmap-container');
    
    containers.forEach(container => {
        if (container.dataset.heatmapLoaded) return;
        
        const username = container.dataset.username;
        if (!username) return;

        container.dataset.heatmapLoaded = "true";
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
            <div style="display:flex; flex-direction:column; align-items:center; width:100%; overflow-x: auto; padding: 16px 0;">
                <div style="display:flex; width:100%; justify-content:space-between; margin-bottom:12px; font-size:10px; color:var(--text-muted); padding-left:35px; min-width: 750px;">
                    ${months.map(m => `<span style="width: 50px; text-align:left;">${m}</span>`).join('')}
                </div>
                <div style="display:flex; gap:8px; min-width: 750px;">
                    <div style="display:flex; flex-direction:column; justify-content:space-between; font-size:10px; color:var(--text-muted); padding: 4px 0; height: 100px; width: 25px;">
                        <span>Sun</span><span>Tue</span><span>Thu</span><span>Sat</span>
                    </div>
                    <div style="display:flex; gap:3px; flex:1;">
        `;

        let gridDate = new Date(start);
        for (let w = 0; w < 53; w++) {
            html += '<div style="display:flex; flex-direction:column; gap:3px;">';
            for (let d = 0; d < 7; d++) {
                // Use local date parts to build YYYY-MM-DD to match backend exactly
                const y = gridDate.getFullYear();
                const m = String(gridDate.getMonth() + 1).padStart(2, '0');
                const day = String(gridDate.getDate()).padStart(2, '0');
                const dateStr = `${y}-${m}-${day}`;
                
                const dayData = data[dateStr] || {hours: 0, reasons: []};
                const hours = dayData.hours;
                
                // Aggregate reasons and filter out empty ones
                const uniqueReasons = [...new Set(dayData.reasons)].filter(r => r && r.trim() !== '');
                const reasonsList = uniqueReasons.slice(0, 5);
                const reasonsStr = reasonsList.length > 0 ? `\n\nWork done:\n- ${reasonsList.join('\n- ')}${uniqueReasons.length > 5 ? '\n...and more' : ''}` : '';
                
                let color = 'var(--border-muted)';
                if (hours > 0) {
                    if (hours <= 2) color = 'rgba(155, 89, 182, 0.25)';
                    else if (hours <= 5) color = 'rgba(155, 89, 182, 0.5)';
                    else if (hours <= 8) color = 'rgba(155, 89, 182, 0.8)';
                    else color = 'var(--accent)';
                }
                
                const isFuture = gridDate > today;
                const opacity = isFuture ? 0.1 : 1;

                html += `<div title="${dateStr}: ${hours.toFixed(1)}h logged${reasonsStr}" style="width:11px; height:11px; border-radius:2px; background:${color}; opacity:${opacity}; cursor:pointer; border: 1px solid rgba(255,255,255,0.05); transition: all 0.2s;" onmouseover="this.style.borderColor='var(--accent)'; this.style.transform='scale(1.2)';" onmouseout="this.style.borderColor='rgba(255,255,255,0.05)'; this.style.transform='scale(1)';"></div>`;
                
                gridDate.setDate(gridDate.getDate() + 1);
            }
            html += '</div>';
        }

        html += '</div></div>'; // end grid and wrapper
        
        // Legend and Info
        html += `
            <div style="display:flex; justify-content:space-between; align-items:center; font-size:10px; color:var(--text-muted); margin-top:16px; width:100%; min-width: 750px; padding-left:35px;">
                <div style="display:flex; align-items:center; gap:4px;">
                    <span>Learn how we count contributions</span>
                </div>
                <div style="display:flex; align-items:center; gap:6px;">
                    <span>Less</span>
                    <div style="width:11px; height:11px; border-radius:2px; background:var(--border-muted);"></div>
                    <div style="width:11px; height:11px; border-radius:2px; background:rgba(155, 89, 182, 0.25);"></div>
                    <div style="width:11px; height:11px; border-radius:2px; background:rgba(155, 89, 182, 0.5);"></div>
                    <div style="width:11px; height:11px; border-radius:2px; background:rgba(155, 89, 182, 0.8);"></div>
                    <div style="width:11px; height:11px; border-radius:2px; background:var(--accent);"></div>
                    <span>More</span>
                </div>
            </div>`;

        container.innerHTML = html;
        container.style.display = 'block';
    }
}

document.addEventListener('DOMContentLoaded', initHeatmaps);
