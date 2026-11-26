# ColetaAI — Módulo de Inteligência Artificial & Integração Back-end

Módulo de inteligência artificial e back-end de integração do projeto **Coleta Certa**, responsável por analisar imagens e validar solicitações de coleta de resíduos.

O objetivo é identificar se uma imagem apresenta resíduos descartados em ambientes externos, aplicando regras de confiança mínima para aprovar ou rejeitar solicitações de coleta automaticamente.

---

## Tecnologias utilizadas

| Tecnologia          | Finalidade                                                        |
| ------------------- | ----------------------------------------------------------------- |
| Python 3.12+        | Linguagem principal do módulo de IA                               |
| PyTorch             | Treinamento e execução do modelo                                  |
| Torchvision         | Modelos pré-treinados e transformações de imagens                 |
| OpenCV              | Processamento de imagens                                          |
| Pillow              | Manipulação de imagens                                            |
| NumPy               | Operações numéricas                                               |
| Matplotlib          | Visualização de dados                                             |
| Scikit-learn        | Métricas e avaliação do modelo                                    |
| FastAPI             | API de inferência (porta `8000`)                                  |
| Uvicorn             | Servidor ASGI da API Python                                       |
| Node.js + Express 5 | Back-end principal e orquestração das solicitações (porta `3000`) |
| Multer + Axios      | Upload em memória e comunicação HTTP entre Node.js e Python       |
| Jupyter             | Experimentação e desenvolvimento                                  |

---

## Modelo de inteligência artificial

O projeto utiliza **MobileNetV3 Small** com **Transfer Learning**, aproveitando pesos pré-treinados para adaptar a rede à classificação de imagens de resíduos.

O modelo atual realiza uma classificação binária:

- `valida`: imagem considerada adequada para uma solicitação de coleta.
- `invalida`: imagem considerada inadequada para uma solicitação de coleta.

> **Importante:** a classificação atual ainda não possui uma terceira categoria para imagens inconclusivas. Além disso, o modelo é um protótipo e pode apresentar erros, especialmente em imagens fora dos padrões utilizados no treinamento.

---

## Bases de dados

Foram utilizadas duas bases públicas:

- **TACO (Trash Annotations in Context):** imagens de resíduos em diferentes contextos, com anotações de objetos.
- **WasteInsight:** imagens relacionadas a sacolas plásticas e resíduos.

As imagens foram analisadas e classificadas manualmente conforme sua adequação ao objetivo do projeto.

### Classificação das imagens

| Base de dados | Válidas | Inválidas | Inconclusivas |     Total |
| ------------- | ------: | --------: | ------------: | --------: |
| TACO          |     400 |       278 |           822 |     1.500 |
| WasteInsight  |      45 |         0 |           402 |       447 |
| **Total**     | **445** |   **278** |     **1.224** | **1.947** |

As imagens inconclusivas foram excluídas do treinamento binário.

O arquivo `classificacoes_final.csv` contém os registros das classificações realizadas e é utilizado durante a preparação do conjunto de treinamento.

---

## Resultados do modelo

O treinamento foi realizado durante 10 épocas, utilizando CPU.

| Métrica                                  | Resultado |
| ---------------------------------------- | --------: |
| Acurácia na validação (melhor resultado) |    92,16% |
| Acurácia no teste                        |    95,05% |
| Imagens corretas no teste                | 96 de 101 |

A avaliação utiliza um conjunto de teste separado dos dados de treinamento.

> **Observação:** os resultados representam o desempenho sobre o conjunto de teste utilizado. Eles não garantem a mesma precisão em situações reais, pois o conjunto é relativamente pequeno e possui limitações de variedade.

---

## Estrutura do projeto

