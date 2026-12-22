# Upload Astra AMR to GitHub

1. Sign in to the GitHub account you intend to use.
2. Create an empty repository named `Astra_AMR` (or choose another name). Do not initialize it with a README, `.gitignore`, or license because those files are already in this project.
3. Extract `Astra_AMR_repository.zip` so that the `Astra_AMR` folder is available locally.
4. Open a terminal in the extracted `Astra_AMR` folder and run:

```bash
git init -b main
git add .
git status
git commit -m "chore: organize Astra AMR ROS 2 project"
git remote add origin https://github.com/<YOUR_GITHUB_USERNAME>/Astra_AMR.git
git push -u origin main
```

Replace `<YOUR_GITHUB_USERNAME>` with the username of the account where you created the repository. Review `git status` before committing to ensure no private files, credentials, or unrelated local data are included.

This package bundle intentionally excludes the nested `_.git` metadata found inside some source archives. The new repository therefore starts with one clean root Git history; the source files themselves are retained.
