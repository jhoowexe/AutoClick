# 🖱️ Mouse Automator

Aplicativo Windows para gravar e reproduzir automações de mouse.
Grave uma sequência de movimentos e cliques, salve em JSON, e reproduza quantas vezes quiser com controle de velocidade.

---

## 📋 Requisitos

- **Windows 10 / 11**
- **Python 3.10+** → [python.org/downloads](https://www.python.org/downloads/)

---

## ⚙️ Instalação

### 1. Clone ou baixe o projeto

```
mouse_automator/
├── main.py
├── requirements.txt
├── README.md
└── src/
    ├── models.py
    ├── recorder.py
    ├── player.py
    ├── storage.py
    └── ui/
        ├── main_window.py
        ├── record_tab.py
        └── run_tab.py
```

### 2. Crie um ambiente virtual (recomendado)

```bash
cd mouse_automator
python -m venv .venv
.venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

> A instalação do PySide6 pode levar alguns minutos (~120 MB).

---

## ▶️ Como executar

```bash
python main.py
```

---

## 🔴 Como gravar uma automação

1. Abra o aplicativo e vá para a aba **Record**.
2. Clique em **⏺ Start Recording**.
   - A janela mostrará o status **"🔴 Recording..."**.
   - Agora **mova o mouse e clique normalmente** na tela — o aplicativo captura tudo globalmente.
3. Quando terminar, clique em **⏹ Stop Recording**.
   - A tabela mostrará todos os eventos capturados: tipo, posição X/Y, botão e delay.
4. *(Opcional)* Clique em **💾 Save Recording** para salvar em arquivo `.json`.

### Amostragem inteligente
Movimentos são gravados apenas quando o cursor se desloca **≥ 5 pixels** para evitar milhares de pontos redundantes. Cliques e releases são **sempre** gravados.

---

## ▶️ Como rodar uma automação

1. Vá para a aba **▶ Run**.
2. Configure:
   - **Repetitions**: quantas vezes repetir (1–9999).
   - **∞ Loop**: marque para repetir indefinidamente.
   - **Playback Speed**: de 0.25x (muito lento) até 4x (muito rápido).
3. Clique em **▶ Run Automation**.
4. Observe o status atualizar em tempo real ("Running... 1/3", etc.).

---

## ⛔ Como parar com ESC

- **Tecla ESC** — para **imediatamente** em qualquer momento durante a execução.
  - O status mostrará **"⛔ Stopped by ESC"**.
- **Botão ⏹ Stop** — parada suave pelo botão na interface.

> A interface **nunca trava** durante a execução — a reprodução roda em thread separada.

---

## 💾 Salvar e carregar automações

### Salvar
- Na aba **Record**, clique em **💾 Save Recording**.
- Escolha o nome e local do arquivo `.json`.

### Carregar
- Na aba **Record**, clique em **📂 Load Recording**.
- Selecione um arquivo `.json` gravado anteriormente.
- Os eventos aparecem na tabela e ficam disponíveis para rodar.

### Formato do JSON

```json
{
  "version": "1.0",
  "event_count": 5,
  "events": [
    {
      "event_type": "move",
      "x": 542,
      "y": 310,
      "button": null,
      "pressed": null,
      "delay": 0.0821
    },
    {
      "event_type": "click",
      "x": 542,
      "y": 310,
      "button": "left",
      "pressed": true,
      "delay": 0.1234
    }
  ]
}
```

| Campo        | Descrição                                      |
|-------------|------------------------------------------------|
| `event_type` | `"move"`, `"click"` ou `"release"`             |
| `x`, `y`     | Posição do cursor em pixels                    |
| `button`     | `"left"`, `"right"`, `"middle"` ou `null`      |
| `pressed`    | `true` (pressionado), `false` (solto), `null`  |
| `delay`      | Segundos desde o evento anterior               |

---

## 🏗️ Arquitetura

```
main.py                   Ponto de entrada
src/
  models.py               Dataclass MouseEvent
  recorder.py             Captura global com pynput + amostragem inteligente
  player.py               QThread de reprodução com ESC via pynput keyboard
  storage.py              Serialização/deserialização JSON
  ui/
    main_window.py        QMainWindow + QTabWidget + stylesheet
    record_tab.py         Aba de gravação + bridge thread-safe pynput→Qt
    run_tab.py            Aba de reprodução + configurações
```

### Detalhe: thread-safety (pynput → Qt)
O pynput executa callbacks numa thread separada. Para atualizar a `QTableWidget` com segurança, usamos um `_Bridge(QObject)` com um `Signal`. O Qt detecta automaticamente o acesso cross-thread e usa `QueuedConnection`, enfileirando a atualização no loop de eventos principal.

---

## ⚠️ Observações de uso

- **Permissões**: No Windows, algumas aplicações elevadas (como Task Manager) ignoram eventos sintéticos de mouse. Execute o Mouse Automator como **Administrador** se necessário.
- **Resolução**: As posições X/Y são absolutas em pixels. Se reproduzir em tela de resolução diferente, os cliques podem ficar deslocados.
- **Multi-monitor**: Funciona em configurações multi-monitor — as coordenadas são absolutas no espaço virtual total.

---

## 🔒 Privacidade e segurança

Este aplicativo:
- **Não** captura teclas do teclado (apenas a tecla ESC durante reprodução).
- **Não** envia dados pela internet.
- **Não** executa nada sem ação explícita do usuário.
- A captura só ocorre enquanto o botão **Start Recording** está ativo.

---

## 📄 Licença

Uso pessoal e tarefas locais do próprio usuário.
