# Kirino Go — Official Releases & Auto-Update Channel

> **Local-first rule & data compiler for game makers** · [kirinoloot.com/go](https://kirinoloot.com/go)

This public repository serves **signed desktop installers, headless CLI binaries, Tauri v2 updater manifests (`latest.json`), and the Start Hub feed (`feed.json`)** for **Kirino Go**. Source code is maintained in a private repository.

---

## Downloads / 官方下载

Get the latest installers for **Windows (x64)**, **macOS (Apple Silicon & Intel)**, **Linux (x64)**, and the standalone **`kirino` CLI + MCP binary** from the [**Releases page**](https://github.com/roman0102/kirino-go-releases/releases):

- **Windows 10 / 11 (x64)**: `Kirino.Go_<version>_x64-setup.exe` (NSIS) / `.msi`
- **macOS (Apple Silicon / Intel)**: `Kirino.Go_<version>_aarch64.dmg` / `x64.dmg`
- **Linux (x86_64)**: `.deb` / `.rpm` / `.AppImage`
- **Standalone CLI + MCP**: `kirino-cli-<version>-<target>.zip` / `.tar.gz`

---

## Signed In-App Self-Updates / 签名客户端自动更新

Every release from **`v0.1.0-preview.5`** onward publishes cryptographically signed Tauri v2 updater artifacts (`.sig` + `latest.json`). Installed desktop clients check this repository automatically and verify signatures locally with the embedded minisign public key before applying any update.

---

## Links

- Website & Ecosystem: https://kirinoloot.com/go
- Bug Reports & Feedback: Open an issue in this repository or contact `support@kirinoloot.com`
