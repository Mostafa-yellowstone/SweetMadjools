/* ============================================
   SWEET MEDJOOLS — COMPLETE APP JAVASCRIPT
   ============================================ */

'use strict';

const API_BASE = (location.hostname === 'localhost' || location.hostname === '127.0.0.1')
  ? 'http://localhost:8000/api/v1'
  : null;

/* ─────────── STATE ─────────── */
const state = {
  cart: JSON.parse(localStorage.getItem('sm_cart') || '[]'),
  wishlist: [],
  qty: 1,
  currentProduct: null,
  coupon: null,
  discount: 0,
};

const products = {
  1: { id: '1', name: 'Royal Medjool Dates', category: 'Classic Collection', price: 29.99, img: 'assets/images/product-1.png', reviews: '(284 reviews)', desc: 'Our flagship selection of hand-picked jumbo Medjool dates. Grown in the fertile valleys of the Middle East, each date is selected at peak ripeness for maximum sweetness and that perfectly soft, caramel-like texture.' },
  2: { id: '2', name: 'Luxury Gift Box', category: 'Gift Sets', price: 59.99, img: 'assets/images/product-2.png', reviews: '(156 reviews)', desc: 'The ultimate luxury gift for those who deserve the finest. Our signature gift box contains a curated selection of our premium Medjool dates, presented in a bespoke matte black box with gold foil accents.' },
  3: { id: '3', name: 'Pistachio Stuffed Dates', category: 'Stuffed Collection', price: 34.99, img: 'assets/images/product-3.png', reviews: '(312 reviews)', desc: 'Artisan-crafted premium Medjool dates filled with roasted Sicilian pistachios. Each date is hand-stuffed with care, creating a perfect balance of the natural caramel sweetness and the rich, nutty pistachio.' },
  4: { id: '4', name: 'Signature Medjool 2kg', category: 'Classic Collection', price: 49.99, img: 'assets/images/hero-dates.png', reviews: '(198 reviews)', desc: 'Our premium bulk selection — perfect for families or gifting. Two full kilograms of our finest hand-selected Medjool dates, vacuum-sealed to preserve peak freshness and delivered in our premium packaging.' },
};

/* ─────────── LOADER ─────────── */
window.addEventListener('load', () => {
  setTimeout(() => {
    document.getElementById('loader').classList.add('loaded');
    triggerHeroAnimations();
  }, 2200);
});

function triggerHeroAnimations() {
  const els = document.querySelectorAll('.animate-fade-up');
  els.forEach(el => el.classList.add('visible'));
  startCounters();
}

/* ─────────── CUSTOM CURSOR (disabled — using native pointer) ─────────── */
// cursor elements removed; native OS pointer is used instead

function bindCursorHover() {} // no-op kept so later calls don't error


/* ─────────── NAVBAR ─────────── */
const navbar = document.getElementById('navbar');
window.addEventListener('scroll', () => {
  navbar.classList.toggle('scrolled', window.scrollY > 50);
});

const hamburger = document.getElementById('hamburger');
const mobileMenu = document.getElementById('mobile-menu');
hamburger.addEventListener('click', () => {
  hamburger.classList.toggle('active');
  mobileMenu.classList.toggle('active');
});
document.querySelectorAll('.mobile-menu a').forEach(a => {
  a.addEventListener('click', () => {
    hamburger.classList.remove('active');
    mobileMenu.classList.remove('active');
  });
});

/* ─────────── PARTICLES CANVAS ─────────── */
const canvas = document.getElementById('particles-canvas');
const ctx = canvas.getContext('2d');
let particles = [];

function resizeCanvas() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}
resizeCanvas();
window.addEventListener('resize', resizeCanvas);

