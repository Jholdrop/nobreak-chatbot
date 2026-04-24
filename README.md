# Chatbot de Suporte Tecnico do Nobreak NXR 15-90kVA

Projeto desenvolvido em Python e C++ para atender o exercicio de criacao de um chatbot de suporte tecnico para o Nobreak NXR 15-90kVA, utilizando o manual tecnico ITA2 como base de conhecimento nos capitulos:

- 5.3 Detailed Description Of Menu Items
- 5.4 Prompt Window
- 5.5 Alarm List

## Objetivo

Disponibilizar um chatbot com interface simples para responder perguntas sobre:

- alarmes do nobreak;
- descricao dos alarmes;
- causas provaveis;
- solucoes recomendadas;
- operacao basica dos menus;
- mensagens exibidas na janela de prompt.

O sistema tambem possui uma camada de seguranca por reconhecimento de objeto especifico do cliente. Somente objetos cadastrados podem acessar o chatbot. Quando um objeto e reconhecido e autorizado, o sistema liga um LED por Arduino ou simulacao equivalente.

## Tecnologias Utilizadas

- Python
- C++
- LangChain
- OpenAI
- Streamlit

## Estrutura Entregue

```text
nobreak-chatbot/
├── README.md
├── requirements.txt
├── .env.example
├── app.py
├── src/
│   ├── chatbot.py
│   ├── rag_pipeline.py
│   ├── data_loader.py
│   └── prompts.py
├── security/
│   └── object_recognition.py
├── hardware/
│   └── led_controller.py
├── data/
│   ├── alarmes_ita2.csv
│   └── objetos_autorizados.csv
├── arduino/
│   └── led_auth.ino
└── examples/
    └── demo_conversation.md
```

## Base de Conhecimento

O arquivo `data/alarmes_ita2.csv` contem dados simulados para demonstracao. Para a entrega final do exercicio, ele deve ser substituido pelos dados reais extraidos do manual tecnico.

Colunas utilizadas:

- `id`
- `categoria`
- `codigo_alarme`
- `mensagem`
- `descricao`
- `causa_provavel`
- `solucao`
- `capitulo_manual`

Se o manual estiver em PDF, a etapa de pre-processamento deve extrair os trechos relevantes dos capitulos 5.3, 5.4 e 5.5 e convertelos para CSV.

## Como Executar

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

No arquivo `.env`, informe:

```env
OPENAI_API_KEY=sua_chave
OPENAI_MODEL=gpt-4.1-mini
SERIAL_PORT=COM3
SERIAL_BAUDRATE=9600
LED_SIMULATION=true
```

## Funcionamento

1. O usuario informa o identificador do objeto especifico.
2. O sistema consulta `data/objetos_autorizados.csv`.
3. Se o objeto estiver autorizado, o chatbot e liberado.
4. Ao autorizar, o sistema envia `LED_ON` ao Arduino ou atualiza o modo simulado.
5. O chatbot consulta primeiro o CSV do manual usando RAG.
6. Se nao houver informacao suficiente, ele responde que nao ha dados suficientes no manual carregado.

## Arquivos Principais

- `app.py`: interface Streamlit.
- `src/chatbot.py`: orquestracao com LangChain e OpenAI.
- `src/rag_pipeline.py`: recuperacao das informacoes do CSV.
- `security/object_recognition.py`: validacao do objeto especifico.
- `hardware/led_controller.py`: controle do LED.
- `arduino/led_auth.ino`: codigo C++ para o Arduino.

## Demonstracao

Uma demonstracao textual do funcionamento esta em `examples/demo_conversation.md`.

Para a entrega do exercicio, ainda devem ser anexados:

- link do repositorio no GitHub;
- video curto demonstrando a autenticacao do objeto, acionamento do LED e perguntas ao chatbot.
