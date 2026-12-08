 <div align="center">

# 🔔 AGP NOTIFICATIONS 🔔

🐦‍🔥 Links Below are where the bot sends notifications 🐦‍🔥

<a href="https://t.me/AGP_STUDIOS"><img src="https://img.shields.io/badge/Join Telegram-0f85c1?style=&logo=telegram&logoColor=white" alt="Telegram"></a>
<a href="https://discord.gg/eGPRJwZ9na"><img src="https://img.shields.io/badge/Join Discord-5561f5?style=&logo=discord&logoColor=white" alt="Discord"></a>

</div>

---

## 🤖 About

**AGP Notifications** is an automated notification bot developed by **AGP** to keep the community updated about the latest activity across supported platforms.

It monitors selected sources and sends notifications directly to Telegram and Discord, helping you stay updated without manually checking every platform.

## ✨ Features

- 🐙 **GitHub Monitoring** – Detects new commits and repository updates.
- ▶️ **YouTube Monitoring** – Checks for new uploads.
- 📸 **Instagram Monitoring** – Checks for new activity.
- 📩 **Telegram Notifications** – Delivers updates to Telegram.
- 💬 **Discord Notifications** – Sends updates through a Discord webhook.
- ⚡ **Automated Monitoring** – Runs automatically using GitHub Actions.
- 🔄 **Duplicate Prevention** – Saves monitoring state to avoid repeatedly notifying about the same content.

## 🌐 Supported Platforms

| Platform | Monitoring | Notifications |
|---|---|---|
| GitHub 🐙 | ✅ | — |
| YouTube ▶️ | ✅ | — |
| Instagram 📸 | ✅ | — |
| Telegram ✈️ | — | ✅ |
| Discord 💬 | — | ✅ |

## ⚙️ How It Works

1. GitHub Actions starts the monitoring workflow.
2. The bot checks the configured platforms for new activity.
3. It compares the results with previously saved monitoring data.
4. When new activity is detected, a notification is sent to Telegram and Discord.
5. Updated monitoring data is saved in the repository.

**Monitoring frequency:** Every 10 minutes, with manual workflow runs also supported.

## 🛠️ Technologies Used

- Python
- GitHub Actions
- Telegram Bot API
- Discord Webhooks
- GitHub API
- YouTube feeds
- Instagram API

## 🔐 Configuration

The bot uses GitHub Actions repository secrets to keep credentials private.

Required secrets:

| Secret | Purpose |
|---|---|
| `BOT_TOKEN` | Telegram bot authentication |
| `CHAT_ID` | Telegram destination |
| `CHANNEL_CHAT_ID` | Additional Telegram destination |
| `INSTAGRAM_ACCESS_TOKEN` | Instagram API access |
| `DISCORD_WEBHOOK_URL` | Discord notification delivery |

**⚠️ Never share bot tokens, access tokens, or webhook URLs publicly.**

## 🚀 Automation

The monitoring workflow is located at:

[.github/workflows/monitor.yml](https://github.com/agp-studios/AGP-Notifications/blob/main/.github/workflows/monitor.yml)

It runs automatically every 10 minutes and can also be started manually from the GitHub Actions tab.

## 👨‍💻 Developer

<div align="center">

**AGP**

Music • Game Development • Software Projects

[YouTube](https://www.youtube.com/@AGP_BHARAT_OFFICIAL) • [Linktree](https://linktr.ee/AGP_STUDIOS) • [GitHub](https://github.com/agp-studios)

</div>

---

<div align="center">

**🔔 AGP Notifications — Stay Updated. Stay Connected.**

Made with ❤️ by AGP

</div>
