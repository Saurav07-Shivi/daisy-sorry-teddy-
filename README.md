# 🧸 Daisy — Sorry Teddy

A personal adaptation of the original Sorry Teddy Pygame animation by @arpita_techai. The original animation, text-rendering algorithm, colors, dimensions (900×900), envelope-to-teddy transition, and heart effects are retained; the envelope message is changed to **DAISY**.

## Run locally
```bash
python -m pip install pygame-ce numpy
python main.py
``

Press **R** to replay, **S** to save a screenshot, and **Esc** to quit.

## Browser build
This repository includes a GitHub Actions workflow that builds the Pygame project with Pygbag and deploys `build/web` to GitHub Pages whenever code is pushed to `main`.

In GitHub, open **Settings → Pages** and set **Build and deployment → Source** to **GitHub Actions**. Then open **Actions** and wait for the “Build and deploy Daisy Sorry Teddy” workflow to finish.

Original project: https://github.com/Argupta99/creative-code-reels/tree/main/sorry-teddy
Original author attribution is retained in the Python source.
