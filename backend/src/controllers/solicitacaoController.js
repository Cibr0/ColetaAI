const { analisarImagemResiduos } = require('../services/iaService');
const store = require('../services/store');

const HTTP = { APROVADA: 201, EM_REVISAO: 202, REJEITADA: 422 };
const MENSAGEM = {
  APROVADA: 'Solicitação aprovada! O coletor já pode ver este ponto no mapa.',
  EM_REVISAO: 'Sua foto ficou em revisão. Se puder, envie outra mais nítida.',
  REJEITADA: 'Solicitação rejeitada na validação automática.',
};

const publica = ({ hash, arquivo, ...resto }) => ({ ...resto, imagemUrl: `/uploads/${arquivo}` });

async function criarSolicitacao(req, res) {
  try {
    if (!req.file) {
      return res.status(400).json({ erro: 'É obrigatório enviar uma imagem no campo "imagem".' });
    }
    const latitude = Number(req.body.latitude);
    const longitude = Number(req.body.longitude);
    if (!req.body.latitude || !req.body.longitude || !Number.isFinite(latitude) ||
        !Number.isFinite(longitude) || Math.abs(latitude) > 90 || Math.abs(longitude) > 180) {
      return res.status(400).json({ erro: 'Informe latitude e longitude válidas.' });
    }

    const hash = store.hashDe(req.file.buffer);
    if (store.buscarPorHash(hash)) {
      return res.status(409).json({ erro: 'Esta foto já foi enviada. Tire uma foto nova do local.' });
    }

    const ia = await analisarImagemResiduos(req.file);
    const sol = store.criar({
      hash,
      status: ia.status,
      motivo: ia.motivo,
      endereco: req.body.endereco || 'Não informado',
      descricao: req.body.descricao || '',
      latitude,
      longitude,
      analiseIA: ia.ia,
    }, req.file);

    return res.status(HTTP[ia.status]).json({
      mensagem: MENSAGEM[ia.status],
      status: ia.status,
      motivo: ia.motivo,
      analiseIA: ia.ia,
      solicitacao: publica(sol),
    });
  } catch (error) {
    return res.status(error.statusCode || 500).json({
      erro: error.message || 'Erro interno ao processar a solicitação.',
    });
  }
}

// Mapa do coletor: por padrão só as aprovadas ainda não coletadas
function listarSolicitacoes(req, res) {
  const status = String(req.query.status || 'APROVADA').toUpperCase();
  res.json(store.listar(status).map(publica));
}

function marcarColetada(req, res) {
  const sol = store.marcarColetada(req.params.id);
  if (!sol) return res.status(404).json({ erro: 'Solicitação aprovada não encontrada.' });
  res.json(publica(sol));
}

module.exports = { criarSolicitacao, listarSolicitacoes, marcarColetada };
