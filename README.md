# 📍 Alô, Recife! — Totem Interativo Figital

> **Experienciando o Recife:** uma nova forma de vivenciar o turismo na cidade, reaproveitando a carcaça dos antigos orelhões em totens interativos e gamificados.

Projeto do **Grupo 10 (G10)** da **CESAR School**, desenvolvido na disciplina de Projeto 1.
Site do projeto: [sites.google.com/cesar.school/projeto-1-g10](https://sites.google.com/cesar.school/projeto-1-g10/home)

---

## 📌 Sobre o projeto

O **Alô, Recife!** é uma solução *figital* (física + digital) que aproxima turistas e moradores da cultura da cidade. No totem, o visitante responde a um questionário rápido usando botões e recebe a recomendação de um passeio, com descrição do destino e um **QR Code** que abre a rota no Google Maps direto no celular.

## ⚙️ Funcionalidades

- **4 idiomas:** português, inglês, espanhol e alemão.
- **Questionário** com perguntas sobre região, perfil e preferências do passeio.
- **20 destinos** cadastrados, cada um com descrição e tópicos de características.
- **Pontuação por compatibilidade:** a região escolhida dá +3 aos destinos daquela região e −3 aos demais; nas outras perguntas, cada correspondência em "Melhor" soma +2 e em "Pior" subtrai 1. Em caso de empate, o desempate é aleatório.
- **QR Code com a rota** a partir do prédio Brum da CESAR School (Av. Cais do Apolo, 77, Bairro do Recife). O QR Code é gerado localmente, sem internet; o celular precisa de internet para abrir o Google Maps.
- **Avaliação da experiência** (1 a 4, ou "Não Avaliar") ao final do passeio, salva em `data/feedbacks.json` quando o servidor Python está rodando.
- **Layout vertical** pensado para a tela do totem, com botões alinhados aos botões físicos.

## 🛠️ Tecnologias e hardware

<div align="center">

| Camada | Itens |
| --- | --- |
| Interface | HTML, CSS e JavaScript (sem frameworks) |
| Servidor local | Python 3 (`server.py`), serve a interface e grava os feedbacks |
| Hardware | Arduino, 6 botões arcade (3 de cada lado da tela), monitor 21"–24", Raspberry Pi ou notebook/mini PC |
| Estrutura | Orelhão reaproveitado, MDF, acrílico e vinil adesivo |

</div>

## 🔌 Executar a interface com os botões físicos

A interface recebe os seis botões pela porta serial da BlackBoard. O sketch deve usar `ABORDAGEM 1` e `Serial.begin(9600)`. O servidor Python lê a porta com PySerial e repassa os eventos ao navegador; a detecção automática procura o conversor CP210x (`VID_10C4&PID_EA60`).

1. Instale o driver CP210x incluído em `Alo Recife - Arduino/totem_botoes/CP210x_Universal_Windows_Driver/`, caso o Windows ainda não reconheça a placa.
2. Carregue `totem_botoes.ino` na BlackBoard com `ABORDAGEM 1`.
3. Feche o Monitor Serial/Serial Plotter da Arduino IDE para liberar a porta COM.
4. Abra a pasta `Alo Recife - Interface` no terminal e instale a dependência: `py -m pip install -r requirements.txt`.
5. Inicie com `py server.py` e abra `http://localhost:8000`.

A porta COM é detectada automaticamente. Se necessário, edite `Alo Recife - Interface/arduino_config.json` e substitua `"auto"` pelo nome da porta, por exemplo `"COM5"`. Consulte o README da pasta da interface para o mapeamento dos seis botões.

## 👥 Integrantes do Projeto

<div align="center">

|Membro | E-mail |
| :---: | :---: |
|Eduardo Pedrosa Miranda | **epm@cesar.school** |
|Gabriel Gomes Mendes | **ggm2@cesar.school** |
|João Filipe R. S. Arruda | **jfrsa@cesar.school** |
|José Rodrigues Dos S. Neto | **jrsn@cesar.school** |
|Leticia Mendonça Lagos| **lml3@cesar.school** |
|Leticia Sabino Lins | **lsl3@cesar.school** |
|Luiz Rodolfo de S. Cabral | **lrsc@cesar.school** | 
|Rafael Costa e Silva | **rcs9@cesar.school** |
|Renata Rodrigues Bezerra | **rrb2@cesar.school** |

</div>

## 📄 Licença

Distribuído sob a licença MIT. Veja o arquivo [LICENSE](./LICENSE).
