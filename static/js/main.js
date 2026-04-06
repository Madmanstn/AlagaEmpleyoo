// AlagaEmpleyo - Main JS
console.log('AlagaEmpleyo loaded.');


// Set progress bar widths from data attributes
document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.progress-bar[data-width]').forEach(function (bar) {
        bar.style.width = bar.getAttribute('data-width') + '%';
    });
});