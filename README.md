# Ponisha Telegram Scraper Bot

A Telegram bot built with **Python and Django** that automatically monitors [Ponisha](https://ponisha.ir) for newly published freelance projects and sends relevant opportunities directly to users.

The bot periodically checks Ponisha, detects new listings, applies personalized keyword filters, and delivers matching projects through Telegram.

## Features

- **Automated Scraping:** Periodically checks Ponisha for newly published projects.
- **Telegram Notifications:** Automatically sends matching projects to users with direct links.
- **Custom Keyword Filtering:** Users can define their own filtering rules.
- **Include Keywords:** Receive projects containing specific keywords.
- **Exclude Keywords:** Ignore projects containing unwanted keywords.
- **Personalized User Settings:** Each user has independent preferences and filtering configurations.
- **Duplicate Prevention:** Tracks previously detected projects to prevent duplicate notifications.
- **Database Integration:** Stores project data and user configurations.
- **Server Deployment:** Designed to run continuously on a server.

## Tech Stack

- **Python** – Core programming language.
- **Django** – Backend framework and application management.
- **Telegram Bot API** – User interaction and notifications.
- **Web Scraping** – Collecting project listings from Ponisha.
- **Database** – Storing user settings and scraped project information.

## How It Works

1. The scraper periodically sends requests to Ponisha.
2. New project listings are collected.
3. Previously detected projects are identified and skipped.
4. Each new listing is checked against users' individual filtering rules.
5. Matching projects are sent to the corresponding users through Telegram.
6. Each notification includes a direct link to the original project.

## Future Improvements

- **Modular Architecture:** Separating the application into independent services:
  - Scraper Service
  - Filtering Service
  - Notification Service
  - Scheduler
- **Scalability:** Improving the architecture to support a growing number of users and project listings.

## Project Goal

The main goal of this project is to simplify the process of finding freelance opportunities on Ponisha by automating project discovery and personalized notifications.

Instead of manually checking Ponisha for new projects, users can let the bot find relevant opportunities based on their own preferences.

---

**Built with Python & Django.**
