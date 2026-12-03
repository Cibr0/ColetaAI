# ColetaAI — Módulo de Inteligência Artificial & Integração Back-end

Módulo de inteligência artificial e back-end de integração do projeto **Coleta Certa**, responsável por analisar imagens e validar solicitações de coleta de resíduos.

No Coleta Certa, o usuário coloca o próprio lixo do lado de fora de casa e tira uma foto. A IA verifica se a foto mostra lixo e, se for válida, a solicitação é aprovada e o coletor passa a ver o ponto no mapa. Solicitações com baixa confiança vão para revisão ou são rejeitadas, conforme os limiares de confiança configurados.

## Início rápido: testar a IA no navegador

Com o ambiente já configurado (veja "Configuração do ambiente") e o modelo em `models/mobilenetv3_coletacerta.pth`:

1. Abra o terminal na **raiz** do projeto (`ColetaAI`, e não em `backend/`) e ative o ambiente virtual:

   ```bash
   venv\Scripts\activate
   ```

2. Inicie a API:

   ```bash
   python -m uvicorn api.main:app --reload
   ```

3. Quando o terminal mostrar `Coleta AI pronta!`, abra no navegador **http://localhost:8000**.
4. Na página, escolha uma imagem e clique em **Analisar imagem**. O resultado mostra se a IA reconhece lixo e a confiança em porcentagem.

Para parar a API, use `Ctrl+C` no terminal. O back-end Node.js **não** é necessário para esse teste.

## Tecnologias utilizadas

| Tecnologia             | Finalidade                                                      |
| ---------------------- | --------------------------------------------------------------- |
| Python 3.12+           | Linguagem principal do módulo de IA                             |
| PyTorch                | Treinamento e execução do modelo                                |
| Torchvision            | Modelos pré-treinados e transformações de imagens               |
| OpenCV                 | Processamento de imagens                                        |
| Pillow                 | Manipulação de imagens                                          |
| NumPy                  | Operações numéricas                                             |
| Matplotlib             | Visualização de dados                                           |
| Scikit-learn           | Métricas e avaliação do modelo                                  |
| FastAPI                | API de inferência (porta 8000)                                  |
| Uvicorn                | Servidor ASGI da API Python                                     |
| Node.js + Express 5    | Back-end principal e orquestração das solicitações (porta 3000) |
| Multer + Axios         | Upload em memória e comunicação HTTP entre Node.js e Python     |
| Pytest / `node --test` | Testes da API Python e da regra de decisão do back-end          |
| Jupyter                | Experimentação e desenvolvimento                                |

## Modelo de inteligência artificial

O projeto utiliza **MobileNetV3 Small** com Transfer Learning, aproveitando pesos pré-treinados para adaptar a rede à classificação de imagens de resíduos.

O modelo realiza uma classificação binária:

- `valida`: imagem considerada lixo adequado para uma solicitação de coleta.
- `invalida`: imagem considerada inadequada para uma solicitação de coleta.

O back-end Node.js transforma a probabilidade da classe `valida` em três decisões:

| Probabilidade de `valida`                                      | Decisão      | HTTP |
| -------------------------------------------------------------- | ------------ | ---- |
| `>= CONFIDENCE_THRESHOLD` (padrão 0,70)                        | `APROVADA`   | 201  |
| entre `REVIEW_THRESHOLD` (padrão 0,40) e o limiar de aprovação | `EM_REVISAO` | 202  |
| `< REVIEW_THRESHOLD`                                           | `REJEITADA`  | 422  |

Os limiares 0,70 e 0,40 são valores iniciais e ainda não foram calibrados. Use a tabela de limiares do `avaliar.py` para ajustá-los.

### Pré-processamento

O arquivo `preprocessamento.py` é a fonte única das transformações. Treino, avaliação, `testar_imagem.py` e a API usam o mesmo código: correção de rotação EXIF (fotos de celular), conversão para RGB, redimensionamento para 224x224 e normalização. Isso evita diferenças entre o que o modelo viu no treino e o que recebe em produção.

### Limitações conhecidas

O modelo é um **protótipo** e pode apresentar erros, especialmente em imagens fora dos padrões do treinamento.