```text
ColetaAI/
│
├── api/
│   ├── __init__.py
│   ├── imagem.py         # validação da imagem e transformações
│   ├── main.py           # rotas da API (FastAPI)
│   └── modelo.py         # carregamento do modelo e inferência
│
├── backend/              # Back-end principal em Node.js (Express)
│   ├── src/
│   │   ├── config/
│   │   │   └── upload.js              # configuração do Multer (limite 10 MB)
│   │   ├── controllers/
│   │   │   └── solicitacaoController.js # orquestra upload e retorno HTTP
│   │   ├── routes/
│   │   │   └── solicitacaoRoutes.js   # rota POST /api/solicitacoes
│   │   ├── services/
│   │   │   └── iaService.js           # integração HTTP + regra score >= 0.70
│   │   └── server.js                  # servidor Express na porta 3000
│   ├── .env                           # variáveis de ambiente (não vai para o Git)
│   ├── package.json
│   └── package-lock.json
│
├── data/                 # não vai para o Git
│   ├── TACO/
│   ├── TACO_previews/
│   ├── WasteInsight/
│   └── processado/
│
├── models/
│
├── src/
│   ├── inspect_dataset.py
│   ├── inspect_wasteinsight.py
│   ├── preview_dataset.py
│   └── preview_wasteinsight.py
│
├── mobilenetv3_coletacerta.pth   # modelo treinado (não vai para o Git)
│
├── avaliar.py
├── classificacoes_final.csv
├── preparar_dataset.py
├── testar_imagem.py
├── treinar.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

### Principais arquivos

| Arquivo                                          | Responsabilidade                                                                           |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------ |
| `api/main.py`                                    | Define as rotas da API Python (`/`, `/health` e `/validar-foto`).                          |
| `api/imagem.py`                                  | Valida a imagem recebida (formato, tamanho, integridade) e a converte em tensor.           |
| `api/modelo.py`                                  | Carrega o modelo treinado na inicialização da API e executa a inferência.                  |
| `backend/src/services/iaService.js`              | Envia a imagem para a API Python e aplica o limiar mínimo de confiança (`score >= 0.70`).  |
| `backend/src/controllers/solicitacaoController.js` | Aprova (`201`) ou rejeita (`422`) a solicitação de coleta com base na análise da IA.     |
| `classificacoes_final.csv`                       | Registra a classificação das imagens utilizadas no projeto.                                |
| `preparar_dataset.py`                            | Organiza as imagens classificadas e separa os conjuntos de treinamento, validação e teste. |
| `treinar.py`                                     | Executa o treinamento da MobileNetV3 Small.                                                |
| `avaliar.py`                                     | Avalia o modelo utilizando o conjunto de teste e apresenta as métricas.                    |
| `testar_imagem.py`                               | Permite testar a classificação de uma imagem individual, sem a API.                        |
| `src/inspect_dataset.py`                         | Script auxiliar para inspeção do dataset TACO.                                             |
| `src/inspect_wasteinsight.py`                    | Script auxiliar para inspeção do WasteInsight.                                             |
| `src/preview_dataset.py`                         | Gera prévias visuais do TACO.                                                              |
| `src/preview_wasteinsight.py`                    | Gera prévias visuais do WasteInsight.                                                      |

---

## Configuração do ambiente

### 1. Pré-requisitos

- **Python 3.12 ou superior.** Em versões mais antigas (como 3.11), o `pip install` falha, porque o `requirements.txt` usa pacotes que exigem Python 3.12+.
- **Node.js 18 ou superior** (para o back-end principal na pasta `backend/`).
- Git.
- Um editor de código, como Visual Studio Code.

### 2. Clonar o repositório

```bash
git clone URL_DO_REPOSITORIO
cd ColetaAI
```

### 3. Configurar o ambiente Python (IA)

Crie e ative o ambiente virtual na raiz `ColetaAI`:

```bash
python -m venv venv
```

Windows:

```powershell
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

Instale as dependências Python:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurar o ambiente Node.js (Back-end Principal)

Entre na pasta `backend`, instale as dependências e crie o arquivo `.env`:

```bash
cd backend
npm install
```

Crie o arquivo `backend/.env` com as seguintes variáveis:

```env
PORT=3000
IA_API_URL=http://localhost:8000
CONFIDENCE_THRESHOLD=0.70
```

---

## Executar os serviços e testar imagens

Para testar o fluxo completo da aplicação, mantenha **dois terminais abertos** simultaneamente (um para a API Python e outro para o servidor Node.js).

### 1. Coloque o modelo treinado na raiz do projeto

O arquivo do modelo **não vem pelo Git** (arquivos `.pth` são ignorados). Ele precisa estar **na raiz de `ColetaAI`**, ao lado de `treinar.py` e `avaliar.py`, com este nome exato:

```text
ColetaAI/mobilenetv3_coletacerta.pth
```

### 2. Terminal 1 — Subir a API Python (Porta 8000)

Na raiz `ColetaAI`, com `(venv)` ativo:

