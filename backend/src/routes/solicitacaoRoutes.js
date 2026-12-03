const express = require('express');
const upload = require('../config/upload');
const { criarSolicitacao, listarSolicitacoes, marcarColetada } = require('../controllers/solicitacaoController');

const router = express.Router();

router.post('/solicitacoes', upload.single('imagem'), criarSolicitacao);
router.get('/solicitacoes', listarSolicitacoes);
router.patch('/solicitacoes/:id/coletar', marcarColetada);

module.exports = router;