- Os dados de treino vêm de TACO (lixo espalhado, em ambientes variados) e WasteInsight (sacolas plásticas). Eles **não** representam bem o caso de uso final: sacos, lixeiras e caixas deixados na porta ou na calçada.
- Por isso, imagens como um rio cheio de lixo ou lixo dentro de casa podem ser classificadas como `valida`, pois o modelo aprendeu "tem lixo na imagem", e não "lixo deixado para coleta fora de casa".
- A latitude e a longitude não resolvem esse problema: o GPS não distingue o interior de uma casa da calçada nem um rio de um saco na porta.
- O conjunto de teste usado nas métricas abaixo contém só imagens do TACO e apenas casos claros (as inconclusivas foram excluídas).

## Bases de dados

Foram utilizadas duas bases públicas:

- **TACO (Trash Annotations in Context):** imagens de resíduos em diferentes contextos, com anotações de objetos.
- **WasteInsight:** imagens relacionadas a sacolas plásticas e resíduos.

As imagens foram analisadas e classificadas manualmente conforme sua adequação ao objetivo do projeto.

| Base de dados | Válidas | Inválidas | Inconclusivas |     Total |
| ------------- | ------: | --------: | ------------: | --------: |
| TACO          |     400 |       278 |           822 |     1.500 |
| WasteInsight  |      45 |         0 |           402 |       447 |
| **Total**     | **445** |   **278** |     **1.224** | **1.947** |

As imagens inconclusivas foram excluídas do treinamento binário. O arquivo `classificacoes_final.csv` contém os registros e é usado na preparação do conjunto. No WasteInsight, as 45 imagens válidas correspondem a 23 fotos originais (o Roboflow gera versões aumentadas); elas entram apenas no treino.

## Resultados do modelo atual

Os números abaixo são do modelo treinado com a **versão anterior** do pipeline (10 épocas, CPU, divisão aleatória por imagem). Os scripts atuais mudaram (veja "Treinamento do modelo"), então ao retreinar os resultados serão diferentes e esta seção deve ser atualizada.

| Métrica                                  | Resultado                                      |
| ---------------------------------------- | ---------------------------------------------- |
| Acurácia na validação (melhor resultado) | 92,16%                                         |
| Acurácia no teste                        | 95,05% (96 de 101)                             |
| Aprovações indevidas no teste            | 4 imagens inválidas classificadas como válidas |

Com apenas 101 imagens de teste, a margem de erro é grande (intervalo aproximado de 89% a 98%). Os resultados não garantem a mesma precisão em situações reais.

## Estrutura do projeto

```
ColetaAI/
│
├── api/
│   ├── __init__.py
│   ├── demo.html          # página de teste da IA (GET /demo)
│   ├── imagem.py          # validação da imagem e conversão em tensor
│   ├── main.py            # rotas da API (FastAPI)
│   └── modelo.py          # carregamento do modelo e inferência
│
├── backend/               # Back-end principal em Node.js (Express)
│   ├── src/
│   │   ├── config/
│   │   │   └── upload.js                  # configuração do Multer (limite 10 MB)
│   │   ├── controllers/
│   │   │   └── solicitacaoController.js   # upload, decisão e respostas HTTP
│   │   ├── routes/
│   │   │   └── solicitacaoRoutes.js       # rotas /api/solicitacoes
│   │   ├── services/
│   │   │   ├── iaService.js               # integração HTTP + regra de decisão
│   │   │   └── store.js                   # persistência em arquivo JSON
│   │   └── server.js                      # servidor Express na porta 3000
│   ├── test/
│   │   └── decisao.test.js                # testes da regra de decisão
│   ├── data/                              # solicitações e fotos salvas (não vai para o Git)
│   ├── .env                               # variáveis de ambiente (não vai para o Git)
│   ├── .env.example                       # modelo do .env
│   ├── package.json
│   └── package-lock.json
│
├── data/                  # não vai para o Git
│   ├── TACO/
│   ├── TACO_previews/
│   ├── WasteInsight/
│   ├── proprias/          # (opcional) fotos próprias: valida/ e invalida/
│   ├── proprias_teste/    # (opcional) fotos próprias só para teste: valida/ e invalida/
│   └── processado/        # gerado por preparar_dataset.py
│
├── models/
│   └── mobilenetv3_coletacerta.pth   # modelo treinado (não vai para o Git)
│
├── src/
│   ├── inspect_dataset.py
│   ├── inspect_wasteinsight.py
│   ├── preview_dataset.py
│   └── preview_wasteinsight.py
│
├── tests/
│   └── test_api.py        # testes da API Python (pytest)
│
├── avaliar.py
├── classificacoes_final.csv
├── conftest.py
├── preparar_dataset.py
├── preprocessamento.py
├── testar_imagem.py
├── treinar.py
│
├── .gitignore
├── README.md
├── requirements.txt
└── requirements-dev.txt
```