```bash
python -m uvicorn api.main:app --reload
```

Quando aparecer `Application startup complete.`, a API de IA estará online em `http://localhost:8000`.

### 3. Terminal 2 — Subir o Back-end Node.js (Porta 3000)

Na pasta `ColetaAI/backend`:

```bash
npm run dev
```

Quando aparecer `Servidor Coleta Certa rodando em http://localhost:3000`, o back-end principal estará pronto para receber requisições.

---

### 4. Como testar o envio de imagens

#### Opção A: Testar o fluxo completo (Node.js → API Python + Regra de Negócio)

Envia a imagem para o back-end principal (`POST /api/solicitacoes`), que consulta a IA e aplica o limiar mínimo de confiança (`score >= 0.70`) para aprovar ou rejeitar o pedido.

No terminal (Windows CMD / PowerShell use `curl.exe`):

```bash
curl.exe -X POST http://localhost:3000/api/solicitacoes -F "imagem=@C:\caminho\para\sua_foto.jpg" -F "endereco=Rua Exemplo, 123 - Paulista/PE"
```

*Dica: Se o terminal já estiver aberto na mesma pasta da foto, basta passar `@sua_foto.jpg`.*

- **Exemplo de retorno aprovado (HTTP `201`):**

```json
{
  "mensagem": "Solicitação de coleta aprovada e criada com sucesso!",
  "solicitacao": {
    "id": 1732640000000,
    "status": "APROVADA",
    "endereco": "Rua Exemplo, 123 - Paulista/PE",
    "imagemOriginal": "foto_lixo.jpg",
    "analiseIA": {
      "classificacao": "valida",
      "confiancaAplicada": 0.9412,
      "limiarMinimo": 0.7,
      "probabilidades": {
        "invalida": 0.0588,
        "valida": 0.9412
      }
    }
  }
}
```

- **Exemplo de retorno rejeitado (HTTP `422`):**

```json
{
  "mensagem": "Solicitação de coleta rejeitada na validação automática.",
  "status": "REJEITADA",
  "motivo": "A imagem enviada não apresenta resíduos válidos para solicitação de coleta.",
  "analiseIA": {
    "classificacao": "invalida",
    "confiancaAplicada": 0.9314,
    "limiarMinimo": 0.7,
    "probabilidades": {
      "invalida": 0.9314,
      "valida": 0.0686
    }
  }
}
```

#### Opção B: Testar diretamente na API Python (Swagger ou Terminal)

**Pelo navegador (Swagger):**
1. Abra `http://localhost:8000/docs`.
2. Clique em **POST /validar-foto** → **Try it out**.
3. Em **imagem**, selecione uma foto (JPEG, PNG ou WebP, até 10 MB) e clique em **Execute**.

**Pelo terminal:**

```bash
curl.exe -X POST http://localhost:8000/validar-foto -F "imagem=@C:\caminho\para\sua_foto.jpg"
```

---

### Rotas da API Python (`http://localhost:8000`)

| Método | Rota            | Descrição                                                                               |
| ------ | --------------- | --------------------------------------------------------------------------------------- |
| GET    | `/`             | Status da API.                                                                          |
| GET    | `/health`       | Verificação de integridade.                                                             |
| POST   | `/validar-foto` | Recebe uma imagem (campo multipart `imagem`), valida, classifica e retorna o resultado. |

### Rotas do Back-end Node.js (`http://localhost:3000`)

| Método | Rota                | Descrição                                                                                  |
| ------ | ------------------- | ------------------------------------------------------------------------------------------ |
| GET    | `/health`           | Verifica status do servidor Node.js e URL configurada da API de IA.                        |
| POST   | `/api/solicitacoes` | Recebe `imagem` + dados do local, valida via IA (`score >= 0.70`) e aprova/rejeita pedido. |

### Respostas de erro

| Situação                        | Código | Resposta                                                                       |
| ------------------------------- | -----: | ------------------------------------------------------------------------------ |
| Arquivo vazio                   |    400 | `Arquivo vazio.`                                                               |
| Imagem corrompida ou incompleta |    400 | `Imagem corrompida ou incompleta.`                                             |
| Acima de 10 MB                  |    413 | `Arquivo excede o tamanho máximo de 10 MB.`                                    |
| Formato não suportado           |    415 | `Formato não suportado. Envie uma imagem JPEG, PNG ou WebP.`                   |
| Solicitação rejeitada pela IA   |    422 | `Solicitação de coleta rejeitada na validação automática.`                     |
| API de IA indisponível          |    503 | `O serviço de Inteligência Artificial (ColetaAI) está indisponível no momento.` |