class Particle {
  constructor() {
    this.reset();
  }
  reset() {
    this.x = Math.random() * canvas.width;
    this.y = Math.random() * canvas.height;
    this.size = Math.random() * 2.5 + 0.5;
    this.speedX = (Math.random() - 0.5) * 0.4;
    this.speedY = (Math.random() - 0.5) * 0.4 - 0.2;
    this.opacity = Math.random() * 0.6 + 0.1;
    this.life = Math.random() * 200 + 100;
    this.maxLife = this.life;
    this.hue = 35 + Math.random() * 20;
  }
  update() {
    this.x += this.speedX;
    this.y += this.speedY;
    this.life--;
    if (this.life <= 0 || this.y < -10) this.reset();
  }
  draw() {
    const alpha = (this.life / this.maxLife) * this.opacity;
    ctx.save();
    ctx.beginPath();
    ctx.arc(this.x, this.y, this.size, 0, Math.PI * 2);
    ctx.fillStyle = `hsla(${this.hue}, 70%, 70%, ${alpha})`;
    ctx.fill();
    ctx.restore();
  }
}

for (let i = 0; i < 80; i++) particles.push(new Particle());

function animateParticles() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  particles.forEach(p => { p.update(); p.draw(); });
  requestAnimationFrame(animateParticles);
}
animateParticles();

/* ─────────── SCROLL REVEAL ─────────── */
const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
    }
  });
}, { threshold: 0.1, rootMargin: '0px 0px -60px 0px' });

function registerScrollReveal() {
  document.querySelectorAll('.reveal-text, .reveal-card, .reveal-slide-left, .reveal-slide-right, .section-label').forEach(el => {
    revealObserver.observe(el);
  });
}
registerScrollReveal();

/* Stagger reveal cards */
const revealCards = document.querySelectorAll('.reveal-card');
revealCards.forEach((card, i) => {
  card.style.transitionDelay = `${(i % 4) * 0.1}s`;
});

/* ─────────── COUNTER ANIMATION ─────────── */
function animateCounter(el, target, duration = 2000) {
  const start = performance.now();
  const isDecimal = target % 1 !== 0;
  function step(time) {
    const elapsed = time - start;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const value = eased * target;
    el.textContent = isDecimal ? value.toFixed(1) : Math.floor(value).toLocaleString();
    if (progress < 1) requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

function startCounters() {
  document.querySelectorAll('.stat-num[data-target]').forEach(el => {
    animateCounter(el, parseInt(el.dataset.target));
  });
}

/* Counter observer for story section */
const counterObserver = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.querySelectorAll('.story-stat-num[data-target]').forEach(el => {
        animateCounter(el, parseInt(el.dataset.target));
      });
      counterObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.5 });
const storyEl = document.querySelector('.story-section');
if (storyEl) counterObserver.observe(storyEl);

/* ─────────── NUTRITION BARS ─────────── */
const nutritionObserver = new IntersectionObserver(entries => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.querySelectorAll('.nutrition-fill').forEach(bar => {
        setTimeout(() => {
          bar.style.width = bar.dataset.width + '%';
        }, 200);
      });
      nutritionObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.3 });
const nutritionEl = document.querySelector('.nutrition-section');
if (nutritionEl) nutritionObserver.observe(nutritionEl);

/* ─────────── CART ─────────── */
function saveCart() { localStorage.setItem('sm_cart', JSON.stringify(state.cart)); }