### Principais arquivos

| Arquivo                                            | Responsabilidade                                                                      |
| -------------------------------------------------- | ------------------------------------------------------------------------------------- |
| `preprocessamento.py`                              | Transformações compartilhadas entre treino, avaliação, testes e API.                  |
| `api/main.py`                                      | Rotas da API Python (`/` → `/demo`, `/health`, `/demo` e `/validar-foto`).            |
| `api/imagem.py`                                    | Valida a imagem recebida (formato, tamanho, integridade) e a converte em tensor.      |
| `api/modelo.py`                                    | Carrega o modelo na inicialização da API e executa a inferência.                      |
| `api/demo.html`                                    | Página simples: escolher uma imagem e ver se a IA reconhece lixo.                     |
| `backend/src/services/iaService.js`                | Envia a imagem para a API Python e decide entre aprovada, em revisão ou rejeitada.    |
| `backend/src/services/store.js`                    | Salva solicitações (JSON) e fotos em `backend/data/`; detecta foto repetida por hash. |
| `backend/src/controllers/solicitacaoController.js` | Cria, lista e marca solicitações como coletadas.                                      |
| `classificacoes_final.csv`                         | Registra a classificação das imagens usadas no projeto.                               |
| `preparar_dataset.py`                              | Organiza as imagens e separa treino, validação e teste.                               |
| `treinar.py`                                       | Treina a MobileNetV3 Small.                                                           |
| `avaliar.py`                                       | Avalia o modelo no conjunto de teste (métricas, ROC-AUC, tabela de limiares e erros). |
| `testar_imagem.py`                                 | Classifica uma imagem individual, sem a API.                                          |
| `src/*.py`                                         | Scripts auxiliares de inspeção e prévia dos datasets.                                 |

## Configuração do ambiente

### 1. Pré-requisitos

- Python 3.12 ou superior. Em versões mais antigas (como 3.11), o `pip install` falha, porque o `requirements.txt` usa pacotes que exigem Python 3.12+.
- Node.js 18 ou superior (para o back-end na pasta `backend/`).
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

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

Instale as dependências:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt   # opcional: pytest e httpx, para os testes
```

### 4. Configurar o ambiente Node.js (back-end)

```bash
cd backend
npm install
```

Crie o arquivo `backend/.env` (há um modelo em `backend/.env.example`):

```
PORT=3000
IA_API_URL=http://localhost:8000
CONFIDENCE_THRESHOLD=0.70
REVIEW_THRESHOLD=0.40
```

### Variáveis de ambiente

| Variável               | Onde   | Padrão                  | Descrição                                                                        |
| ---------------------- | ------ | ----------------------- | -------------------------------------------------------------------------------- |
| `PORT`                 | Node   | `3000`                  | Porta do back-end.                                                               |
| `IA_API_URL`           | Node   | `http://localhost:8000` | URL da API Python.                                                               |
| `CONFIDENCE_THRESHOLD` | Node   | `0.70`                  | Probabilidade mínima de `valida` para aprovar.                                   |
| `REVIEW_THRESHOLD`     | Node   | `0.40`                  | Abaixo disso a solicitação é rejeitada; entre os dois limiares vai para revisão. |
| `MODEL_PATH`           | Python | (vazio)                 | Caminho do modelo. Se vazio, procura em `models/` e depois na raiz.              |
| `CORS_ORIGINS`         | Python | `http://localhost:3000` | Origens permitidas na API, separadas por vírgula.                                |

## Executar os serviços e testar imagens

### 1. Coloque o modelo treinado em `models/`

O arquivo do modelo não vem pelo Git (arquivos `.pth` são ignorados). Coloque-o em:

```
ColetaAI/models/mobilenetv3_coletacerta.pth
```

A API procura o modelo, nesta ordem, em `MODEL_PATH`, `models/` e na raiz do projeto. `treinar.py`, `avaliar.py` e `testar_imagem.py` usam o mesmo carregamento da API, então não é preciso manter cópias do arquivo.

### 2. Testar somente a IA (mais simples)

Na raiz `ColetaAI`, com o `(venv)` ativo:

```bash
python -m uvicorn api.main:app --reload
```

O terminal mostra o endereço ao iniciar. Abra `http://localhost:8000` (leva direto para a página de teste), escolha uma imagem e clique em **Analisar imagem**. A página mostra se a IA reconhece lixo e a confiança em porcentagem.

Também é possível testar pelo Swagger em `http://localhost:8000/docs` (POST `/validar-foto`) ou pelo terminal:

```bash
curl.exe -X POST http://localhost:8000/validar-foto -F "imagem=@C:\caminho\para\sua_foto.jpg"
```

### 3. Testar o fluxo completo (Node.js → API Python)

Mantenha dois terminais abertos.

**Terminal 1** — API Python (porta 8000), na raiz `ColetaAI`:

```bash
python -m uvicorn api.main:app --reload
```

**Terminal 2** — back-end Node.js (porta 3000), em `ColetaAI/backend`:

```bash
npm start
```

Quando aparecer `Servidor Coleta Certa rodando em http://localhost:3000`, envie uma imagem. A latitude e a longitude são **opcionais** e, quando enviadas, ficam salvas junto da solicitação.

```bash
curl.exe -X POST http://localhost:3000/api/solicitacoes -F "imagem=@C:\caminho\para\sua_foto.jpg" -F "endereco=Rua Exemplo, 123" -F "latitude=-7.94" -F "longitude=-34.87"
```

Se a mesma foto for enviada duas vezes, a segunda é recusada (409). Para repetir um teste, use outra foto ou apague `backend/data/solicitacoes.json`.

**Exemplo de retorno aprovado (HTTP 201):**

```json
{
  "mensagem": "Solicitação aprovada! O coletor já pode ver este ponto no mapa.",
  "status": "APROVADA",
  "motivo": "Lixo identificado na foto.",
  "analiseIA": {
    "classificacao": "valida",
    "scoreValida": 0.9412,
    "limiarAprovacao": 0.7,
    "limiarRevisao": 0.4,
    "probabilidades": { "invalida": 0.0588, "valida": 0.9412 }
  },
  "solicitacao": {
    "id": "b0f1c3e2-...",
    "status": "APROVADA",
    "endereco": "Rua Exemplo, 123",
    "latitude": -7.94,
    "longitude": -34.87,
    "criadoEm": "2026-12-02T12:00:00.000Z",
    "imagemUrl": "/uploads/b0f1c3e2-....jpg"
  }
}
```

**Exemplo de retorno rejeitado (HTTP 422):**

```json
{
  "mensagem": "Solicitação rejeitada na validação automática.",
  "status": "REJEITADA",
  "motivo": "A foto não parece mostrar lixo para coleta. Tire outra, mais próxima e nítida.",
  "analiseIA": {
    "classificacao": "invalida",
    "scoreValida": 0.0686,
    "limiarAprovacao": 0.7,
    "limiarRevisao": 0.4,
    "probabilidades": { "invalida": 0.9314, "valida": 0.0686 }
  }
}
```

Quando a probabilidade de `valida` fica entre os dois limiares, o status é `EM_REVISAO` (HTTP 202) e a solicitação não entra na listagem padrão (`GET /api/solicitacoes`), que mostra só as aprovadas.

## Rotas

### API Python (`http://localhost:8000`)

| Método | Rota            | Descrição                                                                                     |
| ------ | --------------- | --------------------------------------------------------------------------------------------- |
| GET    | `/`             | Redireciona para a página de teste (`/demo`).                                                 |
| GET    | `/health`       | Verificação de integridade.                                                                   |
| GET    | `/demo`         | Página de teste da IA.                                                                        |
| POST   | `/validar-foto` | Recebe uma imagem (campo multipart `imagem`), valida, classifica e retorna as probabilidades. |