### Problemas comuns

| Erro                                                | Causa provável                                                              |
| --------------------------------------------------- | --------------------------------------------------------------------------- |
| `FileNotFoundError ... mobilenetv3_coletacerta.pth` | O modelo não está na raiz de `ColetaAI`.                                    |
| `ModuleNotFoundError: No module named 'api'`        | O comando não foi executado dentro da pasta `ColetaAI`.                     |
| `No module named 'torch'` (ou `fastapi`)            | O ambiente virtual não está ativo ou as dependências não foram instaladas.  |
| `pip install` falha com `numpy==2.5.4`              | O Python é anterior ao 3.12. Recrie o ambiente com Python 3.12 ou superior. |
| Status `503` ao chamar `/api/solicitacoes`          | O servidor Python (porta `8000`) não está rodando em segundo plano.         |

---

## Preparação dos dados

Os conjuntos de imagens não são armazenados no Git. Portanto, antes de executar o treinamento, é necessário obter as bases de dados e organizá-las dentro da pasta `data/`.

Estrutura esperada:

- `data/TACO/`: imagens e arquivo de anotações do TACO.
- `data/WasteInsight/`: imagens separadas nos diretórios `train`, `valid` e `test`.
- `classificacoes_final.csv`: arquivo de classificações presente na raiz do projeto.

Com os dados organizados, execute:

```bash
python preparar_dataset.py
```

O script utiliza as classificações para selecionar as imagens válidas e inválidas, excluindo as inconclusivas, e cria os conjuntos necessários em `data/processado/`.

### Distribuição preparada

| Conjunto    | Imagens |
| ----------- | ------: |
| Treinamento |     509 |
| Validação   |     102 |
| Teste       |     101 |
| **Total**   | **712** |

---

## Treinamento do modelo

Com o conjunto de dados preparado, execute:

```bash
python treinar.py
```

O script realiza o treinamento da MobileNetV3 Small utilizando Transfer Learning.

Ao final, o modelo treinado é salvo em:

```text
models/mobilenetv3_coletacerta.pth
```

O treinamento utiliza o melhor resultado de validação para salvar o checkpoint do modelo.

> Para usar o modelo na API, copie o arquivo gerado para a raiz do projeto (`ColetaAI/mobilenetv3_coletacerta.pth`).

---

## Avaliação do modelo

Para avaliar o desempenho do modelo utilizando o conjunto de teste:

```bash
python avaliar.py
```

O script apresenta métricas como:

- Acurácia.
- Precisão.
- Recall.
- F1-score.
- Matriz de confusão.

A avaliação deve ser executada após o treinamento e a geração do arquivo do modelo.

---

## Testar uma imagem individual (sem API)

Para testar uma imagem utilizando o modelo treinado diretamente via script Python:

```bash
python testar_imagem.py
```

O programa solicitará o caminho da imagem. Informe o caminho completo, por exemplo:

```text
C:\Users\Usuario\Pictures\imagem.jpg
```

O resultado apresenta a classe prevista pelo modelo e as probabilidades correspondentes.

> Este script e o `avaliar.py` procuram o modelo em `models/mobilenetv3_coletacerta.pth`, enquanto a API procura na raiz do projeto. Se for usar os dois, mantenha uma cópia do arquivo em cada lugar.

---

## Observações importantes

- As pastas `data/` e `node_modules/`, os arquivos `.env` e os pesos `.pth` são ignorados pelo Git. **Não faça commit desses arquivos.**
- O modelo treinado precisa ser gerado localmente por meio do script `treinar.py` ou disponibilizado separadamente.
- A API carrega o modelo uma única vez, na inicialização. Se o arquivo do modelo for trocado, reinicie a API.

---

## Próximas etapas

- Persistir as solicitações aprovadas e rejeitadas no banco de dados PostgreSQL.
- Implementar listagem (`GET /api/solicitacoes`) para o painel administrativo/coletor.
- Avaliar a inclusão de uma terceira categoria para imagens inconclusivas.

---

**ColetaAI — Módulo de Inteligência Artificial e Integração do Coleta Certa.**