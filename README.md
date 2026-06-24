# Sweet Medjools

Premium Medjool dates e-commerce experience — animated luxury storefront.

## Live demo (GitHub Pages)

After pushing to GitHub and enabling Pages, your site will be at:

`https://mostafa-yellowstone.github.io/SweetMadjools/`

## Local preview

Open `index.html` in a browser, or serve the folder:

```powershell
cd D:\SweetMadjool
python -m http.server 8080
```

Then visit http://localhost:8080

## Deploy free on GitHub

### 1. Create a GitHub repository

1. Go to [github.com/new](https://github.com/new)
2. Name it `SweetMadjools`
3. Leave it **empty** — do not add README, .gitignore, or license
4. Click **Create repository**

### 2. Push this project

```powershell
cd D:\SweetMadjool
git init
git add .
git commit -m "Initial commit: Sweet Medjools storefront"
git branch -M main
git remote add origin https://github.com/Mostafa-yellowstone/SweetMadjools.git
git push -u origin main
```

Your live site will be: **https://mostafa-yellowstone.github.io/SweetMadjools/**

### 3. Enable GitHub Pages (required once)

1. Open your repo on GitHub
2. Go to **Settings** → **Pages**
3. Under **Build and deployment** → **Source**, select **GitHub Actions**
4. Go to **Actions** → **Deploy to GitHub Pages** → **Re-run all jobs**

If you see `Get Pages site failed` / `Not Found`, Pages is not enabled yet — step 3 fixes it.

Your live site will be: **https://mostafa-yellowstone.github.io/SweetMadjools/**

## Project structure

```
SweetMadjools/
├── index.html          # Main storefront
├── assets/
│   ├── css/style.css
│   ├── js/app.js
│   └── images/         # Logo & product images
├── backend/            # Django API (optional, for local/full-stack)
└── .github/workflows/  # Auto-deploy to GitHub Pages
```

## Notes

- **GitHub Pages** hosts the static storefront for free.
- Cart, coupons (`SWEET10`, `LUXURY20`), and checkout work offline on the live site.
- The Django `backend/` folder is included for local development; deploy it separately on [Render](https://render.com) free tier if you need a live API later.
