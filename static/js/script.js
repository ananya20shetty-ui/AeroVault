document.addEventListener("DOMContentLoaded", function () {
    if (window.AOS) AOS.init({ duration: 900, once: true });
    initClock();
    initFaq();
    initSeatSelection();
    initCharts();
    initMobileMenu();
});

function initClock() {
    const clock = document.getElementById("dashboardClock");
    if (!clock) return;
    const updateTime = () => {
        const now = new Date();
        clock.textContent = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    };
    updateTime();
    setInterval(updateTime, 1000);
}

function initFaq() {
    document.querySelectorAll('.faq-toggle').forEach((button) => {
        button.addEventListener('click', () => {
            const panel = button.nextElementSibling;
            const open = panel.style.display === 'block';
            document.querySelectorAll('.faq-content').forEach((item) => item.style.display = 'none');
            panel.style.display = open ? 'none' : 'block';
        });
    });
}

function initSeatSelection() {
    const seatMap = document.getElementById('seatMap');
    const seatInput = document.getElementById('selectedSeat');
    if (!seatMap || !seatInput) return;
    const reserved = JSON.parse(seatMap.dataset.reserved || '[]');
    seatMap.querySelectorAll('.seat').forEach((seat) => {
        const value = seat.dataset.seat;
        if (reserved.includes(value)) {
            seat.classList.add('disabled');
            seat.disabled = true;
            seat.innerHTML = '<i class="fa-solid fa-user-slash"></i>';
        }
        seat.addEventListener('click', () => {
            seatMap.querySelectorAll('.seat').forEach((el) => el.classList.remove('selected'));
            seat.classList.add('selected');
            seatInput.value = value;
        });
    });
}

function initCharts() {
    if (document.getElementById('activityChart')) {
        const ctx = document.getElementById('activityChart').getContext('2d');
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                datasets: [{ label: 'Bookings', data: [12, 18, 14, 22, 28, 24, 30], borderColor: '#00d4ff', backgroundColor: 'rgba(0,212,255,0.2)', borderWidth: 3, tension: 0.35 }]
            },
            options: { responsive: true, plugins: { legend: { display: false } }, scales: { x: { grid: { color: 'rgba(255,255,255,0.08)' }, ticks: { color: '#cbd5e1' } }, y: { grid: { color: 'rgba(255,255,255,0.08)' }, ticks: { color: '#cbd5e1' } } } }
        });
    }
    if (document.getElementById('occupancyChart')) {
        const ctx = document.getElementById('occupancyChart').getContext('2d');
        new Chart(ctx, {
            type: 'doughnut',
            data: { labels: ['Occupied', 'Available'], datasets: [{ data: [74, 26], backgroundColor: ['#0a66ff', '#15203b'], borderWidth: 0 }] },
            options: { responsive: true, plugins: { legend: { position: 'bottom', labels: { color: '#cbd5e1' } } } }
        });
    }
    if (window.adminData && document.getElementById('routeChart')) {
        const labels = window.adminData.topRoutes.map((route) => `${route.origin_airport}→${route.destination_airport}`);
        const values = window.adminData.topRoutes.map((route) => route.count);
        const ctx = document.getElementById('routeChart').getContext('2d');
        new Chart(ctx, {
            type: 'bar',
            data: { labels, datasets: [{ label: 'Bookings', data: values, backgroundColor: '#00d4ff', borderRadius: 14, maxBarThickness: 30 }] },
            options: { responsive: true, plugins: { legend: { display: false } }, scales: { x: { ticks: { color: '#cbd5e1' }, grid: { display: false } }, y: { ticks: { color: '#cbd5e1' }, grid: { color: 'rgba(255,255,255,0.08)' } } } }
        });
    }
}

function initMobileMenu() {
    const toggle = document.getElementById('mobileMenuToggle');
    if (!toggle) return;
    toggle.addEventListener('click', () => {
        document.querySelector('nav .menu')?.classList.toggle('hidden');
    });
}
