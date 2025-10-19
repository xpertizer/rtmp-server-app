# RTMP Server App

Aplicação Python para servidor RTMP com interface de exibição em tempo real usando OpenCV e Node-Media-Server.

## 🚀 Funcionalidades

- **Servidor RTMP** na porta 1936 usando Node-Media-Server
- **Interface GUI moderna** com PyQt6 (modo padrão)
- **Interface OpenCV** para exibição de vídeo em tempo real (modo console)
- **Overlays de monitoramento** (status, FPS, contador de frames, timestamp)
- **Detecção automática de frames congelados** com recuperação
- **Reconexão automática** em caso de problemas
- **Controles interativos** na interface GUI
- **Log de eventos** em tempo real
- **Configurações otimizadas** para live streaming

## 📋 Pré-requisitos

- Python 3.x
- Node.js
- OpenCV
- FFmpeg
- PyQt6 (para interface GUI)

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

### Modo GUI (Padrão)
```bash
python app.py
```

### Modo Console (OpenCV)
```bash
python app.py --console
# ou
python app.py --no-gui
```

### Transmitir Vídeo RTMP
Use qualquer software de streaming (OBS Studio, FFmpeg, etc.) para transmitir para:
```
rtmp://localhost:1936/live
```

## 🎮 Interface GUI

A interface moderna inclui:

- **Área de vídeo** com exibição em tempo real
- **Controles de conexão** (Connect/Disconnect/Reconnect)
- **Informações em tempo real** (Status, FPS, Frames, Uptime)
- **Log de eventos** com timestamp
- **Tema escuro** profissional

## 🎮 Controles

### GUI Mode:
- **Connect/Disconnect**: Controla o monitoramento do stream
- **Reconnect**: Reconexão manual forçada

### Console Mode:
- **Q**: Sair da aplicação
- **R**: Reconexão manual

## 📊 Monitoramento

A aplicação exibe em tempo real:
- **Status**: Connected/Reconnected/Waiting/Reconnecting/Disconnected
- **FPS**: Frames por segundo calculado
- **Frames**: Contador total de frames processados
- **Uptime**: Tempo de atividade da aplicação
- **Log**: Eventos importantes com timestamp

## 🔧 Arquitetura

- `app.py`: Aplicação principal com modos GUI e console
- `gui.py`: Interface gráfica PyQt6
- `server.js`: Configuração do Node-Media-Server
- `PROJECT_SUMMARY.md`: Documentação técnica completa

## 📝 Desenvolvimento

Para contribuir ou modificar:

1. Faça suas alterações
2. Teste a aplicação em ambos os modos:
   ```bash
   python app.py          # Modo GUI
   python app.py --console # Modo console
   ```
3. Commit suas mudanças:
   ```bash
   git add .
   git commit -m "Descrição das alterações"
   git push
   ```

## 🔄 Modos de Execução

### GUI Mode (Recomendado)
- Interface profissional e moderna
- Controles interativos
- Monitoramento visual completo
- Melhor experiência do usuário

### Console Mode
- Interface OpenCV básica
- Menos recursos visuais
- Ideal para servidores headless
- Menos dependências

## 📄 Licença

Este projeto é parte do repositório Xpertizer-Tools.

---

**Desenvolvido por**: Xpertizer Tools
**Email**: xpertizer@gmail.com</content>
<parameter name="filePath">/Users/leonardooliveira/Documents/GitHub/Xpertizer-Tools/RTMPSERVER/README.md