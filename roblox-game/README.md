# Juego de Roblox con Claude

1. Copia esta carpeta a tu computadora e instala [Roblox Studio](https://create.roblox.com) (Windows o Mac) y Claude Code.
2. En Studio: **Assistant > … > Manage MCP Servers**, activa **Enable Studio as MCP server** y elige Claude Code en **Quick connect**.
3. Opcional, estudiar los 20 videos:

   ```
   pip install yt-dlp youtube-transcript-api
   python scripts/estudiar_videos.py
   ```

4. Abre Claude Code en esta carpeta y pega:

   > Lee las transcripciones de `estudio/`, si existen. Identifica las mejores técnicas, di de qué video sale cada una y agrega a la skill `roblox-game-design` las que no estén. Después completa conmigo `DISENO.md` y propón un plan de prototipo por pasos que podamos probar en Studio. No programes hasta que apruebe el plan.
