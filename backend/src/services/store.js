// Persistência simples em arquivo JSON (suficiente para o projeto de faculdade).
// Em produção: PostgreSQL + storage em nuvem.
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const DATA_DIR = path.join(__dirname, '..', '..', 'data'); // backend/data (ignorado pelo Git)
const UPLOAD_DIR = path.join(DATA_DIR, 'uploads');
const DB_FILE = path.join(DATA_DIR, 'solicitacoes.json');
fs.mkdirSync(UPLOAD_DIR, { recursive: true });

const EXT = { 'image/jpeg': '.jpg', 'image/png': '.png', 'image/webp': '.webp' };

function ler() {
  try { return JSON.parse(fs.readFileSync(DB_FILE, 'utf8')); } catch { return []; }
}
function gravar(lista) { fs.writeFileSync(DB_FILE, JSON.stringify(lista, null, 2)); }

const hashDe = (buffer) => crypto.createHash('sha256').update(buffer).digest('hex');
const buscarPorHash = (hash) => ler().find((s) => s.hash === hash);
const listar = (status) => ler().filter((s) => s.status === status).reverse();

function criar(dados, file) {
  const id = crypto.randomUUID();
  const arquivo = id + (EXT[file.mimetype] || '.jpg');
  fs.writeFileSync(path.join(UPLOAD_DIR, arquivo), file.buffer);
  const sol = { id, ...dados, arquivo, criadoEm: new Date().toISOString() };
  const lista = ler(); lista.push(sol); gravar(lista);
  return sol;
}

function marcarColetada(id) {
  const lista = ler();
  const sol = lista.find((s) => s.id === id && s.status === 'APROVADA');
  if (!sol) return null;
  sol.status = 'COLETADA'; sol.coletadaEm = new Date().toISOString();
  gravar(lista);
  return sol;
}

module.exports = { UPLOAD_DIR, hashDe, buscarPorHash, listar, criar, marcarColetada };