function updateCartUI() {
  const count = state.cart.reduce((s, i) => s + i.qty, 0);
  document.getElementById('cart-count').textContent = count;
  document.getElementById('nav-cart-count').textContent = count;

  const itemsEl = document.getElementById('cart-items');
  const footerEl = document.getElementById('cart-footer');

  if (state.cart.length === 0) {
    itemsEl.innerHTML = `<div class="cart-empty">
      <div class="cart-empty-icon">🌴</div>
      <p>Your cart is empty</p>
      <a href="#products" class="btn-primary btn-sm cart-shop-btn" onclick="closeCart()">Start Shopping</a>
    </div>`;
    footerEl.style.display = 'none';
    return;
  }

  footerEl.style.display = 'block';
  itemsEl.innerHTML = state.cart.map((item, idx) => `
    <div class="cart-item" id="cart-item-${idx}">
      <img src="${item.img}" alt="${item.name}" class="cart-item-img" />
      <div class="cart-item-info">
        <p class="cart-item-name">${item.name}</p>
        <p class="cart-item-price">$${(item.price * item.qty).toFixed(2)}</p>
        <div class="cart-item-controls">
          <button class="item-qty-btn" onclick="changeQty(${idx}, -1)">−</button>
          <span class="item-qty">${item.qty}</span>
          <button class="item-qty-btn" onclick="changeQty(${idx}, 1)">+</button>
        </div>
      </div>
      <button class="cart-item-remove" onclick="removeFromCart(${idx})" aria-label="Remove">✕</button>
    </div>
  `).join('');

  const subtotal = state.cart.reduce((s, i) => s + i.price * i.qty, 0);
  
  if (state.coupon) {
    if (state.coupon.type === 'percentage') {
      state.discount = subtotal * (state.coupon.value / 100);
    } else if (state.coupon.type === 'fixed') {
      state.discount = Math.min(state.coupon.value, subtotal);
    }
  } else {
    state.discount = 0;
  }

  const finalTotal = Math.max(0, subtotal - state.discount);

  document.getElementById('subtotal').textContent = '$' + subtotal.toFixed(2);
  document.getElementById('total').textContent = '$' + finalTotal.toFixed(2);

  // Render coupon rows dynamic display
  const totalsEl = document.querySelector('.cart-totals');
  let discountRow = '';
  if (state.discount > 0) {
    discountRow = `<div class="cart-row cart-discount"><span>Discount (${state.coupon.code})</span><span>-$${state.discount.toFixed(2)}</span></div>`;
  }
  totalsEl.innerHTML = `
    <div class="cart-row"><span>Subtotal</span><span id="subtotal">$${subtotal.toFixed(2)}</span></div>
    ${discountRow}
    <div class="cart-row cart-shipping"><span>Shipping</span><span>Free</span></div>
    <div class="cart-row cart-total-row"><span>Total</span><span id="total">$${finalTotal.toFixed(2)}</span></div>
  `;
}

function addToCart(name, price, img, qty = 1, id = null) {
  const existing = state.cart.find(i => i.name === name);
  if (existing) {
    existing.qty += qty;
  } else {
    state.cart.push({ id, name, price: parseFloat(price), img, qty });
  }
  saveCart();
  updateCartUI();
  openCart();
  showToast(`✨ ${name} added to cart!`);
}

function changeQty(idx, delta) {
  state.cart[idx].qty += delta;
  if (state.cart[idx].qty <= 0) state.cart.splice(idx, 1);
  saveCart();
  updateCartUI();
}

function removeFromCart(idx) {
  const item = document.getElementById(`cart-item-${idx}`);
  if (item) {
    item.style.transform = 'translateX(100px)';
    item.style.opacity = '0';
    item.style.transition = 'all 0.3s ease';
    setTimeout(() => {
      state.cart.splice(idx, 1);
      saveCart();
      updateCartUI();
    }, 300);
  }
}

function openCart() {
  document.getElementById('cart-panel').classList.add('active');
  document.getElementById('cart-overlay').classList.add('active');
  document.body.style.overflow = 'hidden';
}

function closeCart() {
  document.getElementById('cart-panel').classList.remove('active');
  document.getElementById('cart-overlay').classList.remove('active');
  document.body.style.overflow = '';
}

document.getElementById('cart-btn').addEventListener('click', openCart);
document.getElementById('cart-close').addEventListener('click', closeCart);
document.getElementById('cart-overlay').addEventListener('click', closeCart);

/* Add to cart static buttons binding */
function bindStaticAddToCart() {
  document.querySelectorAll('.add-to-cart').forEach(btn => {
    btn.addEventListener('click', function(e) {
      const name = this.dataset.product;
      const price = this.dataset.price;
      const img = this.dataset.img;
      const id = this.dataset.id || '1';
      addToCart(name, price, img, 1, id);
      // Button animation
      this.textContent = '✓ Added!';
      this.style.background = 'linear-gradient(135deg, #10b981, #059669)';
      this.style.color = 'white';
      this.style.borderColor = 'transparent';
      setTimeout(() => {
        this.textContent = 'Add to Cart';
        this.style.background = '';
        this.style.color = '';
        this.style.borderColor = '';
      }, 1800);
    });
  });
}
bindStaticAddToCart();

