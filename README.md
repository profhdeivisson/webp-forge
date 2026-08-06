# WebP Forge

> **Transforme imagens em WebP com rapidez, facilidade e alta qualidade.**

O **WebP Forge** é um aplicativo desktop moderno para Linux (Ubuntu, Mint, Pop!_OS, Debian) projetado para conversão e otimização de imagens em lote para o formato **WebP**. Unindo a elegância visual do Qt/PySide6 ao alto desempenho do motor **Sharp (Node.js)**, ele elimina a necessidade de comandos no terminal e acelera o workflow de desenvolvedores, designers e criadores de conteúdo.

---

![Interface do WebP Forge](assets/screenshot-window.png)

---

## ⚡ Principais Recursos

- ** Drag & Drop Inteligente:** Arraste arquivos individuais ou pastas inteiras diretamente para o aplicativo.
- ** Otimização Multi-Core em Lote:** Aproveita todos os núcleos do processador executando conversões paralelas via Worker Threads em Node.js.
- ** Perfis de Otimização Prontos:**
  - 🚀 **Landing Page:** 800px | Qualidade 90%
  - 🛒 **WooCommerce:** 1200px | Qualidade 90%
  - 📰 **Blog:** 1600px | Qualidade 85%
  - 📱 **Thumbnail:** 400px | Qualidade 80%
  - ⚙️ **Personalizado:** Defina dimensões e qualidade sob medida.
- ** Controle de Destino Flexível:** Salve em uma subpasta `webp/`, na mesma pasta de origem ou em um diretório personalizado preservando a estrutura de subpastas.
- ** Gestão de Conflito de Arquivos:** Escolha entre sobrescrever, renomear automaticamente (`foto-1.webp`) ou ignorar arquivos já existentes.
- ** Estatísticas em Tempo Real:** Acompanhe progresso imagem por imagem, taxa de compressão e economia de espaço (ex: 75% de redução de tamanho).
- ** Tema Dark Inspirado no VS Code:** Interface limpa, responsiva e agradável aos olhos.
- ** Atalho na Área de Trabalho & Menu:** Instalação de ícone nativo no menu de aplicativos do Linux.

---

## 🏗️ Como Funciona o Projeto

O WebP Forge utiliza uma arquitetura híbrida focada em experiência de usuário e performance:

```mermaid
graph LR
    User[Interface Qt PySide6] -->|Configurações JSON via stdin| NodeProcess[Processo Node.js]
    NodeProcess -->|Worker Threads| SharpEngine[Motor Sharp / libvips]
    SharpEngine -->|Progresso JSON via stdout| User
```

1. **Frontend (Python 3 + PySide6 / Qt):**
   - Gerencia a interface gráfica, captura eventos de drag & drop, armazena configurações persistentes do usuário (`~/.config/webp-forge/settings.json`) e renderiza barras de progresso e estatísticas.
2. **Backend de Conversão (Node.js 20 + Sharp / C++ libvips):**
   - Quando a conversão é iniciada, o Python dispara um processo em segundo plano que executa o `converter/converter.js`.
   - O Node.js coleta todas as imagens (inclusive varrendo pastas recursivamente) e distribui a carga de trabalho entre **Worker Threads** concorrentes.
   - Cada imagem é processada via **Sharp** (biblioteca ultra rápida baseada em `libvips`), e as métricas (bytes antes/depois, status) são enviadas em tempo real de volta para a interface em formato JSON.

---

## 📋 Formatos Suportados

- **Entrada:** `PNG`, `JPG`, `JPEG`, `BMP`, `TIFF`, `TIF`
- **Saída:** `WEBP`

---

## 🚀 Requisitos e Instalação

### Dependências de Sistema (Linux/Ubuntu)

Certifique-se de ter o Python 3, Node.js 20+ e a biblioteca de cursor do Qt instalados:

```bash
# Dependência do Qt6 para Linux
sudo apt install -y libxcb-cursor0

# Node.js 20 (recomendado via nvm)
nvm use 20 || nvm install 20
```

### Instalação das Dependências do Projeto

```bash
# 1. Instalar dependências Node.js (Sharp)
npm install

# 2. Instalar dependências Python (PySide6)
pip install -r requirements.txt
```

---

## 💻 Como Executar

### Execução Direta

```bash
python3 app.py
```

### Modo de Desenvolvimento com Hot-Reload

```bash
python3 dev.py
```

---

## 📌 Criar Atalho no Menu de Aplicativos e Área de Trabalho

Para ter o ícone do **WebP Forge** no menu do seu sistema e na Área de Trabalho:

1. O arquivo de atalho [desktop/webp-forge.desktop](desktop/webp-forge.desktop) já vem pré-configurado.
2. Execute o comando para registrar os ícones e o atalho no sistema:

```bash
# Copiar ícones para o tema do usuário
mkdir -p ~/.local/share/icons/hicolor/512x512/apps
cp assets/icon.png ~/.local/share/icons/hicolor/512x512/apps/webp-forge.png

# Copiar atalho .desktop
mkdir -p ~/.local/share/applications
cp desktop/webp-forge.desktop ~/.local/share/applications/
cp desktop/webp-forge.desktop ~/Desktop/ 2>/dev/null || cp desktop/webp-forge.desktop ~/"Área de Trabalho"/ 2>/dev/null

# Conceder permissão de execução
chmod +x ~/.local/share/applications/webp-forge.desktop
chmod +x ~/Desktop/webp-forge.desktop 2>/dev/null || chmod +x ~/"Área de Trabalho"/webp-forge.desktop 2>/dev/null
```

---

## 📂 Estrutura do Projeto

```
webp-forge/
├── app.py                   # Ponto de entrada da aplicação Qt
├── dev.py                   # Script de desenvolvimento com Hot Reload
├── package.json             # Dependências Node.js (Sharp)
├── requirements.txt         # Dependências Python (PySide6)
├── .gitignore               # Regras de exclusão do Git
├── config/
│   └── settings.py          # Gerenciamento de configurações salvas
├── converter/
│   ├── converter.js         # Script principal do Worker Node.js
│   ├── worker.js            # Worker Thread isolada do Sharp
│   └── helpers.js           # Utilitários de busca e nomeação de arquivos
├── gui/
│   ├── main_window.py       # Janela principal e controles
│   ├── drag_drop_widget.py  # Componente da área de arrastar arquivos
│   ├── progress_dialog.py   # Diálogo com barra de progresso e logs
│   ├── summary_dialog.py    # Resumo final com estatísticas de economia
│   └── settings_dialog.py   # Janela de configurações padrão
├── assets/
│   ├── icon.png             # Ícone em alta resolução com transparência
│   ├── logo.svg             # Logotipo em formato vetorial
│   └── screenshot-window.png# Captura de tela da aplicação
├── styles/
│   └── dark.qss             # Stylesheet (QSS) do tema Dark
└── desktop/
    └── webp-forge.desktop   # Arquivo de atalho para Linux
```

---

## 📄 Licença

Este projeto está sob a licença **MIT**. Sinta-se livre para usar, modificar e distribuir.
