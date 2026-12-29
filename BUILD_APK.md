# Build a Downloadable Android APK for MERIDIAN

This machine does not have JDK 17+, Gradle, or Android Studio installed, so the fastest way to produce a signed, downloadable `.apk` is to deploy MERIDIAN to an HTTPS URL and package it with **PWABuilder**.

## 1. Deploy to Render (Free Tier)

1. Push the `monolith-redesign` branch to a GitHub repository.
2. Open [Render](https://render.com/) -> **New +** -> **Blueprint** and select your repository.
3. Render automatically reads `render.yaml` and `Dockerfile`, builds the container, and gives you an HTTPS URL like:
   `https://meridian-urban-atlas.onrender.com`

> `backend/server.py` automatically respects Render's `PORT` environment variable and `PLANNING_HOST=0.0.0.0`.

## 2. Generate the `.apk` with PWABuilder

1. Open [https://www.pwabuilder.com/](https://www.pwabuilder.com/).
2. Paste your Render HTTPS URL and click **Start**.
3. Wait for the PWA report card, then click **Package for Stores** -> **Android** -> **Generate Package**.
4. Download the `.zip` archive and extract the signed `.apk` (and `.aab` if you ever publish to Google Play).

## 3. Install on Android

- Copy the `.apk` to your Android phone and open it.
- Enable **Install unknown apps** when prompted and complete installation.