/* Upsell add */
document.querySelectorAll('.upsell-add').forEach(btn => {
  btn.addEventListener('click', function() {
    const id = this.dataset.id || '3';
    addToCart(this.dataset.product, this.dataset.price, this.dataset.img, 1, id);
  });
});

/* Coupon */
document.getElementById('apply-coupon').addEventListener('click', async () => {
  const code = document.getElementById('coupon-input').value.trim().toUpperCase();
  if (!code) return;
  
  const subtotal = state.cart.reduce((s, i) => s + i.price * i.qty, 0);
  const isOnline = state.cart.some(item => item.id && item.id.length > 8);

  if (!isOnline) {
    // Static offline validation fallback
    if (code === 'SWEET10') {
      state.coupon = { code: 'SWEET10', type: 'percentage', value: 10 };
      showToast('🎉 Coupon SWEET10 applied! 10% off!');
    } else if (code === 'LUXURY20' && subtotal >= 50) {
      state.coupon = { code: 'LUXURY20', type: 'percentage', value: 20 };
      showToast('🎉 Coupon LUXURY20 applied! 20% off!');
    } else if (code === 'LUXURY20') {
      showToast('⚠️ Minimum order value of $50 required.');
    } else {
      showToast('❌ Invalid coupon code');
    }
    updateCartUI();
    return;
  }

  try {
    const res = await fetch(`${API_BASE}/orders/validate_coupon/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code, subtotal })
    });
    const data = await res.json();
    if (data.valid) {
      state.coupon = {
        code: data.code,
        type: data.type,
        value: data.value
      };
      showToast(`🎉 Coupon ${data.code} applied successfully!`);
    } else {
      state.coupon = null;
      showToast(`❌ Coupon error: ${data.error}`);
    }
    updateCartUI();
  } catch (err) {
    showToast('❌ Error validating coupon code.');
  }
});

/* ─────────── QUICK VIEW MODAL ─────────── */
let currentModalProductId = null;

function bindQuickViewButtons() {
  document.querySelectorAll('.quick-view-btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
      e.stopPropagation();
      const id = this.dataset.productId;
      openModal(id);
    });
  });
}
bindQuickViewButtons();

function openModal(id) {
  const product = products[id];
  if (!product) return;
  currentModalProductId = id;
  state.qty = 1;
  document.getElementById('qty-value').textContent = 1;
  document.getElementById('modal-img').src = product.img;
  document.getElementById('modal-img').alt = product.name;
  document.getElementById('modal-cat').textContent = product.category;
  document.getElementById('modal-name').textContent = product.name;
  document.getElementById('modal-reviews').textContent = product.reviews;
  document.getElementById('modal-price').textContent = '$' + product.price.toFixed(2);
  document.getElementById('modal-desc').textContent = product.desc;
  document.getElementById('modal-overlay').classList.add('active');
  document.getElementById('quick-view-modal').classList.add('active');
  document.body.style.overflow = 'hidden';
}

function closeModal() {
  document.getElementById('modal-overlay').classList.remove('active');
  document.getElementById('quick-view-modal').classList.remove('active');
  document.body.style.overflow = '';
}

document.getElementById('modal-overlay').addEventListener('click', closeModal);
document.getElementById('modal-close').addEventListener('click', closeModal);

document.getElementById('qty-minus').addEventListener('click', () => {
  if (state.qty > 1) {
    state.qty--;
    document.getElementById('qty-value').textContent = state.qty;
  }
});
document.getElementById('qty-plus').addEventListener('click', () => {
  state.qty++;
  document.getElementById('qty-value').textContent = state.qty;
});

document.getElementById('modal-add-cart').addEventListener('click', () => {
  const product = products[currentModalProductId];
  addToCart(product.name, product.price, product.img, state.qty, product.id);
  closeModal();
});

/* ─────────── CHECKOUT MODAL ─────────── */
let currentCheckoutStep = 1;

document.getElementById('checkout-btn').addEventListener('click', () => {
  closeCart();
  openCheckout();
});

function openCheckout() {
  currentCheckoutStep = 1;
  showCheckoutStep(1);
  document.getElementById('checkout-overlay').classList.add('active');
  document.getElementById('checkout-modal').classList.add('active');
  document.body.style.overflow = 'hidden';
}

function closeCheckout() {
  document.getElementById('checkout-overlay').classList.remove('active');
  document.getElementById('checkout-modal').classList.remove('active');
  document.body.style.overflow = '';
}

document.getElementById('checkout-overlay').addEventListener('click', closeCheckout);
document.getElementById('checkout-close').addEventListener('click', closeCheckout);

function showCheckoutStep(step) {
  [1, 2, 3].forEach(s => {
    const el = document.getElementById(`checkout-step-${s}`);
    const ind = document.getElementById(`step-${s}-ind`);
    if (el) el.style.display = s === step ? 'block' : 'none';
    if (ind) ind.classList.toggle('active', s <= step);
  });
}

document.getElementById('step-1-next').addEventListener('click', () => {
  const fname = document.getElementById('co-fname').value.trim();
  const lname = document.getElementById('co-lname').value.trim();
  const email = document.getElementById('co-email').value.trim();
  const address = document.getElementById('co-address').value.trim();
  const city = document.getElementById('co-city').value.trim();
  const country = document.getElementById('co-country').value.trim();
  
  if (!fname || !lname || !email || !address || !city || !country) {
    showToast('⚠️ Please fill in all required shipping fields.');
    return;
  }
  showCheckoutStep(2);
});

document.getElementById('step-2-back').addEventListener('click', () => {
  showCheckoutStep(1);
});

document.getElementById('step-2-next').addEventListener('click', () => {
  const card = document.getElementById('co-card').value.trim();
  const expiry = document.getElementById('co-expiry').value.trim();
  const cvv = document.getElementById('co-cvv').value.trim();
  const name = document.getElementById('co-cardname').value.trim();
  
  if (!card || !expiry || !cvv || !name) {
    showToast('⚠️ Please enter all payment details.');
    return;
  }
  completeOrder();
});

async function completeOrder() {
  if (state.cart.length === 0) return;
  
  const isOnline = state.cart.some(item => item.id && item.id.length > 8);
  
  if (!isOnline) {
    // Local completion fallback
    const orderNum = Math.floor(Math.random() * 900000) + 100000;
    document.getElementById('order-num').textContent = orderNum;
    showCheckoutStep(3);
    state.cart = [];
    state.coupon = null;
    state.discount = 0;
    saveCart();
    updateCartUI();
    return;
  }
  
  const fname = document.getElementById('co-fname').value.trim();
  const lname = document.getElementById('co-lname').value.trim();
  const email = document.getElementById('co-email').value.trim();
  const phone = document.getElementById('co-phone').value.trim();
  const address = document.getElementById('co-address').value.trim();
  const city = document.getElementById('co-city').value.trim();
  const country = document.getElementById('co-country').value.trim();
  
  const payload = {
    email: email,
    phone: phone,
    items: state.cart.map(item => ({
      product_id: item.id,
      quantity: item.qty
    })),
    shipping_address: {
      first_name: fname,
      last_name: lname,
      address: address,
      city: city,
      country: country
    },
    coupon_code: state.coupon ? state.coupon.code : ''
  };
  
  try {
    const res = await fetch(`${API_BASE}/orders/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'Failed to submit order.');
    
    document.getElementById('order-num').textContent = data.order_number;
    showCheckoutStep(3);
    state.cart = [];
    state.coupon = null;
    state.discount = 0;
    saveCart();
    updateCartUI();
  } catch (err) {
    showToast(`❌ Error placing order: ${err.message}`);
  }
}

document.getElementById('continue-shopping').addEventListener('click', () => {
  closeCheckout();
});

/* Format card number */
document.getElementById('co-card').addEventListener('input', function() {
  let val = this.value.replace(/\D/g, '').substring(0, 16);
  this.value = val.replace(/(.{4})/g, '$1 ').trim();
});

/* Format expiry */
document.getElementById('co-expiry').addEventListener('input', function() {
  let val = this.value.replace(/\D/g, '').substring(0, 4);
  if (val.length >= 2) val = val.substring(0, 2) + '/' + val.substring(2);
  this.value = val;
});

/* ─────────── FILTER TABS ─────────── */
document.querySelectorAll('.filter-tab').forEach(tab => {
  tab.addEventListener('click', function() {
    document.querySelectorAll('.filter-tab').forEach(t => t.classList.remove('active'));
    this.classList.add('active');
    const filter = this.dataset.filter;
    document.querySelectorAll('.product-card').forEach(card => {
      const match = filter === 'all' || card.dataset.category === filter;
      card.style.transition = 'opacity 0.3s, transform 0.3s';
      if (match) {
        card.style.opacity = '1';
        card.style.transform = '';
        card.style.display = 'block';
      } else {
        card.style.opacity = '0';
        card.style.transform = 'scale(0.9)';
        setTimeout(() => {
          if (!document.querySelector(`.filter-tab[data-filter="${card.dataset.category}"]`)?.classList.contains('active') && filter !== 'all') {
            card.style.display = 'none';
          }
        }, 300);
      }
    });
  });
});

/* ─────────── FAQ ─────────── */
document.querySelectorAll('.faq-question').forEach(btn => {
  btn.addEventListener('click', function() {
    const item = this.closest('.faq-item');
    const isOpen = item.classList.contains('active');
    document.querySelectorAll('.faq-item').forEach(i => i.classList.remove('active'));
    if (!isOpen) item.classList.add('active');
    this.setAttribute('aria-expanded', !isOpen);
  });
});

/* ─────────── NEWSLETTER ─────────── */
document.getElementById('newsletter-form').addEventListener('submit', function(e) {
  e.preventDefault();
  const email = document.getElementById('newsletter-email').value;
  if (email) {
    showToast('🎉 Welcome to the Sweet Circle! Check your inbox.');
    this.reset();
  }
});

/* ─────────── CONTACT FORM ─────────── */
document.getElementById('contact-form').addEventListener('submit', function(e) {
  e.preventDefault();
  showToast('✉️ Message sent! We\'ll respond within 24 hours.');
  this.reset();
});

/* ─────────── TOAST ─────────── */
let toastTimer = null;
function showToast(msg) {
  const toast = document.getElementById('toast');
  toast.textContent = msg;
  toast.classList.add('show');
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 3500);
}

