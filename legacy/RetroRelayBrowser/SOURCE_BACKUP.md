# Source Backup — Retro Relay Browser Family

This single GitHub repository is the home of **two independent applications**:

- [Gaming Edition](projects/gaming/README.md)
- [Anime Edition](projects/anime/README.md)

## Backup status — December 8, 2026

The project documentation and milestone notes are on GitHub. The **complete source files from the user's Windows development folders have not yet been pushed to this repository**. Anime Edition 0.3.4 has a previously generated development ZIP in the ChatGPT conversation, but that is not the same as a GitHub source backup. No claim is made that the Windows app folders are already synchronized.

## Recommended backup layout

```
projects/
  gaming/
    README.md
    source/        # Windows development source from C:\RRBrowser
  anime/
    README.md
    source/        # Windows development source from C:\RRAnimeBrowser034
```

Use a normal Git commit and push from the Windows computer to upload the contents of both source directories. Exclude virtual environments, generated EXEs, caches, user profiles, browsing history, keys, passwords, access tokens, and other private data. The repo is **public**, so do not commit anything private or third-party code/assets without appropriate rights.

A PowerShell backup helper has been prepared in the development conversation: `RetroRelay_GitHub_Backup_Helper.zip`. It clones/pulls this repo, copies selected source files from the Gaming and Anime development directories, and requires two explicit confirmations before committing and pushing.

For the released Windows installer and binary files, use [GitHub Releases](https://github.com/Cardsmageanime/RetroRelayBrowser/releases) after verification, rather than putting them in Git history.

Always verify uploaded source files through GitHub's repository browser after the push completes.
