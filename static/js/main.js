// Back to top
const backBtn = document.getElementById('backToTop');
window.addEventListener('scroll', () => {
  backBtn && (backBtn.classList.toggle('visible', window.scrollY > 300));
});
backBtn && backBtn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

// Auto dismiss alerts
document.querySelectorAll('.custom-alert').forEach(a => {
  setTimeout(() => { const b = bootstrap.Alert.getOrCreateInstance(a); b && b.close(); }, 5000);
});

// Add to cart AJAX
document.querySelectorAll('.ajax-cart').forEach(form => {
  form.addEventListener('submit', async function(e) {
    e.preventDefault();
    const res = await fetch(this.action, {
      method: 'POST',
      body: new FormData(this),
      headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') }
    });
    const data = await res.json();
    if (data.success) {
      const count = document.getElementById('cart-count');
      if (count) count.textContent = data.cart_count;
      showToast(data.message, 'success');
    }
  });
});

// Wishlist AJAX
document.querySelectorAll('.wishlist-toggle').forEach(btn => {
  btn.addEventListener('click', async function(e) {
    e.preventDefault();
    const res = await fetch(this.dataset.url, {
      method: 'POST',
      headers: { 'X-Requested-With': 'XMLHttpRequest', 'X-CSRFToken': getCookie('csrftoken') }
    });
    const data = await res.json();
    if (data.success) {
      this.classList.toggle('active', data.added);
      this.querySelector('i').className = data.added ? 'bi bi-heart-fill' : 'bi bi-heart';
      showToast(data.message, 'success');
    }
  });
});

// Toast notification
function showToast(msg, type = 'success') {
  const wrap = document.createElement('div');
  wrap.className = `toast align-items-center text-bg-${type} border-0 show position-fixed bottom-0 end-0 m-3`;
  wrap.style.zIndex = 9999;
  wrap.setAttribute('role', 'alert');
  wrap.innerHTML = `<div class="d-flex"><div class="toast-body"><i class="bi bi-check-circle-fill me-2"></i>${msg}</div><button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div>`;
  document.body.appendChild(wrap);
  setTimeout(() => wrap.remove(), 3500);
}

// CSRF token helper
function getCookie(name) {
  let val = null;
  document.cookie.split(';').forEach(c => {
    c = c.trim();
    if (c.startsWith(name + '=')) val = decodeURIComponent(c.slice(name.length + 1));
  });
  return val;
}

// Quantity input controls
document.querySelectorAll('.qty-minus').forEach(btn => {
  btn.addEventListener('click', function() {
    const inp = this.parentNode.querySelector('.qty-input');
    if (inp && parseInt(inp.value) > 1) inp.value = parseInt(inp.value) - 1;
  });
});
document.querySelectorAll('.qty-plus').forEach(btn => {
  btn.addEventListener('click', function() {
    const inp = this.parentNode.querySelector('.qty-input');
    if (inp) inp.value = parseInt(inp.value) + 1;
  });
});

// Star rating UI
document.querySelectorAll('.star-select').forEach(wrap => {
  const stars = wrap.querySelectorAll('i');
  const input = wrap.parentNode.querySelector('input[name="rating"]') || document.querySelector('select[name="rating"]');
  stars.forEach((star, i) => {
    star.addEventListener('mouseover', () => stars.forEach((s, j) => s.className = j <= i ? 'bi bi-star-fill text-warning' : 'bi bi-star text-muted'));
    star.addEventListener('mouseout', () => {
      const val = input ? parseInt(input.value) - 1 : -1;
      stars.forEach((s, j) => s.className = j <= val ? 'bi bi-star-fill text-warning' : 'bi bi-star text-muted');
    });
    star.addEventListener('click', () => { if (input) input.value = i + 1; });
  });
});

// Coupon code apply
const couponForm = document.getElementById('coupon-form');
if (couponForm) {
  couponForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    const res = await fetch('/orders/apply-coupon/', {
      method: 'POST',
      body: new FormData(this),
      headers: { 'X-CSRFToken': getCookie('csrftoken') }
    });
    const data = await res.json();
    showToast(data.message, data.success ? 'success' : 'danger');
    if (data.success) setTimeout(() => location.reload(), 1000);
  });
}

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', function(e) {
    const target = document.querySelector(this.getAttribute('href'));
    if (target) { e.preventDefault(); target.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  });
});
