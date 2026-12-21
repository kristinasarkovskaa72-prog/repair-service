// ФиксМастер — интерактив: меню, слайдер, тосты, модальное окно, проверка форм
document.addEventListener('DOMContentLoaded', () => {
  // бургер-меню
  const burger = document.querySelector('.burger');
  const nav = document.getElementById('nav');
  burger?.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    burger.setAttribute('aria-expanded', open);
  });

  // слайдер: 4 слайда, автопрокрутка 3 с, кнопки, точки, свайп, пауза при наведении
  document.querySelectorAll('.slider').forEach(slider => {
    const track = slider.querySelector('.slider__track');
    const slides = slider.querySelectorAll('.slider__slide');
    const dotsBox = slider.querySelector('.slider__dots');
    const interval = +slider.dataset.interval || 3000;
    let index = 0, timer;
    const dots = [...slides].map((_, i) => {
      const b = document.createElement('button');
      b.setAttribute('role', 'tab');
      b.setAttribute('aria-label', `Слайд ${i + 1}`);
      b.addEventListener('click', () => { go(i); restart(); });
      dotsBox.appendChild(b);
      return b;
    });
    function go(i) {
      index = (i + slides.length) % slides.length;
      track.style.transform = `translateX(-${index * 100}%)`;
      dots.forEach((d, k) => d.setAttribute('aria-selected', k === index));
      slides.forEach((s, k) => s.setAttribute('aria-hidden', k !== index));
    }
    const restart = () => { clearInterval(timer); timer = setInterval(() => go(index + 1), interval); };
    slider.querySelector('.slider__btn--prev').addEventListener('click', () => { go(index - 1); restart(); });
    slider.querySelector('.slider__btn--next').addEventListener('click', () => { go(index + 1); restart(); });
    slider.addEventListener('mouseenter', () => clearInterval(timer));
    slider.addEventListener('mouseleave', restart);
    let x0 = null;
    slider.addEventListener('touchstart', e => x0 = e.touches[0].clientX, { passive: true });
    slider.addEventListener('touchend', e => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 40) { go(index + (dx < 0 ? 1 : -1)); restart(); }
      x0 = null;
    });
    go(0); restart();
  });

  // тосты: автоскрытие через 4 с
  document.querySelectorAll('.toast').forEach(t => {
    const hide = () => { t.classList.add('is-hiding'); setTimeout(() => t.remove(), 350); };
    t.querySelector('.toast__close').addEventListener('click', hide);
    setTimeout(hide, 4000);
  });

  // модальное окно
  document.querySelectorAll('[data-open]').forEach(btn =>
    btn.addEventListener('click', () => document.getElementById(btn.dataset.open).showModal()));
  document.querySelectorAll('dialog').forEach(d => {
    d.querySelectorAll('[data-close]').forEach(b => b.addEventListener('click', () => d.close()));
    d.addEventListener('click', e => { if (e.target === d) d.close(); });
    if (d.hasAttribute('data-autoopen')) d.showModal();
  });

  // админка: смена статуса сразу при выборе
  document.querySelectorAll('.status-select').forEach(s =>
    s.addEventListener('change', () => s.form.submit()));

  // регистрация: проверка полей на лету + уникальность логина через API
  const reg = document.getElementById('register-form');
  if (reg) {
    const rules = {
      login: [/^[A-Za-z0-9_]{3,30}$/, 'Логин: 3–30 латинских букв, цифр или _'],
      password: [/^.{6,}$/, 'Пароль: не короче 6 символов'],
      fio: [/^[А-ЯЁа-яё\- ]+\s+[А-ЯЁа-яё\- ]+/, 'ФИО: кириллица, минимум фамилия и имя'],
      phone: [/^\+7 ?\(?\d{3}\)? ?\d{3}-?\d{2}-?\d{2}$/, 'Телефон в формате +7 (900) 123-45-67'],
      email: [/^[^@\s]+@[^@\s]+\.[^@\s]+$/, 'Некорректный email'],
    };
    const setState = (input, msg) => {
      const f = input.closest('.field');
      f.classList.toggle('field--error', !!msg);
      f.classList.toggle('field--ok', !msg);
      f.querySelector('.field__err').textContent = msg || '';
      input.setAttribute('aria-invalid', !!msg);
    };
    let t;
    Object.entries(rules).forEach(([name, [re, msg]]) => {
      const input = reg.elements[name];
      input.addEventListener('blur', () => {
        if (!re.test(input.value.trim())) return setState(input, msg);
        if (name !== 'login') return setState(input, '');
        clearTimeout(t);
        t = setTimeout(async () => {
          const r = await fetch('/api/check-login?login=' + encodeURIComponent(input.value.trim()));
          const { available } = await r.json();
          setState(input, available ? '' : 'Такой логин уже занят');
        }, 150);
      });
    });
    reg.addEventListener('submit', e => {
      let bad = false;
      Object.entries(rules).forEach(([name, [re, msg]]) => {
        const input = reg.elements[name];
        if (!re.test(input.value.trim())) { setState(input, msg); bad = true; }
      });
      if (bad || reg.querySelector('.field--error')) { e.preventDefault(); reg.querySelector('.field--error input')?.focus(); }
    });
  }
});