### Back-end Node.js (`http://localhost:3000`)

| Método | Rota                            | Descrição                                                                                                             |
| ------ | ------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| GET    | `/health`                       | Status do servidor e URL configurada da API de IA.                                                                    |
| POST   | `/api/solicitacoes`             | Recebe `imagem` (obrigatório) e `endereco`, `descricao`, `latitude`, `longitude` (opcionais); valida via IA e decide. |
| GET    | `/api/solicitacoes`             | Lista solicitações. Por padrão, as `APROVADA`; use `?status=EM_REVISAO`, `REJEITADA` ou `COLETADA`.                   |
| PATCH  | `/api/solicitacoes/:id/coletar` | Marca uma solicitação aprovada como `COLETADA`.                                                                       |

## Respostas de erro

| Situação                             | Código | Resposta                                                   |
| ------------------------------------ | ------ | ---------------------------------------------------------- |
| Arquivo vazio                        | 400    | Arquivo vazio.                                             |
| Imagem corrompida ou incompleta      | 400    | Imagem corrompida ou incompleta.                           |
| Imagem não enviada (Node)            | 400    | É obrigatório enviar uma imagem no campo "imagem".         |
| Latitude/longitude inválidas (Node)  | 400    | Latitude e longitude inválidas.                            |
| Acima de 10 MB                       | 413    | Arquivo excede o tamanho máximo de 10 MB.                  |
| Dimensões da imagem grandes demais   | 413    | Imagem com dimensões grandes demais.                       |
| Formato não suportado                | 415    | Formato não suportado. Envie uma imagem JPEG, PNG ou WebP. |
| Foto já enviada (Node)               | 409    | Esta foto já foi enviada. Tire uma foto nova do local.     |
| Solicitação rejeitada pela IA        | 422    | Solicitação rejeitada na validação automática.             |
| Solicitação a coletar não encontrada | 404    | Solicitação aprovada não encontrada.                       |
| API de IA indisponível               | 503    | O serviço de IA (ColetaAI) está indisponível no momento.   |

## Problemas comuns

| Erro                                                | Causa provável                                                               |
| --------------------------------------------------- | ---------------------------------------------------------------------------- |
| `FileNotFoundError ... mobilenetv3_coletacerta.pth` | O modelo não está em `models/` (nem em `MODEL_PATH`, nem na raiz).           |
| `ModuleNotFoundError: No module named 'api'`        | O comando não foi executado dentro da pasta `ColetaAI`.                      |
| `No module named 'torch'` (ou `fastapi`)            | O ambiente virtual não está ativo ou as dependências não foram instaladas.   |
| `pip install` falha com `numpy==2.5.4`              | O Python é anterior ao 3.12. Recrie o ambiente com Python 3.12 ou superior.  |
| `Cannot find module 'dotenv'` (ou outro) no Node    | As dependências não foram instaladas. Rode `npm install` na pasta `backend`. |
| Status 503 ao chamar `/api/solicitacoes`            | A API Python (porta 8000) não está rodando.                                  |

## Preparação dos dados

Os conjuntos de imagens não são armazenados no Git. Antes de executar o treinamento, obtenha as bases de dados e organize-as dentro de `data/`.

Estrutura esperada:

- `data/TACO/`: pastas `batch_1` a `batch_15` e o arquivo `annotations.json`.
- `data/WasteInsight/`: imagens separadas nos diretórios `train`, `valid` e `test`.
- `classificacoes_final.csv`: arquivo de classificações, na raiz do projeto.

Com os dados organizados, execute:

```bash
python preparar_dataset.py
```

O script usa as classificações para selecionar as imagens `valida` e `invalida`, exclui as inconclusivas e recria `data/processado/` do zero a cada execução. Como as imagens do TACO costumam vir em sequências da mesma cena, a divisão é feita por **blocos de 8 imagens consecutivas** do mesmo batch, o que reduz imagens muito parecidas entre treino e teste. As imagens válidas do WasteInsight vão sempre para o treino.

### Fotos próprias (opcional)

É possível acrescentar suas próprias fotos, em `.jpg`, `.jpeg`, `.png`, `.webp` ou `.jfif`:

