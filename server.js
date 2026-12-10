/**
 * WHY NOT? flower bar — сервер раздачи статики и API регистрации/авторизации.
 * Без внешних зависимостей: только встроенные модули Node.js.
 *
 * Запуск:  node server.js
 * Сайт:    http://localhost:3000
 */
const http = require('http');
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const PORT = process.env.PORT || 3000;
const ROOT = __dirname;
const USERS_FILE = path.join(ROOT, 'data', 'users.json');

/* ---------------- Работа с пользователями ---------------- */

function loadUsers() {
  try {
    return JSON.parse(fs.readFileSync(USERS_FILE, 'utf8'));
  } catch {
    return [];
  }
}

function saveUsers(users) {
  fs.mkdirSync(path.dirname(USERS_FILE), { recursive: true });
  fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2));
}

function hashPassword(password, salt) {
  salt = salt || crypto.randomBytes(16).toString('hex');
  const hash = crypto.scryptSync(password, salt, 64).toString('hex');
  return { salt, hash };
}

function publicUser(user) {
  return { id: user.id, name: user.name, email: user.email, phone: user.phone };
}

const SESSIONS_FILE = path.join(ROOT, 'data', 'sessions.json');

function saveSession(token, userId) {
  const sessions = loadSessions();
  sessions[token] = userId;
  fs.writeFileSync(SESSIONS_FILE, JSON.stringify(sessions, null, 2));
}

/* ---------------- API ---------------- */

function validateRegister(body) {
  const errors = {};
  const emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  if (!body.name || !String(body.name).trim()) errors.name = 'Введите имя';
  if (!body.email || !emailRe.test(body.email)) errors.email = 'Введите корректный email';
  if (!body.password || String(body.password).length < 6) errors.password = 'Пароль — минимум 6 символов';
  return errors;
}

function readBody(req) {
  return new Promise((resolve, reject) => {
    let raw = '';
    req.on('data', (chunk) => {
      raw += chunk;
      if (raw.length > 1e6) { req.destroy(); reject(new Error('Payload too large')); }
    });
    req.on('end', () => {
      try {
        resolve(raw ? JSON.parse(raw) : {});
      } catch {
        resolve({});
      }
    });
    req.on('error', reject);
  });
}

function sendJson(res, status, data) {
  const payload = JSON.stringify(data);
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization',
  });
  res.end(payload);
}

async function handleApi(req, res, pathname) {
  if (req.method === 'OPTIONS') return sendJson(res, 204, {});

  if (req.method === 'POST' && pathname === '/api/register') {
    const body = await readBody(req);
    const errors = validateRegister(body);
    if (Object.keys(errors).length) {
      return sendJson(res, 400, { ok: false, message: 'Проверьте поля формы', errors });
    }

    const users = loadUsers();
    const email = String(body.email).toLowerCase().trim();
    if (users.some((u) => u.email === email)) {
      return sendJson(res, 400, {
        ok: false,
        message: 'Пользователь с таким email уже зарегистрирован',
        errors: { email: 'Этот email уже занят' },
      });
    }

    const { salt, hash } = hashPassword(String(body.password));
    const user = {
      id: crypto.randomUUID(),
      name: String(body.name).trim(),
      email,
      phone: String(body.phone || '').trim(),
      salt,
      hash,
      createdAt: new Date().toISOString(),
    };
    users.push(user);
    saveUsers(users);

    const token = crypto.randomBytes(24).toString('hex');
    saveSession(token, user.id);
    return sendJson(res, 201, {
      ok: true,
      message: 'Регистрация прошла успешно!',
      token,
      user: publicUser(user),
    });
  }

  if (req.method === 'POST' && pathname === '/api/login') {
    const body = await readBody(req);
    const email = String(body.email || '').toLowerCase().trim();
    const password = String(body.password || '');

    const users = loadUsers();
    const user = users.find((u) => u.email === email);
    if (!user) {
      return sendJson(res, 401, { ok: false, message: 'Неверный email или пароль' });
    }

    const { hash } = hashPassword(password, user.salt);
    const stored = Buffer.from(user.hash, 'hex');
    const given = Buffer.from(hash, 'hex');
    if (stored.length !== given.length || !crypto.timingSafeEqual(stored, given)) {
      return sendJson(res, 401, { ok: false, message: 'Неверный email или пароль' });
    }

    const token = crypto.randomBytes(24).toString('hex');
    saveSession(token, user.id);
    return sendJson(res, 200, {
      ok: true,
      message: 'Вы вошли в личный кабинет',
      token,
      user: publicUser(user),
    });
  }

  if (req.method === 'GET' && pathname === '/api/me') {
    // Пример защищённого запроса: заголовок Authorization: Bearer <token>
    const auth = req.headers.authorization || '';
    const token = auth.startsWith('Bearer ') ? auth.slice(7) : null;
    if (!token) return sendJson(res, 401, { ok: false, message: 'Требуется авторизация' });

    const sessions = loadSessions();
    const userId = sessions[token];
    const user = userId && loadUsers().find((u) => u.id === userId);
    if (!user) return sendJson(res, 401, { ok: false, message: 'Сессия недействительна' });

    return sendJson(res, 200, { ok: true, user: publicUser(user) });
  }

  if (req.method === 'GET' && pathname === '/api/users') {
    // Учебный эндпоинт: список зарегистрированных пользователей (без паролей)
    return sendJson(res, 200, { ok: true, users: loadUsers().map(publicUser) });
  }

  return sendJson(res, 404, { ok: false, message: 'Не найдено' });
}

function loadSessions() {
  try {
    return JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'sessions.json'), 'utf8'));
  } catch {
    return {};
  }
}

/* ---------------- Раздача статики ---------------- */

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.ico': 'image/x-icon',
  '.json': 'application/json; charset=utf-8',
};

function serveStatic(req, res, pathname) {
  let filePath = path.normalize(path.join(ROOT, pathname));
  if (!filePath.startsWith(ROOT)) {
    res.writeHead(403);
    return res.end('Forbidden');
  }
  if (fs.existsSync(filePath) && fs.statSync(filePath).isDirectory()) {
    filePath = path.join(filePath, 'index.html');
  }

  fs.readFile(filePath, (err, content) => {
    if (err) {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
      return res.end('404 — страница не найдена');
    }
    const ext = path.extname(filePath).toLowerCase();
    res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
    res.end(content);
  });
}

/* ---------------- Сервер ---------------- */

const server = http.createServer(async (req, res) => {
  const pathname = decodeURIComponent(new URL(req.url, `http://${req.headers.host}`).pathname);

  try {
    if (pathname.startsWith('/api/')) {
      await handleApi(req, res, pathname);
    } else {
      serveStatic(req, res, pathname === '/' ? '/index.html' : pathname);
    }
  } catch (err) {
    sendJson(res, 500, { ok: false, message: 'Внутренняя ошибка сервера' });
  }
});

server.listen(PORT, () => {
  console.log(`WHY NOT? flower bar запущен: http://localhost:${PORT}`);
});
