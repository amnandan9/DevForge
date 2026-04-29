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
            heatmapContainer.innerHTML = '<p style="color:var(--muted);font-size:13px;">Unable to load heatmap data.</p>';
        });
        
    function renderHeatmap(data, container) {
        // Simple 52-week grid
        const today = new Date();
        const weeks = 52;
        const daysInWeek = 7;
        
        let html = '<div style="display:flex; gap:3px; overflow-x:auto; padding-bottom:10px;">';
        
        // Start 52 weeks ago
        let currentDate = new Date(today);
        currentDate.setDate(today.getDate() - (weeks * 7) + 1);
        
        for (let w = 0; w < weeks; w++) {
            html += '<div style="display:flex; flex-direction:column; gap:3px;">';
            for (let d = 0; d < daysInWeek; d++) {
                if (currentDate > today) break;
                
                const dateStr = currentDate.toISOString().split('T')[0];
                const hours = data[dateStr] || 0;
                
                // Color logic based on hours
                let colorClass = 'bg-level-0';
                if (hours > 0 && hours <= 2) colorClass = 'bg-level-1';
                else if (hours > 2 && hours <= 5) colorClass = 'bg-level-2';
                else if (hours > 5 && hours <= 8) colorClass = 'bg-level-3';
                else if (hours > 8) colorClass = 'bg-level-4';
                
                // Construct color manually for simplicity without Tailwind
                let color = 'var(--surface2)';
                if (hours > 0 && hours <= 2) color = 'rgba(0, 212, 170, 0.3)';
                else if (hours > 2 && hours <= 5) color = 'rgba(0, 212, 170, 0.6)';
                else if (hours > 5 && hours <= 8) color = 'rgba(0, 212, 170, 0.8)';
                else if (hours > 8) color = 'var(--accent2)';
                
                html += `<div title="${dateStr}: ${hours} hours" style="width:12px; height:12px; border-radius:2px; background:${color};"></div>`;
                
                currentDate.setDate(currentDate.getDate() + 1);
            }
            html += '</div>';
        }
        
        html += '</div>';
        
        // Legend
        html += `
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:10px; font-size:11px; color:var(--muted);">
            <div>Past year of activity</div>
            <div style="display:flex; align-items:center; gap:4px;">
                <span>Less</span>
                <div style="width:12px; height:12px; border-radius:2px; background:var(--surface2);"></div>
                <div style="width:12px; height:12px; border-radius:2px; background:rgba(0, 212, 170, 0.3);"></div>
                <div style="width:12px; height:12px; border-radius:2px; background:rgba(0, 212, 170, 0.6);"></div>
                <div style="width:12px; height:12px; border-radius:2px; background:rgba(0, 212, 170, 0.8);"></div>
                <div style="width:12px; height:12px; border-radius:2px; background:var(--accent2);"></div>
                <span>More</span>
            </div>
        </div>`;
        
        container.innerHTML = html;
    }
});
