const axios = require('axios');

const IA_API_URL = process.env.IA_API_URL || 'http://localhost:8000';
// >= LIMIAR_APROVACAO: aprovada | entre os dois: revisão manual | abaixo: rejeitada
const LIMIAR_APROVACAO = parseFloat(process.env.CONFIDENCE_THRESHOLD || '0.70');
const LIMIAR_REVISAO = parseFloat(process.env.REVIEW_THRESHOLD || '0.40');

function decidir(scoreValida) {
  if (scoreValida >= LIMIAR_APROVACAO) return 'APROVADA';
  if (scoreValida >= LIMIAR_REVISAO) return 'EM_REVISAO';
  return 'REJEITADA';
}

const MOTIVOS = {
  APROVADA: 'Lixo identificado na foto.',
  EM_REVISAO: 'Não foi possível confirmar o lixo com segurança. A foto ficou em revisão.',
  REJEITADA: 'A foto não parece mostrar lixo para coleta. Tire outra, mais próxima e nítida.',
};

async function analisarImagemResiduos(file) {
  const formData = new FormData();
  formData.append('imagem', new Blob([file.buffer], { type: file.mimetype }), file.originalname);

  try {
    const { data } = await axios.post(`${IA_API_URL}/validar-foto`, formData, { timeout: 15000 });
    const scoreValida = data.probabilidades?.valida ?? 0;
    const status = decidir(scoreValida);
    return {
      status,
      motivo: MOTIVOS[status],
      ia: {
        classificacao: data.classificacao,
        scoreValida,
        limiarAprovacao: LIMIAR_APROVACAO,
        limiarRevisao: LIMIAR_REVISAO,
        probabilidades: data.probabilidades,
      },
    };
  } catch (error) {
    if (error.response) {
      const err = new Error(error.response.data?.detail || 'Falha na validação da imagem pela IA.');
      err.statusCode = error.response.status;
      throw err;
    }
    const err = new Error('O serviço de IA (ColetaAI) está indisponível no momento.');
    err.statusCode = 503;
    throw err;
  }
}

module.exports = { analisarImagemResiduos, decidir };