/* ─────────── PARALLAX ─────────── */
window.addEventListener('scroll', () => {
  const scrollY = window.scrollY;
  const hero = document.querySelector('.hero-image');
  const orbs = document.querySelectorAll('.hero-orb');
  if (hero) hero.style.transform = `translateY(calc(-50% + ${scrollY * 0.15}px))`;
  orbs.forEach((orb, i) => {
    const direction = i % 2 === 0 ? 1 : -1;
    orb.style.transform = `translate(${scrollY * 0.03 * direction}px, ${scrollY * 0.05 * direction}px)`;
  });
});

/* ─────────── SMOOTH SCROLL ─────────── */
document.querySelectorAll('a[href^="#"]').forEach(a => {
  a.addEventListener('click', function(e) {
    const target = document.querySelector(this.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});

/* ─────────── WISHLIST ─────────── */
document.getElementById('wishlist-btn').addEventListener('click', () => {
  showToast('💛 Wishlist feature coming soon!');
});
document.getElementById('search-btn').addEventListener('click', () => {
  showToast('🔍 Search feature coming soon!');
});

/* ─────────── 3D TILT EFFECT ON PRODUCT CARDS ─────────── */
function register3DTilt() {
  document.querySelectorAll('.product-card').forEach(card => {
    card.addEventListener('mousemove', (e) => {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const cx = rect.width / 2;
      const cy = rect.height / 2;
      const rotateX = ((y - cy) / cy) * -6;
      const rotateY = ((x - cx) / cx) * 6;
      card.style.transform = `translateY(-12px) rotateX(${rotateX}deg) rotateY(${rotateY}deg)`;
      card.style.boxShadow = `${rotateY * -2}px ${rotateX * 2 + 20}px 60px rgba(0,0,0,0.5), 0 0 40px rgba(201,168,76,0.15)`;
    });
    card.addEventListener('mouseleave', () => {
      card.style.transform = '';
      card.style.boxShadow = '';
    });
  });
}
register3DTilt();


/* ─────────── DYNAMIC API PRODUCT INTEGRATION ─────────── */

function renderProductGrid() {
  const grid = document.querySelector('.products-grid');
  if (!grid) return;
  
  let html = '';
  for (const id in products) {
    const prod = products[id];
    
    // Determine category key for JS filtering
    let catKey = 'classic';
    if (prod.category.includes('Gift')) catKey = 'gift';
    if (prod.category.includes('Stuffed')) catKey = 'stuffed';

    const isBestSeller = prod.name.includes('Royal') || prod.name.includes('Signature');
    const badge = isBestSeller ? '<div class="product-badge">Best Seller</div>' : '';
    
    html += `
        <div class="product-card reveal-card" data-category="${catKey}" data-product-id="${id}">
          ${badge}
          <div class="product-img-wrap">
            <img src="${prod.img}" alt="${prod.name}" class="product-img" />
            <div class="product-overlay">
              <button class="quick-view-btn" data-product-id="${id}">Quick View</button>
            </div>
          </div>
          <div class="product-info">
            <span class="product-category">${prod.category}</span>
            <h3 class="product-name">${prod.name}</h3>
            <div class="product-stars">★★★★★ <span>${prod.reviews}</span></div>
            <div class="product-price-row">
              <span class="product-price">$${prod.price.toFixed(2)}</span>
            </div>
            <button class="add-to-cart btn-gold" data-product="${prod.name}" data-price="${prod.price}" data-img="${prod.img}" data-id="${id}">
              Add to Cart
            </button>
          </div>
        </div>
    `;
  }
  grid.innerHTML = html;
  
  // Re-register events on dynamically rendered elements
  bindQuickViewButtons();
  register3DTilt();
  registerScrollReveal();
  bindDynamicAddToCart();
  bindCursorHover(document.querySelectorAll('.quick-view-btn, .add-to-cart, .product-card'));
}

function bindDynamicAddToCart() {
  document.querySelectorAll('.add-to-cart[data-id]').forEach(btn => {
    btn.addEventListener('click', function(e) {
      const name = this.dataset.product;
      const price = this.dataset.price;
      const img = this.dataset.img;
      const id = this.dataset.id;
      addToCart(name, price, img, 1, id);
      
      // Button animation
      this.textContent = '✓ Added!';
      this.style.background = 'linear-gradient(135deg, #10b981, #059669)';
      this.style.color = 'white';
      this.style.borderColor = 'transparent';
      setTimeout(() => {
        this.textContent = 'Add to Cart';
        this.style.background = '';
        this.style.color = '';
        this.style.borderColor = '';
      }, 1800);
    });
  });
}

async function loadProductsFromAPI() {
  if (!API_BASE) return;
  try {
    const res = await fetch(`${API_BASE}/products/`);
    if (!res.ok) throw new Error('API request failed');
    const apiProducts = await res.json();
    
    if (apiProducts && apiProducts.length > 0) {
      // Clear original static products lookup map
      for (const key in products) {
        delete products[key];
      }
      
      apiProducts.forEach((prod, index) => {
        const id = prod.id;
        products[id] = {
          id: id,
          name: prod.name,
          category: prod.category_name,
          price: parseFloat(prod.price),
          img: prod.primary_image || `assets/images/product-${index + 1}.png`,
          reviews: `(${prod.review_count} reviews)`,
          desc: prod.short_desc
        };
      });
      
      renderProductGrid();
    }
  } catch (err) {
    console.warn('Backend API not available. Operating in offline static mode.', err);
  }
}


/* ─────────── INIT ─────────── */
updateCartUI();
loadProductsFromAPI();

/* Show hero section label on load */
setTimeout(() => {
  document.querySelectorAll('.section-label').forEach(el => el.classList.add('visible'));
}, 2500);
