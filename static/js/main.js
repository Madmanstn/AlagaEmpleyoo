// AlagaEmpleyo - Main JS
console.log('AlagaEmpleyo loaded.');


// ═══════════════════════════════════════════════
// AlagaEmpleyo - Main JavaScript
// Construction HR Management System
// ═══════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', function () {

    // ─── PROGRESS BARS ────────────────────────────
    document.querySelectorAll('.progress-bar[data-width]').forEach(function (bar) {
        var width = bar.getAttribute('data-width');
        if (width) {
            bar.style.width = parseFloat(width) + '%';
        }
    });

    // ─── AUTO DISMISS ALERTS ──────────────────────
    setTimeout(function () {
        document.querySelectorAll('.alert-dismissible').forEach(function (alert) {
            try {
                var bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            } catch (e) {}
        });
    }, 4000);

    // ─── CONFIRM BEFORE DELETE/REMOVE ─────────────
    document.querySelectorAll('[data-confirm]').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            var msg = this.getAttribute('data-confirm');
            if (!confirm(msg)) {
                e.preventDefault();
            }
        });
    });

    // ─── ACTIVE NAV HIGHLIGHT ─────────────────────
    var currentPath = window.location.pathname;
    document.querySelectorAll('.nav-item').forEach(function (item) {
        var href = item.getAttribute('href');
        if (href && href === currentPath) {
            item.classList.add('active');
        }
    });

    // ─── DASHBOARD CHARTS ─────────────────────────
    initAttendanceChart();
    initPerformanceChart();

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

    // If all zeros, don't render
    var total = hours.reduce(function(a, b) { return a + b; }, 0);
    if (total === 0) {
        var parent = canvas.parentElement;
        parent.innerHTML = '<div class="empty-state"><i class="bi bi-people"></i><p>No active assignments yet</p></div>';
        return;
    }

    var ctx = canvas.getContext('2d');
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Active Assignments',
                data: hours,
                backgroundColor: hours.map(function(h) {
                    return h >= 3
                        ? 'rgba(220, 53, 69, 0.7)'
                        : 'rgba(13, 110, 253, 0.7)';
                }),
                borderColor: hours.map(function(h) {
                    return h >= 3 ? '#dc3545' : '#0d6efd';
                }),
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
                    ticks: {
                        stepSize: 1,
                        font: { size: 11 }
                    },
                    grid: { color: 'rgba(0,0,0,0.05)' }
                },
                x: {
                    ticks: { font: { size: 10 } },
                    grid: { display: false }
                }
            },
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            var h = context.parsed.y;
                            return h + ' active assignment(s)';
                        }
                    }
                }
            }
        }
    });
}

console.log('✅ AlagaEmpleyo JS loaded.');