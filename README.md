# RTMP Server App

Aplicação Python para servidor RTMP com interface de exibição em tempo real usando OpenCV e Node-Media-Server.

## 🚀 Funcionalidades

- **Servidor RTMP** na porta 1936 usando Node-Media-Server
- **Interface OpenCV** para exibição de vídeo em tempo real
- **Overlays de monitoramento** (status, FPS, contador de frames, timestamp)
- **Detecção automática de frames congelados** com recuperação
- **Reconexão automática** em caso de problemas
- **Configurações otimizadas** para live streaming

## 📋 Pré-requisitos

- Python 3.x
- Node.js
- OpenCV
- FFmpeg

## 🛠️ Instalação

1. **Clone o repositório:**
   ```bash
   git clone <url-do-repositorio>
   cd RTMPSERVER
   ```

2. **Instale as dependências Python:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Instale as dependências Node.js:**
   ```bash
   npm install
   ```

## ▶️ Como Usar

1. **Execute a aplicação:**
   ```bash
   python app.py
   ```

2. **Transmita vídeo RTMP** para:
   ```
   rtmp://localhost:1936/live
   ```

3. **A janela OpenCV** será aberta mostrando o vídeo com overlays de monitoramento

## 🎮 Controles

- **Q**: Sair da aplicação
- **R**: Reconexão manual

## 📊 Monitoramento

A aplicação exibe em tempo real:
- **Status**: Connected/Reconnected/Waiting/Reconnecting
- **Frames**: Contador total de frames processados
- **FPS**: Frames por segundo calculado
- **Time**: Timestamp atual

## 🔧 Arquitetura

- `app.py`: Aplicação principal Python com classe RTMPStreamer
- `server.js`: Configuração do Node-Media-Server
- `PROJECT_SUMMARY.md`: Documentação completa do desenvolvimento

## 📝 Desenvolvimento

Para contribuir ou modificar:

1. Faça suas alterações
2. Teste a aplicação
3. Commit suas mudanças:
   ```bash
   git add .
   git commit -m "Descrição das alterações"
   git push
   ```

## 📄 Licença

Este projeto é parte do repositório Xpertizer-Tools.

---

**Desenvolvido por**: Xpertizer Tools
**Email**: xpertizer@gmail.com</content>
<parameter name="filePath">/Users/leonardooliveira/Documents/GitHub/Xpertizer-Tools/RTMPSERVER/README.md