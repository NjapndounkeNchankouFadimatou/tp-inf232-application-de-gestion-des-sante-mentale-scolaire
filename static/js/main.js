/* ============================================================
   StudiaKair — main.js
   Global JS: dark mode, hamburger menu, scale buttons,
   option cards, progress bar, modal, flash auto-dismiss
   ============================================================ */

document.addEventListener('DOMContentLoaded', () => {

  /* ── DARK MODE ─────────────────────────────────────────── */
  const themeBtn = document.getElementById('theme-toggle');
  const savedTheme = localStorage.getItem('sk-theme') || 'light';
  document.documentElement.setAttribute('data-theme', savedTheme);
  if (themeBtn) {
    themeBtn.textContent = savedTheme === 'dark' ? '☀️' : '🌙';
    themeBtn.addEventListener('click', () => {
      const current = document.documentElement.getAttribute('data-theme');
      const next = current === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', next);
      localStorage.setItem('sk-theme', next);
      themeBtn.textContent = next === 'dark' ? '☀️' : '🌙';
    });
  }

  /* ── HAMBURGER MENU ────────────────────────────────────── */
  const hamburger = document.getElementById('nav-hamburger');
  const navLinks  = document.getElementById('nav-links');
  if (hamburger && navLinks) {
    hamburger.addEventListener('click', () => {
      navLinks.classList.toggle('open');
    });
  }

  /* ── SCALE BUTTONS (1–10 or 0–7) ──────────────────────── */
  document.querySelectorAll('.scale-row').forEach(row => {
    row.querySelectorAll('.scale-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        row.querySelectorAll('.scale-btn').forEach(b => b.classList.remove('selected'));
        btn.classList.add('selected');
        const hidden = row.closest('.form-group')?.querySelector('input[type="hidden"]');
        if (hidden) hidden.value = btn.dataset.value;
        checkFormValidity();
      });
    });
  });

  /* ── OPTION CARDS ──────────────────────────────────────── */
  document.querySelectorAll('.options-list').forEach(list => {
    list.querySelectorAll('.option-card').forEach(card => {
      card.addEventListener('click', () => {
        list.querySelectorAll('.option-card').forEach(c => c.classList.remove('selected'));
        card.classList.add('selected');
        const radio = card.querySelector('input[type="radio"]');
        if (radio) radio.checked = true;
        checkFormValidity();
      });
    });
  });

  /* ── FORM VALIDATION (enable submit only when all answered) */
  function checkFormValidity() {
    const form = document.querySelector('form.sk-form');
    if (!form) return;
    const submitBtn = form.querySelector('button[type="submit"]');
    if (!submitBtn) return;
    const required = form.querySelectorAll('[data-required="true"]');
    let allFilled = true;
    required.forEach(el => {
      if (!el.value || el.value.trim() === '') allFilled = false;
    });
    submitBtn.disabled = !allFilled;
  }
  checkFormValidity();

  /* ── FLASH MESSAGES AUTO-DISMISS ───────────────────────── */
  document.querySelectorAll('.flash').forEach(flash => {
    setTimeout(() => {
      flash.style.opacity = '0';
      flash.style.transition = 'opacity 0.5s ease';
      setTimeout(() => flash.remove(), 500);
    }, 4000);
  });

  /* ── MODAL (admin data page) ───────────────────────────── */
  // Open modal
  document.querySelectorAll('[data-modal-open]').forEach(btn => {
    btn.addEventListener('click', () => {
      const modalId = btn.dataset.modalOpen;
      const modal = document.getElementById(modalId);
      if (modal) modal.classList.add('open');
    });
  });
  // Close modal
  document.querySelectorAll('[data-modal-close]').forEach(btn => {
    btn.addEventListener('click', () => {
      btn.closest('.modal-overlay').classList.remove('open');
    });
  });
  // Close on overlay click
  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', e => {
      if (e.target === overlay) overlay.classList.remove('open');
    });
  });

  /* ── Q8 CONDITIONAL (show only if Q7 = Yes) ───────────── */
  const q7 = document.querySelectorAll('input[name="discrimination"]');
  const q8Group = document.getElementById('q8-group');
  if (q7.length && q8Group) {
    q7.forEach(radio => {
      radio.addEventListener('change', () => {
        q8Group.style.display = radio.value === 'Yes' ? 'flex' : 'none';
        if (radio.value !== 'Yes') {
          q8Group.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = false);
        }
      });
    });
  }

  /* ── SEARCH TABLE (admin) ──────────────────────────────── */
  const searchInput = document.getElementById('table-search');
  if (searchInput) {
    searchInput.addEventListener('input', () => {
      const q = searchInput.value.toLowerCase();
      document.querySelectorAll('.data-table tbody tr').forEach(row => {
        row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
      });
    });
  }

});
