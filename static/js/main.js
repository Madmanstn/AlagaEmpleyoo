// AlagaEmpleyo - Main JS
console.log('AlagaEmpleyo loaded.');


// ═══════════════════════════════════════════════
// AlagaEmpleyo - Main JavaScript
// Construction HR Management System
// ═══════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', function () {
    // Progress bars
    document.querySelectorAll('.progress-bar[data-width]').forEach(function (bar) {
        var width = bar.getAttribute('data-width');
        if (width) bar.style.width = parseFloat(width) + '%';
    });

    // Auto dismiss alerts
    setTimeout(function () {
        document.querySelectorAll('.alert-dismissible').forEach(function (alert) {
            try {
                var bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            } catch (e) {}
        });
    }, 4000);

    // ✅ Initialize all charts
    initAttendanceChart();
    initPerformanceChart();
    initWorkloadChart();  // ← make sure this is here
});


// ─── REAL TIME CLOCK ──────────────────────────────
function updateClock() {
    var el = document.getElementById('current-datetime');
    if (el) {
        var now = new Date();
        var options = {
            weekday: 'long',
            year: 'numeric',
            month: 'long',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
            second: '2-digit'
        };
        el.textContent = now.toLocaleDateString('en-PH', options);
    }
}

if (document.getElementById('current-datetime')) {
    updateClock();
    setInterval(updateClock, 1000);
}


// ─── ATTENDANCE CHART ─────────────────────────────
function initAttendanceChart() {
    var canvas = document.getElementById('attendanceChart');
    if (!canvas) return;

    var present = parseInt(canvas.getAttribute('data-present') || 0);
    var late = parseInt(canvas.getAttribute('data-late') || 0);
    var absent = parseInt(canvas.getAttribute('data-absent') || 0);
    var onLeave = parseInt(canvas.getAttribute('data-onleave') || 0);

    var ctx = canvas.getContext('2d');
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Present', 'Late', 'Absent', 'On Leave'],
            datasets: [{
                data: [present, late, absent, onLeave],
                backgroundColor: [
                    '#198754',  // green - present
                    '#ffc107',  // yellow - late
                    '#dc3545',  // red - absent
                    '#0dcaf0',  // blue - on leave
                ],
                borderWidth: 2,
                borderColor: '#fff',
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        font: { size: 12 },
                        padding: 15,
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            var total = context.dataset.data.reduce(
                                function(a, b) { return a + b; }, 0
                            );
                            var value = context.parsed;
                            var percent = total > 0
                                ? Math.round((value / total) * 100)
                                : 0;
                            return context.label + ': ' + value
                                + ' (' + percent + '%)';
                        }
                    }
                }
            }
        }
    });
}


// ─── PERFORMANCE CHART ────────────────────────────
function initPerformanceChart() {
    var canvas = document.getElementById('performanceChart');
    if (!canvas) return;

    var labels = JSON.parse(canvas.getAttribute('data-labels') || '[]');
    var scores = JSON.parse(canvas.getAttribute('data-scores') || '[]');

    var ctx = canvas.getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Performance Score',
                data: scores,
                backgroundColor: 'rgba(255, 193, 7, 0.7)',
                borderColor: '#ffc107',
                borderWidth: 2,
                borderRadius: 6,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 10,
                    ticks: {
                        stepSize: 2,
                        font: { size: 11 }
                    },
                    grid: {
                        color: 'rgba(0,0,0,0.05)'
                    }
                },
                x: {
                    ticks: { font: { size: 11 } },
                    grid: { display: false }
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return 'Score: ' + context.parsed.y + '/10';
                        }
                    }
                }
            }
        }
    });
}


// ─── WORKLOAD CHART ───────────────────────────────
function initWorkloadChart() {
    var canvas = document.getElementById('workloadChart');
    if (!canvas) return;

    var labels = JSON.parse(canvas.getAttribute('data-labels') || '[]');
    var hours = JSON.parse(canvas.getAttribute('data-hours') || '[]');

    var total = hours.reduce(function(a, b) { return a + b; }, 0);

    if (total === 0 || labels.length === 0) {
        canvas.parentElement.innerHTML =
            '<div class="text-center py-4 text-muted">' +
            '<i class="bi bi-people" style="font-size:2rem;opacity:0.3;"></i>' +
            '<p class="mt-2 mb-0" style="font-size:13px;">No active assignments yet</p>' +
            '</div>';
        return;
    }

    // ✅ Destroy existing chart if any
    if (window.workloadChartInstance) {
        window.workloadChartInstance.destroy();
    }

    var ctx = canvas.getContext('2d');
    window.workloadChartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Active Projects',
                data: hours,
                backgroundColor: [
                    '#4fc3f7',
                    '#4fc3f7',
                    '#ff7043',
                    '#4fc3f7',
                    '#ff7043',
                    '#4fc3f7',
                    '#4fc3f7',
                ],
                borderColor: [
                    '#0288d1',
                    '#0288d1',
                    '#e64a19',
                    '#0288d1',
                    '#e64a19',
                    '#0288d1',
                    '#0288d1',
                ],
                borderWidth: 2,
                borderRadius: 4,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: {
                duration: 800,
            },
            scales: {
                y: {
                    beginAtZero: true,
                    min: 0,
                    max: Math.max.apply(null, hours) + 1,
                    ticks: {
                        stepSize: 1,
                        font: { size: 11 },
                        callback: function(value) {
                            if (Number.isInteger(value)) return value;
                        }
                    },
                    grid: {
                        color: 'rgba(0,0,0,0.05)'
                    }
                },
                x: {
                    ticks: {
                        font: { size: 10 },
                        maxRotation: 45,
                    },
                    grid: { display: false }
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.parsed.y + ' project(s)';
                        }
                    }
                }
            }
        }
    });
}

console.log('✅ AlagaEmpleyo JS loaded.');