| Pasta                                                           | Destino                             |
| --------------------------------------------------------------- | ----------------------------------- |
| `data/proprias/valida/` e `data/proprias/invalida/`             | 80% treino, 20% validação           |
| `data/proprias_teste/valida/` e `data/proprias_teste/invalida/` | 100% teste (nunca entram no treino) |

### Critério das imagens "válidas" do TACO

No topo do `preparar_dataset.py`, a variável `TACO_VALIDA_COMO` define como tratar as imagens válidas do TACO:

| Valor               | Efeito                                                                                                                                                                                                   |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `"valida"` (padrão) | Mantém o critério original do projeto.                                                                                                                                                                   |
| `"invalida"`        | Critério "lixo deixado para coleta": o TACO (lixo espalhado) vira exemplo negativo. Exige fotos próprias de sacos e lixeiras em `data/proprias/valida/` (o script exige ao menos 100 válidas no treino). |
| `"ignorar"`         | Descarta essas imagens.                                                                                                                                                                                  |

Distribuição obtida na versão anterior do script (divisão aleatória por imagem):

| Conjunto    | Imagens |
| ----------- | ------: |
| Treinamento |     509 |
| Validação   |     102 |
| Teste       |     101 |
| **Total**   | **712** |

Com a divisão por blocos, as quantidades por conjunto podem variar um pouco.

## Treinamento do modelo

Com o conjunto de dados preparado, execute:

```bash
python treinar.py
```

O script treina a MobileNetV3 Small com Transfer Learning:

- semente fixa (42), para resultados reproduzíveis;
- 12 épocas, lote de 16, otimizador AdamW;
- data augmentation com giro horizontal, rotação e variação de brilho, contraste e saturação;
- pesos por classe na função de perda, para compensar classes desiguais;
- o checkpoint é salvo quando a **perda de validação** é a menor até o momento.

Ao final, o modelo é salvo em `models/mobilenetv3_coletacerta.pth`. Se a API estiver rodando, reinicie-a para carregar o novo arquivo.

## Avaliação do modelo

```bash
python avaliar.py
```

O script apresenta:

- acurácia, precisão, recall e F1-score por classe;
- matriz de confusão;
- ROC-AUC da classe `valida`;
- tabela de limiares (aprovadas, aprovações indevidas, precisão e recall para cada limiar), para ajudar a escolher `CONFIDENCE_THRESHOLD`;
- lista das imagens classificadas incorretamente e a folha `erros_teste.jpg`.

Execute-o após o treinamento.

## Testar uma imagem individual (sem API)

```bash
python testar_imagem.py
```

O programa solicita o caminho da imagem (por exemplo, `C:\Users\Usuario\Pictures\imagem.jpg`) e mostra a classe prevista e as probabilidades.

## Testes automatizados

```bash
pytest                     # na raiz; testa a API Python (precisa do modelo em models/)
cd backend && npm test     # testa a regra de decisão do back-end
```

Os testes da API são ignorados automaticamente se o modelo não estiver disponível.

## Observações importantes

- As pastas `data/`, `backend/data/` e `node_modules/`, os arquivos `.env` e os pesos `.pth` são ignorados pelo Git. Não faça commit desses arquivos.
- O modelo treinado precisa ser gerado localmente por `treinar.py` ou disponibilizado separadamente.
- A API carrega o modelo uma única vez, na inicialização. Se o arquivo for trocado, reinicie a API.
- A persistência atual é um arquivo JSON em `backend/data/`, suficiente para o protótipo. Não há login: qualquer pessoa com acesso ao servidor pode listar e marcar solicitações.

## Próximas etapas

- Coletar fotos reais de sacos e lixeiras deixados do lado de fora, e fotos negativas (lixo dentro de casa, rio e praia com lixo, calçada vazia), e retreinar com o critério "lixo para coleta".
- Criar um conjunto de teste com fotos de celular de locais diferentes dos usados no treino.
- Calibrar `CONFIDENCE_THRESHOLD` e `REVIEW_THRESHOLD` a partir da tabela do `avaliar.py`.
- Persistir as solicitações no PostgreSQL e as fotos em storage em nuvem.
- Adicionar autenticação e painel para o coletor.

---

ColetaAI — Módulo de Inteligência Artificial e Integração do Coleta Certa.
