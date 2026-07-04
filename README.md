# Tradutor de PDF — Inglês → Português do Brasil

Envie um PDF com fotos ou digitalizações de páginas de qualquer documento em inglês e receba um **PDF com a tradução integral e fiel em português do Brasil** (e também um `.txt` com o texto puro).

A leitura das páginas e a tradução são feitas pelo **Claude** (inteligência artificial da Anthropic), que enxerga a imagem de cada página — por isso funciona com páginas fotografadas, escaneadas ou PDFs comuns.

---

## Passo a passo (não precisa entender de programação)

### 1. Instale o Python (só na primeira vez)

- Acesse <https://www.python.org/downloads/> e clique no botão amarelo de download.
- **No Windows:** ao abrir o instalador, **marque a caixinha "Add python.exe to PATH"** antes de clicar em *Install Now*. Isso é importante!
- No Mac, basta instalar normalmente.

### 2. Baixe este aplicativo

- Nesta página do GitHub, clique no botão verde **`<> Code`** → **`Download ZIP`**.
- Descompacte o ZIP em qualquer pasta (por exemplo, na Área de Trabalho).

### 3. Abra o aplicativo

- **Windows:** dê dois cliques no arquivo **`Iniciar (Windows).bat`**.
  - Se aparecer um aviso azul do Windows ("o Windows protegeu o computador"), clique em *Mais informações* → *Executar assim mesmo*.
- **Mac:** dê dois cliques no arquivo **`Iniciar (Mac).command`**.
  - Se o Mac bloquear, clique com o botão direito no arquivo → *Abrir* → *Abrir*.
- Na primeira vez ele instala umas coisas e demora 1–2 minutos. Depois, o navegador abre sozinho na página do tradutor.
- Deixe a janela preta (terminal) aberta enquanto usa o aplicativo — é ela que o mantém funcionando.

### 4. Conecte sua conta da Anthropic (só na primeira vez)

A tradução usa a inteligência artificial da Anthropic, e para isso você precisa de uma "chave" da sua conta:

1. Crie uma conta (ou entre) em <https://console.anthropic.com>;
2. No menu, vá em **Billing** e adicione um crédito (US$ 5 já traduzem muitos documentos — você paga só pelo que usar);
3. Vá em **API Keys** → **Create Key**, dê qualquer nome e clique em criar;
4. **Copie a chave** que aparece (começa com `sk-ant-`) — ela só é mostrada uma vez;
5. Cole a chave no campo que aparece na página do tradutor e clique em **Salvar**.

Pronto — a chave fica guardada no seu computador e você não precisa fazer isso de novo.

### 5. Traduza!

- Arraste o seu PDF para a página (ou clique para escolher o arquivo);
- Acompanhe a barra de progresso (documentos longos levam alguns minutos);
- Ao final, clique em **Baixar PDF traduzido**.

---

## Perguntas comuns

**Quanto custa?** O aplicativo é gratuito. A Anthropic cobra pelo uso da inteligência artificial: a ordem de grandeza é de alguns centavos de dólar por página, dependendo da quantidade de texto.

**Meus documentos ficam guardados em algum lugar?** O aplicativo roda no seu computador. As páginas são enviadas à Anthropic apenas para tradução, conforme os termos de privacidade deles.

**O arquivo pode ter qualquer tamanho?** Até 32 MB. Se o seu for maior, tire fotos com resolução menor ou divida o PDF em partes.

**E se alguma parte da foto estiver ilegível?** A tradução marca o trecho como `[trecho ilegível]` em vez de inventar conteúdo.

**Como fecho o aplicativo?** Feche a janela preta (terminal). Para usar de novo, dê dois cliques no `Iniciar` novamente.

---

## Para quem entende de terminal

```bash
pip install -r requirements.txt
python app.py            # interface web; o endereço (http://localhost:87xx) aparece no terminal
python traduzir.py doc.pdf   # ou direto pela linha de comando
```

A chave pode ser fornecida pela interface, por um arquivo `.env` (`ANTHROPIC_API_KEY=sk-ant-...`) ou por variável de ambiente.

Configurações opcionais (variáveis de ambiente): `TRADUZIR_MODEL` (padrão `claude-opus-4-8`), `TRADUZIR_PAGES_PER_CHUNK` (padrão `6`; diminua para páginas com muito texto), `PORT` (padrão: primeira porta livre a partir da `8765` — a `5000` é evitada porque o AirPlay do macOS a ocupa).

**Como funciona:** o PDF é dividido em blocos de páginas; cada bloco é enviado ao Claude com instruções de transcrição integral e tradução fidedigna (sem resumir, omitir ou acrescentar; nomes próprios, códigos e URLs ficam no original). O texto volta com marcadores `=== PÁGINA n ===`, usados para montar o PDF final página a página.
