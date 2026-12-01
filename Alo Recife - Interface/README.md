# 🌴 Alô Recife — Interface do Totemfone

> **Descubra Recife do seu jeito!** Uma experiência figital que conecta moradores e visitantes aos espaços, à cultura e à história da capital pernambucana.

A interface do **Alô Recife** foi desenvolvida por estudantes de Ciência da Computação e Design da CESAR School, na disciplina de Projeto 1. Ela funciona como a camada digital de um totem turístico interativo: a pessoa responde a um questionário e recebe uma recomendação de destino em Recife, com informações sobre o local e um QR Code para consultar a rota no Google Maps.

---

## ✨ Funcionalidades

- **Quatro idiomas:** português, inglês, espanhol e alemão.
- **Questionário interativo:** seis perguntas sobre região, companhia, duração, transporte, ambiente e custo.
- **Recomendação personalizada:** pontuação de compatibilidade entre as respostas e os 20 destinos cadastrados.
- **Fotos dos destinos:** a tela de resultado apresenta uma fotografia correspondente ao local recomendado.
- **Informações do destino:** região, categoria, tags e descrição traduzidas.
- **QR Code de rota:** abre no Google Maps o trajeto entre o prédio Brum da CESAR School e o destino, considerando o meio de transporte escolhido.
- **Avaliação da experiência:** permite atribuir uma nota de 1 a 4 ou selecionar “Não Avaliar”.
- **Feedbacks persistentes:** com o servidor Python ativo, as avaliações são registradas em `data/feedbacks.json`.
- **Interface vertical:** layout pensado para a tela do totem, preservando o alinhamento dos botões digitais com os botões físicos.

## 🧭 Jornada de uso

1. **Tela inicial:** a pessoa pode iniciar o questionário, escolher o idioma ou conhecer a equipe.
2. **Idioma:** a interface oferece português, inglês, espanhol e alemão.
3. **Questionário:** são apresentadas seis perguntas, uma por vez.
4. **Cálculo da recomendação:** as respostas são comparadas com os critérios dos destinos.
5. **Resultado:** a interface mostra o destino recomendado, suas características, uma fotografia, uma descrição e o QR Code da rota.
6. **Feedback:** ao encerrar a experiência, a pessoa pode avaliar o passeio. A avaliação é salva para consulta posterior quando o servidor está em execução.

## 🧮 Como funciona a recomendação

O catálogo contém 20 destinos, descritos em `destinos.js`. Cada destino possui região, descrição e tags nos quatro idiomas, além de critérios de compatibilidade para as perguntas sobre companhia, duração, transporte, ambiente e custo.

A pontuação é calculada da seguinte forma:

| Critério | Pontuação |
|---|---:|
| Destino pertence à região escolhida na pergunta 1 | +3 |
| Destino não pertence à região escolhida | −3 |
| Resposta corresponde a um critério “Melhor” nas perguntas 2 a 6 | +2 |
| Resposta corresponde a um critério “Pior” nas perguntas 2 a 6 | −1 |
| Resposta sem classificação para aquele destino | 0 |

Todos os destinos continuam concorrendo à recomendação. Ao final, a interface seleciona um destino com a maior pontuação. Se houver empate, escolhe aleatoriamente entre os destinos empatados.

## 🖼️ Fotografias dos destinos

As 20 fotografias ficam em:

```text
assets/
└── Fotos dos Destinos/
    ├── parque-santana.jpeg
    ├── parque-dois-irmãos.jpeg
    ├── parque-jaqueira.jpeg
    └── ...
```

A associação entre o identificador de cada destino e o nome do arquivo de imagem é feita no objeto `FOTOS_DESTINOS`, em `script.js`. Quando um destino é selecionado, a interface carrega automaticamente sua fotografia.

As imagens são exibidas na seção **Sobre o destino**, ao lado da descrição. Caso uma imagem não possa ser carregada, ela é ocultada e o texto continua disponível.

Para adicionar ou substituir uma fotografia:
1. Coloque o arquivo em `assets/Fotos dos Destinos/`.
2. Atualize o nome correspondente no objeto `FOTOS_DESTINOS`, em `script.js`.
3. Mantenha o identificador do destino igual ao campo `id` definido em `destinos.js`.

## 🗺️ QR Code e rotas

O QR Code é gerado pela biblioteca local `assets/qrcode.min.js`. O endereço de origem utilizado no protótipo é o prédio Brum da CESAR School, no Bairro do Recife. O destino e o meio de transporte são preenchidos de acordo com o resultado e a resposta da pergunta sobre deslocamento.

