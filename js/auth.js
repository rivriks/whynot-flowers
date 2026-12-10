// Отправка данных форм регистрации и авторизации на сервер
(function () {
  // Адрес API: тот же origin (Node-сервер server.js). При размещении
  // статики отдельно укажите здесь полный адрес, например:
  // const API = 'https://my-api.example.com';
  const API = '';

  const form = document.getElementById('register-form') || document.getElementById('login-form');
  if (!form) return;

  const isRegister = form.id === 'register-form';
  const messageBox = document.getElementById('form-message');
  const submitBtn = document.getElementById('submit-btn');

  function showMessage(text, type) {
    messageBox.textContent = text;
    messageBox.className = 'form-message is-visible form-message--' + type;
  }

  function setFieldError(name, text) {
    const input = form.querySelector('[name="' + name + '"]');
    const error = form.querySelector('[data-error-for="' + name + '"]');
    if (input) input.classList.toggle('is-error', Boolean(text));
    if (error) {
      error.textContent = text || '';
      error.classList.toggle('is-visible', Boolean(text));
    }
  }

  function clearErrors() {
    form.querySelectorAll('.is-error').forEach((el) => el.classList.remove('is-error'));
    form.querySelectorAll('.field-error').forEach((el) => {
      el.textContent = '';
      el.classList.remove('is-visible');
    });
  }

  // Клиентская валидация; возвращает объект с данными или null
  function validate() {
    clearErrors();
    const data = Object.fromEntries(new FormData(form).entries());
    let ok = true;

    const emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
    if (!emailRe.test(data.email || '')) {
      setFieldError('email', 'Введите корректный email');
      ok = false;
    }

    if (!(data.password || '').trim()) {
      setFieldError('password', 'Введите пароль');
      ok = false;
    } else if (isRegister && data.password.length < 6) {
      setFieldError('password', 'Пароль — минимум 6 символов');
      ok = false;
    }

    if (isRegister) {
      if (!(data.name || '').trim()) {
        setFieldError('name', 'Введите имя');
        ok = false;
      }
      if (data.password2 !== data.password) {
        setFieldError('password2', 'Пароли не совпадают');
        ok = false;
      }
    }

    return ok ? data : null;
  }

  async function send(path, payload) {
    const res = await fetch(API + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    // Сервер всегда отвечает JSON { ok, message?, errors?, token?, user? }
    const body = await res.json().catch(() => ({}));
    return { status: res.status, body };
  }

  // Демо-режим: сервер недоступен (страница открыта как файл без node server.js).
  // Пользователи сохраняются в localStorage браузера, чтобы форму можно
  // было показать в действии; при запущенном сервере данные уходят на сервер.
  function demoUsers() {
    try { return JSON.parse(localStorage.getItem('demo-users') || '[]'); }
    catch { return []; }
  }

  function demoSave(users) {
    localStorage.setItem('demo-users', JSON.stringify(users));
  }

  function demoMode(data) {
    const users = demoUsers();
    const email = String(data.email || '').toLowerCase();

    if (isRegister) {
      if (users.some((u) => u.email === email)) {
        setFieldError('email', 'Этот email уже сохранён в демо-режиме');
        showMessage('Демо-режим: пользователь с таким email уже есть в браузере', 'warning');
        return;
      }
      users.push({ name: data.name, email, phone: data.phone || '', password: data.password });
      demoSave(users);
      localStorage.setItem('user', JSON.stringify({ name: data.name, email }));
      showMessage('Демо-режим: сервер не запущен, пользователь сохранён локально в браузере. Запустите «node server.js» и откройте http://localhost:3000, чтобы данные уходили на сервер', 'warning');
      setTimeout(() => { window.location.href = 'index.html'; }, 2500);
    } else {
      const user = users.find((u) => u.email === email && u.password === data.password);
      if (user) {
        localStorage.setItem('user', JSON.stringify({ name: user.name, email: user.email }));
        showMessage('Демо-режим: вход выполнен локально. Запустите «node server.js» и откройте http://localhost:3000 для работы с сервером', 'warning');
        setTimeout(() => { window.location.href = 'index.html'; }, 2500);
      } else {
        showMessage('Демо-режим: пользователь не найден. Сначала зарегистрируйтесь или запустите сервер «node server.js»', 'warning');
      }
    }
  }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = validate();
    if (!data) return;

    submitBtn.disabled = true;
    submitBtn.textContent = 'Отправляем…';

    try {
      const { status, body } = isRegister
        ? await send('/api/register', {
            name: data.name,
            email: data.email,
            phone: data.phone || '',
            password: data.password,
          })
        : await send('/api/login', { email: data.email, password: data.password });

      if (body.ok) {
        if (body.token) localStorage.setItem('token', body.token);
        if (body.user) localStorage.setItem('user', JSON.stringify(body.user));
        showMessage(body.message || 'Готово!', 'success');
        // Имитация перехода в личный кабинет после успешного ответа сервера
        setTimeout(() => { window.location.href = 'index.html'; }, 1200);
      } else if (status === 400 && body.errors) {
        Object.keys(body.errors).forEach((f) => setFieldError(f, body.errors[f]));
        showMessage('Проверьте правильность заполнения полей', 'error');
      } else {
        showMessage(body.message || 'Ошибка сервера, попробуйте позже', 'error');
      }
    } catch (err) {
      demoMode(data);
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = isRegister ? 'Зарегистрироваться' : 'Войти';
    }
  });
})();
