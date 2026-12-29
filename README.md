<p align="center">
  <img src="teleforge/assets/teleforge.png" width="128" alt="TeleForge logo">
</p>
<h1 align="center">TeleForge</h1>
<p align="center"><b>Build. Customize. Deploy.</b><br>Create Telegram bots without writing code.</p>
<p align="center">
  <img src="https://img.shields.io/badge/Version-1.0-007ec6" alt="Version 1.0">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D4" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB" alt="Python 3.12">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="MIT license">
</p>
<p align="center">
  <a href="https://github.com/m4mallu/TeleForge/releases">
    <img src="https://img.shields.io/badge/Download-TeleForge%20for%20Windows-0078D4?style=for-the-badge&amp;logo=windows&amp;logoColor=white" alt="Download TeleForge for Windows">
  </a>
</p>
<p align="center">
  <a href="#features">Features</a> •
  <a href="#getting-started">Getting Started</a> •
  <a href="#build-from-source">Build from Source</a>
</p>

## 🚀 About TeleForge

TeleForge is a free, open-source Telegram Bot Development Studio for Windows, designed especially for **beginners with no programming experience**. Build your bot visually, customize its functionality, preview its interface and export a complete Python project for independent deployment.

No subscription, mandatory cloud service or AI API is required.

**Your idea. Your bot. Your source code.**

## Features

| Feature | Description |
| --- | --- |
| Visual bot designer | Welcome messages, inline buttons, nested menus and media responses |
| Dynamic templates | Relevant settings for each bot type, with an option to show all modules |
| Quiz builder | Question bank, CSV import, scoring, results, random order, deadlines and leaderboards |
| Automation | Keyword replies and conditional, table-based workflows |
| File management | Record and retrieve Telegram media file IDs |
| Forwarding & moderation | Authorized channel forwarding and keyword-based group moderation |
| Access control | Restrict bots to approved Telegram users |
| Databases | SQLite and MongoDB configuration |
| Preview & testing | Preview menus and quizzes, verify bot tokens and send test messages |
| Code editor & export | Generate, edit and syntax-check Python; export a folder or ZIP |
| Deployment | Docker configuration and standalone Python projects |
| Desktop experience | Light/dark themes, local project management, built-in Help and uninstaller |

## 🤖 Bot Templates

| Template | What you can build |
| --- | --- |
| Custom Bot | Information bots, FAQ menus, auto replies and custom workflows |
| Quiz Bot | Interactive multiple-choice quizzes with automatic scoring |
| File Bot | Telegram media file ID storage and retrieval |
| Forwarding Bot | Authorized channel message forwarding |
| Moderation Bot | Keyword-based group moderation |

## 📥 Installation

1. Download **TeleForge-Setup.exe** from [GitHub Releases](https://github.com/m4mallu/TeleForge/releases) when available.
2. Double-click the installer and follow the setup instructions.
3. Launch TeleForge from the Start menu or the optional desktop shortcut.

**Requirements:** Windows 10 or 11 (64-bit). No separate Python or Inno Setup installation is required to run the compiled application.

## Getting Started

1. Create your Telegram bot using [@BotFather](https://t.me/BotFather) and keep its API token private.
2. Open TeleForge and click **New**.
3. Choose a bot template and configure your messages, buttons and features.
4. Preview the bot interface and test your bot token.
5. Generate and validate the Python code.
6. Export the bot project as a ZIP or source folder.

Generated bots run independently of TeleForge. Follow the exported project's README to configure your token and launch the bot using Python or Docker on your computer or server.

## Build from Source

Clone the repository:

```cmd
git clone https://github.com/m4mallu/TeleForge.git
```

1. Open the downloaded **TeleForge** folder.
2. Double-click **`build-windows.bat`**.
3. Approve any dependency installation or administrator permission prompts, if required.
4. After a successful build, the **release** folder opens automatically.
5. Double-click **`TeleForge-Setup.exe`** to install the application.

**Build dependencies:**

- Python 3.12 (64-bit)
- Inno Setup 6 or 7

Missing dependencies are automatically downloaded and installed during the build setup, with your approval. Existing installations are skipped. Internet access and Windows Package Manager (Winget) are required for automatic prerequisite installation.

**Installer output:** `release/TeleForge-Setup.exe`  
**Build logs:** `build-logs/`

## 📂 Project Structure

```text
TeleForge/
├── .github/workflows/windows.yml
├── examples/
├── installer/TeleForge.iss
├── teleforge/
│   ├── assets/
│   ├── help/
│   ├── main.py
│   ├── generator.py
│   ├── runtime.py
│   ├── quiz_engine.py
│   └── help_catalog.py
├── tests/
├── tools/
├── build-windows.bat
├── build-windows.ps1
├── requirements.txt
├── LICENSE
├── .gitignore
└── README.md
```

## 🔧 Technologies

Python · PySide6 · Aiogram · SQLite · MongoDB · Docker · PyInstaller · Inno Setup · PowerShell · GitHub Actions

## 🗺️ Roadmap

- [ ] Fully modular Python source-code generation
- [ ] Graphical drag-and-drop workflow designer
- [ ] External API integration builder
- [ ] Community bot template library
- [ ] Automatic application updates
- [ ] Additional bot templates

## 🔒 Security & Limitations

Keep bot tokens and database credentials private in `.env` files. Never commit secrets to GitHub. The included `.gitignore` excludes common credential files, local project and export folders, databases, logs, virtual environments and build artifacts. Review exported `config.json` and custom code for private chat/user IDs or other sensitive information before publishing; ignore rules cannot protect secrets embedded in tracked files. Forwarding and moderation require appropriate Telegram permissions and must respect protected content.

The initial release uses a configurable Python runtime, table-based workflows and an optional quiz engine. Quiz deadlines reject late answers rather than automatically advancing questions. File management stores Telegram file IDs rather than binary backups. MongoDB requires a separate server. The Windows installer is unsigned, and TeleForge does not host bots.

The latest source package passed 33 automated tests; full Windows and live Telegram, database and Docker integration testing remain necessary for the final release.

## 🤝 Contributing

Bug reports, feature requests and pull requests are welcome. Include your application version, steps to reproduce and relevant logs with secrets removed.

## 📄 License

Released under the [MIT License](LICENSE).

---

<p align="center"><b>Developed by Renjith Rajan</b><br>M4Mallu | Alien Projects</p>
<p align="center">
  <a href="https://github.com/m4mallu">GitHub</a> •
  <a href="https://space4renjith.blogspot.com/">Blogger</a> •
  <a href="https://t.me/Alienprojectsofficial">Telegram Channel</a>
</p>
<p align="center">⭐ If you find TeleForge useful, consider giving the repository a star!</p>