A geração do QR Code acontece na própria interface. Para abrir a rota no celular, o aparelho precisa estar conectado à internet e ter acesso ao Google Maps.

## 🌐 Idiomas

Os textos da interface e os dados dos destinos são organizados para quatro idiomas:

- Português (`pt`)
- Inglês (`en`)
- Espanhol (`es`)
- Alemão (`de`)

As traduções dos destinos — nomes exibidos, descrições, tags e regiões — são utilizadas conforme o idioma selecionado.

## ⭐ Feedbacks: armazenamento e consulta

Quando executada pelo servidor Python, a interface envia as avaliações para o endpoint local `/api/feedback`, e o servidor grava os registros em `data/feedbacks.json`.

Os registros incluem informações como identificador, data, nota (ou `null` quando a pessoa escolhe não avaliar), idioma, destino recomendado, meio de transporte e respostas do questionário.

Para consultar:
1. Abra `data/feedbacks.json` no VS Code ou em outro editor de texto.
2. Cada objeto da lista representa uma avaliação registrada.

Também há funções de consulta e exportação disponíveis no console do navegador:

```javascript
// Lê as avaliações guardadas no navegador atual
aloRecifeFeedback.ler()

// Reúne os registros do servidor e a cópia local, quando disponível
await aloRecifeFeedback.lerTudo()

// Exporta os registros disponíveis em um arquivo JSON
await aloRecifeFeedback.exportar()
```

Para abrir o console no Chrome ou Edge, pressione `F12` e selecione a aba **Console**. Sem o servidor, a consulta fica limitada aos registros locais daquele navegador.

## 🚀 Como executar a interface

### Com Python (recomendado)

Este é o modo recomendado porque permite salvar os feedbacks no arquivo JSON.

1. Extraia o projeto.
2. Abra a pasta `Alo Recife - Interface` no terminal ou no VS Code.
3. Execute:

   ```bash
   python server.py
   ```

   No Windows, se necessário:

   ```bash
   py server.py
   ```

4. Acesse [http://localhost:8000](http://localhost:8000) no navegador.
5. Para encerrar o servidor, volte ao terminal e pressione `Ctrl + C`.

O servidor utiliza a biblioteca padrão do Python 3, sem necessidade de instalar pacotes adicionais.

### Abrindo sem o servidor

Também é possível abrir `index.html` diretamente ou usar uma extensão como Live Server. Nesse modo, a interface pode ser explorada, mas os feedbacks não serão gravados pelo servidor em `data/feedbacks.json`.

## 🎮 Teclado e botões físicos

A interface permite testar a navegação pelo teclado numérico, utilizando as teclas de **1 a 6**. O firmware do Arduino está na pasta `Alo Recife - Arduino/`.

O código do Arduino lê seis botões físicos e pode enviar os números correspondentes ao computador por comunicação Serial ou por emulação de teclado USB HID, conforme a configuração escolhida no sketch. A explicação da montagem, dos pinos e das abordagens está em [`explicacao-arduino.md`](../Alo%20Recife%20-%20Arduino/explicacao-arduino.md).

> A comunicação física depende da configuração e da abordagem selecionada no firmware e no computador utilizado na demonstração.

## 🗂️ Estrutura da interface

```text
Alo Recife - Interface/
├── assets/
│   ├── Fotos dos Destinos/  # Fotografias dos 20 destinos
│   ├── fonts/               # Fontes utilizadas na interface
│   ├── faixa-topo.png       # Faixa decorativa superior
│   ├── faixa-base.png       # Faixa decorativa inferior
│   ├── logo.png
│   ├── sombrinha-frevo.png
│   └── qrcode.min.js        # Biblioteca de geração do QR Code
├── data/
│   └── feedbacks.json       # Avaliações registradas
├── destinos.js              # Catálogo, traduções e critérios dos destinos
├── index.html               # Estrutura das telas
├── script.js                # Navegação, idioma, pontuação e interações
├── style.css                # Layout e identidade visual
├── server.py                # Servidor local e persistência dos feedbacks
└── README.md
```

## 🛠️ Tecnologias

- **HTML5:** estrutura das telas e componentes.
- **CSS3:** identidade visual, layout responsivo para a tela vertical e estados dos botões.
- **JavaScript:** navegação, traduções, questionário, pontuação, geração do QR Code e armazenamento local.
- **Python 3:** servidor HTTP local e persistência dos feedbacks em JSON.
- **Arduino (C/C++):** leitura dos botões físicos e envio dos comandos ao computador.

---

Desenvolvido pelo **Grupo 10 — CESAR School**, na disciplina de Projeto 1.

🌴 **Alô Recife — Experienciando o Recife de um jeito novo!**
